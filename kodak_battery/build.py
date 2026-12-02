"""Build, validate and export the source-parametric enclosure."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import tempfile

import FreeCAD as App
import numpy as np

from .model import build_geometry
from .parameters import load_parameters

COLORS = {'Tray': (.25,.33,.4), 'Lid': (.72,.78,.82),
          'ContactNose': (.8,.55,.25), 'Handle': (.3,.4,.48)}


def mesh_is_closed(shape):
    """Independent edge-incidence check on the actual tessellated surface."""
    vertices, faces = shape.tessellate(.06)
    vertices = np.array([[v.x,v.y,v.z] for v in vertices])
    triangles = np.array(faces, dtype=np.int64)
    if not len(triangles):
        return False
    _, inverse = np.unique(np.round(vertices, 6), axis=0, return_inverse=True)
    triangles = inverse[triangles]
    edges = np.concatenate([triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]])
    _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    return bool(np.all(counts == 2))


def measure(parts, parameters):
    report = {'backend': App.Version(), 'basis': 'R7 measured enclosure; physical fit unverified',
              'parameters_mm': parameters, 'parts': {}, 'overlaps_mm3': {}}
    for name, shape in parts.items():
        if shape.isNull() or not shape.isValid() or len(shape.Solids) != 1 or shape.Volume <= 0:
            raise ValueError(name+' is not a valid single solid')
        if not mesh_is_closed(shape):
            raise ValueError(name+' does not have a closed triangle surface')
        bb = shape.BoundBox
        report['parts'][name] = {'volume_mm3': shape.Volume, 'closed': True,
            'bounds_mm': [bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax],
            'triangles': len(shape.tessellate(.06)[1])}
    for (an,a),(bn,b) in itertools.combinations(parts.items(),2):
        volume = a.common(b).Volume
        report['overlaps_mm3'][an+'/'+bn] = volume
        if volume > 1e-6:
            raise ValueError(an+' interferes with '+bn+' by '+str(volume)+' mm3')
    return report


def bed_shape(name, shape):
    shape = shape.copy()
    if name == 'Lid':
        shape.rotate(App.Vector(),App.Vector(1,0,0),180)
    if name == 'Handle':
        shape.rotate(App.Vector(),App.Vector(0,1,0),90)
    bb = shape.BoundBox
    shape.translate(App.Vector(-bb.XMin,-bb.YMin,-bb.ZMin))
    return shape


def build_and_export(parameters_path, output):
    p = load_parameters(parameters_path)
    parts = build_geometry(p)
    report = measure(parts,p)
    report['parameter_sha256'] = hashlib.sha256(json.dumps(p,sort_keys=True).encode()).hexdigest()
    output = Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    # Write only after all geometric checks pass. Replace the report last so it
    # identifies the parameters associated with a completed successful build.
    with tempfile.TemporaryDirectory(prefix='.build-',dir=output) as temp:
        temp = Path(temp)
        for name,shape in parts.items():
            bed_shape(name,shape).exportStl(str(temp/(name+'.stl')))
        import Part
        Part.makeCompound(list(parts.values())).exportStl(str(temp/'assembly.stl'))
        Part.makeCompound([parts[n] for n in ('Tray','Lid','ContactNose')]).exportStl(str(temp/'battery_segment_assembly.stl'))
        (temp/'parameters-used.json').write_text(json.dumps(p,indent=2)+'\n',encoding='utf-8')
        (temp/'validation.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        for f in temp.iterdir():
            if f.name != 'validation.json':
                os.replace(f,output/f.name)
        os.replace(temp/'validation.json',output/'validation.json')
    return parts, report


def display_document(parts, exploded=False):
    old = App.getDocument('KodakBattery') if 'KodakBattery' in App.listDocuments() else None
    if old:
        App.closeDocument(old.Name)
    doc = App.newDocument('KodakBattery')
    segment = doc.addObject('App::DocumentObjectGroup','BatterySegmentAssembly')
    handle = doc.addObject('App::DocumentObjectGroup','HandleAssembly')
    for name,shape in parts.items():
        obj = doc.addObject('Part::Feature',name)
        shown = shape.copy()
        if exploded:
            offset = {'Lid':(0,0,32),'ContactNose':(-16,0,0),'Handle':(22,0,0)}.get(name,(0,0,0))
            shown.translate(App.Vector(*offset))
        obj.Shape = shown
        if obj.ViewObject is not None:
            obj.ViewObject.ShapeColor = COLORS[name]
        (handle if name == 'Handle' else segment).addObject(obj)
    doc.recompute()
    return doc
