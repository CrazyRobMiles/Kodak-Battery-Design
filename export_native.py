"""Optional STEP/FCStd export: run with the installed FreeCAD Python, not Tiny-freecad."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--params',type=Path,default=Path(__file__).with_name('parameters.json'))
    parser.add_argument('--output',type=Path,default=Path(__file__).with_name('build-native'))
    args = parser.parse_args()
    import FreeCAD as App
    if 'tiny-freecad' in ' '.join(App.Version()):
        parser.error('STEP/FCStd require native FreeCAD. Run this script with FreeCAD bin/python.exe.')
    import Part
    from kodak_battery.build import build_and_export, display_document
    parts,report = build_and_export(args.params,args.output)
    doc = display_document(parts)
    objects = [doc.getObject(n) for n in parts]
    Part.export(objects,str(args.output/'assembly.step'))
    Part.export(objects[:3],str(args.output/'battery_segment_assembly.step'))
    Part.export([objects[3]],str(args.output/'handle_assembly.step'))
    for obj in objects:
        obj.Shape.exportStep(str(args.output/(obj.Name+'.step')))
    # A native snapshot with editable source parameters recorded alongside it.
    # Rebuild from JSON for changed geometry; this snapshot has no spreadsheet expressions.
    doc.saveAs(str(args.output/'KodakBattery.FCStd'))
    print('Saved native STEP and FCStd snapshot in '+str(args.output.resolve()))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
