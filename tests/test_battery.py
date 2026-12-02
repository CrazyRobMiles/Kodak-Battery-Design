"""Geometry regression tests; run with ordinary Python or native FreeCAD Python."""
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
import FreeCAD as App
import Part
import Mesh

from kodak_battery.model import build_geometry
from kodak_battery.build import build_and_export, bed_shape, measure, display_document, mesh_is_closed
from kodak_battery.parameters import load_parameters, validate_parameters, ROOT


class BatteryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = load_parameters()
        cls.parts = build_geometry(cls.p)

    def probe(self, name, point, inside):
        size = .02
        tool = Part.makeBox(size,size,size,App.Vector(*(c-size/2 for c in point)))
        fraction = self.parts[name].common(tool).Volume/(size**3)
        self.assertAlmostEqual(fraction,1 if inside else 0,delta=.001)

    def test_closed_parts_and_noninterference(self):
        report = measure(self.parts,self.p)
        self.assertEqual(set(report['parts']),{'Tray','Lid','ContactNose','Handle'})

    def test_r7_volume_regression(self):
        baseline = json.loads((ROOT/'revisions/R7/measured_revision_R7/validation.json').read_text())
        for name,shape in self.parts.items():
            expected = baseline['parts'][name]['volume_mm3']
            # Tiny-freecad approximates curved surfaces at 0.02 mm; 0.1% is
            # stricter than its stated typical 0.3% volume agreement.
            self.assertLess(abs(shape.Volume-expected)/expected,.001,name)

    def test_measured_slot_edges_and_top_orientation(self):
        p = self.p
        edges = [p['FirstSmallSlotEdge']+i*(p['FifthSmallSlotEdge']-p['FirstSmallSlotEdge'])/4 for i in range(5)]
        for y in [edge+p['SlotWidth']/2 for edge in edges]+[p['KeyEdgeOffset']+p['KeyWidth']/2]:
            self.probe('ContactNose',(2,y,p['Height']-.5),False)
            self.probe('ContactNose',(2,y,2),True)
        # Stock between the large opening and first small opening remains intact.
        self.probe('ContactNose',(2,8.1,p['Height']-.5),True)

    def test_asymmetric_bevels_and_indent(self):
        h,w = self.p['Height'],self.p['Width']
        for y in [.5,w-.5]:
            self.probe('Tray',(50,y,h-1),False)
        self.probe('Tray',(50,2,h-5),True)
        self.probe('Tray',(50,w-3,h-5),True)
        self.probe('Lid',(16,20,h-1.5),False)
        self.probe('Lid',(16,20,h-2.4),True)

    def test_countersink_pilot_and_handle_removal(self):
        p = self.p
        x = p['Length']-p['CapLength']-p['TabLength']/2
        for y in [p['Width']/2-p['TabHolePitch']/2,p['Width']/2+p['TabHolePitch']/2]:
            self.probe('Handle',(x+2,y,p['Height']+.1),True)
            self.probe('Handle',(x+2,y,p['Height']+p['TabThickness']-.1),False)
            self.probe('Tray',(x,y,p['Height']-p['LidThickness']-2),False)
        moved = self.parts['Handle'].copy()
        moved.translate(App.Vector(5,0,0))
        for name in ['Tray','Lid','ContactNose']:
            self.assertLess(moved.common(self.parts[name]).Volume,1e-6)

    def test_bed_placement_and_display_does_not_move_exports(self):
        for name,shape in self.parts.items():
            before = shape.BoundBox
            bed = bed_shape(name,shape).BoundBox
            for value in [bed.XMin,bed.YMin,bed.ZMin]: self.assertAlmostEqual(value,0,places=6)
            self.assertAlmostEqual(shape.BoundBox.XMin,before.XMin,places=9)
        doc = display_document(self.parts,exploded=True)
        self.assertAlmostEqual(doc.getObject('Handle').Shape.BoundBox.XMax,self.p['Length']+22,places=6)
        self.assertAlmostEqual(self.parts['Handle'].BoundBox.XMax,self.p['Length'],places=6)

    def test_parameter_changes_rebuild_real_geometry(self):
        p = dict(self.p,Length=140,Width=42,TopViewUpperDepth=5.5)
        validate_parameters(p)
        parts = build_geometry(p)
        measure(parts,p)
        self.assertAlmostEqual(parts['Handle'].BoundBox.XMax,140,places=6)
        self.assertGreater(parts['Lid'].Volume,self.parts['Lid'].Volume)

    def test_bad_parameters_preserve_previous_exports(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)/'print'
            _,report = build_and_export(None,output)
            for name,shape in self.parts.items():
                mesh = Mesh.Mesh(str(output/(name+'.stl')))
                surface = SimpleNamespace(tessellate=lambda tolerance, m=mesh: m.Topology)
                self.assertTrue(mesh_is_closed(surface),name+' exported STL')
                self.assertLess(abs(mesh.Volume/shape.Volume-1),.001,name+' exported volume')
            before = (output/'validation.json').read_bytes()
            overrides = Path(folder)/'bad.json'
            for changes in [{'SlotWidth':9},{'BevelZHeight':20},{'HandleHead':15},{'Length':float('nan')},{'Width':True},{'TypoWidth':40}]:
                overrides.write_text(json.dumps(changes))
                with self.assertRaises(ValueError): build_and_export(overrides,output)
                self.assertEqual((output/'validation.json').read_bytes(),before)
            self.assertEqual(report['parameters_mm'],self.p)


if __name__ == '__main__':
    unittest.main()
