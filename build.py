"""Run directly, or with `python -m tinyfreecad build.py --no-view`."""
import argparse
from pathlib import Path
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(description='Build the Kodak battery enclosure using Tiny-freecad.')
    parser.add_argument('--params',type=Path,default=Path(__file__).with_name('parameters.json'),help='Full parameters or partial JSON overrides (mm)')
    parser.add_argument('--output',type=Path,default=Path(__file__).with_name('build'),help='Generated STL and validation folder')
    parser.add_argument('--view',action='store_true',help='Open the Tiny-freecad viewer')
    parser.add_argument('--watch',action='store_true',help='Open viewer and rebuild when the parameter JSON changes')
    parser.add_argument('--exploded',action='store_true',help='Display exploded parts; exports stay in their correct positions')
    parser.add_argument('--screenshot',type=Path,help='Save an offscreen Tiny-freecad viewer image')
    args = parser.parse_args(argv)
    try:
        from kodak_battery.build import build_and_export, display_document
        def rebuild():
            parts,report = build_and_export(args.params,args.output)
            display_document(parts,args.exploded)
            print('Built four validated parts in '+str(args.output.resolve()))
            return parts,report
        rebuild()
        if args.screenshot or args.view or args.watch:
            from tinyfreecad import viewer
            if args.screenshot:
                args.screenshot.parent.mkdir(parents=True,exist_ok=True)
                viewer.screenshot(str(args.screenshot),width=1400,height=900)
            if args.view or args.watch:
                viewer.show(watch=(str(args.params.resolve()),rebuild) if args.watch else None)
        return 0
    except ImportError as error:
        print('Missing dependency: '+str(error)+'. Install requirements.txt (requirements-view.txt for the viewer).',file=sys.stderr)
        return 1
    except (ValueError, OSError, RuntimeError) as error:
        print('Build failed: '+str(error),file=sys.stderr)
        return 1


if __name__ == '__main__':
    code = main()
    if code:
        raise SystemExit(code)
