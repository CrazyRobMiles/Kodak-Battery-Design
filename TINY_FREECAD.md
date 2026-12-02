# Building with Tiny-freecad

The current build uses [Tiny-freecad](https://github.com/CrazyRobMiles/Tiny-freecad) directly from ordinary Python. You can regenerate the four R7 parts, inspect them in its viewer and change dimensions without loading or running a FreeCAD macro. Tiny-freecad is a Python geometry library and viewer; this project does not require a separate HTTP service.

## Install once

From this repository in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-view.txt
```

No activation command is needed. `requirements-view.txt` includes Tiny-freecad and its PyVista viewer. For STL generation without a viewer, install `requirements.txt` instead. The dependency is pinned to the tested Tiny-freecad commit `c2e2d1c6e45afd6f88cf9a789daf41a4a9a4ab75`. Python 3.9 or later is supported by the dependency; this project's code also uses Python 3.9-compatible syntax.

If you already have Tiny-freecad installed in a working environment, use that environment's Python directly. For example, the existing checkout on this PC can run:

```powershell
& "D:\GitHub\Tiny-freecad\.venv\Scripts\python.exe" build.py --view
```

Use the environment where Tiny-freecad and PyVista are installed. Do not permanently add Tiny-freecad's stand-in modules to a system-wide `PYTHONPATH` used by native FreeCAD.

## Build and view

```powershell
# Generate STL files and the validation report, with no window.
.\.venv\Scripts\python.exe build.py

# Build and open an interactive assembled view.
.\.venv\Scripts\python.exe build.py --view

# Separate the parts visually without moving the exported print geometry.
.\.venv\Scripts\python.exe build.py --view --exploded

# Keep the viewer open and rebuild whenever parameters.json is saved.
.\.venv\Scripts\python.exe build.py --watch

# Save a viewer image without opening an interactive window.
.\.venv\Scripts\python.exe build.py --exploded --screenshot build/preview.png
```

The standard Tiny-freecad runner also works:

```powershell
.\.venv\Scripts\python.exe -m tinyfreecad build.py
.\.venv\Scripts\python.exe -m tinyfreecad build.py --no-view --output build/batch
```

Use **`python build.py --watch`** for watching the parameter JSON. Tiny-freecad's own runner `--watch` instead watches the Python script. When editing Python source, restart the direct build or use the runner's script-watching option. Viewer camera controls are those supplied by Tiny-freecad.

## Change dimensions

Edit numeric millimetre values in **parameters.json**, then rebuild. **parameter_notes.json** records which values were measured, estimated from photographs or chosen as design allowances. These are source parameters, rather than native FreeCAD spreadsheet expressions. You can also keep the defaults and pass a partial JSON override file:

```json
{
  "Width": 42,
  "TopViewUpperDepth": 5.5
}
```

```powershell
.\.venv\Scripts\python.exe build.py --params my-dimensions.json --output build/my-dimensions
```

Unknown keys, non-finite values and common impossible parameter combinations fail before exporting. Geometric validity and part intersection checks run after building. A failed parameter edit leaves the last successful exports in place and exits with an error. Under `--watch`, the viewer retains its last successful model and prints the failure. The checks cannot establish fit or strength for every possible parameter combination.

## Generated files

The default output folder is **build/**, ignored by Git. It contains:

* `Tray.stl`, `Lid.stl`, `ContactNose.stl`, `Handle.stl`: individual print parts translated to a bed datum, in mm. The lid is outside-face down and the handle's rear face is down; inspect support requirements in the slicer.
* `assembly.stl` and `battery_segment_assembly.stl`: assembled-coordinate meshes for inspection, not prearranged print plates.
* `parameters-used.json`: the complete parameter set for this build.
* `validation.json`: backend version, bounds, volumes, triangle counts, closed-surface checks, pairwise overlap volumes and the parameter-set hash.

Exploded view offsets affect only the viewer. The separate handle, countersunk tab holes, receiver pilots, half-cylinder indent, measured slot edge offsets and unequal 3/6 mm inward bevels are carried forward from R7.

## STEP and native FreeCAD documents

Tiny-freecad produces meshes; it does not support STEP export, FCStd saving, Sketcher or the old spreadsheet-expression workflow. This project uses polygon-face extrusions for bevels rather than its unsupported chamfer operation. The archived R7 STEP/FCStd files remain in `revisions/R7/` as historical files. **Changing parameters and running Tiny-freecad does not update those historical files.**

If you also want new native files, run the same recipe with the installed FreeCAD Python, from the repository directory:

```powershell
& "C:\Program Files\FreeCAD 1.0\bin\python.exe" export_native.py
```

This writes current STL, STEP and `KodakBattery.FCStd` to **build-native/**. It accepts the same `--params` and `--output` options. Its FCStd contains native solid snapshots in groups; change the JSON and rebuild to change geometry. It does not recreate R7's spreadsheet-expression feature history. The original source-parametric R7 FCStd remains archived.

## Verification and implementation

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover measured opening positions and top-face direction, unequal slopes, indent backing, conical countersinks and pilot alignment, handle withdrawal, independent bed/display placements, parameter rebuilding, invalid inputs and preservation of successful exports. Default volumes are compared to the archived native R7 results within 0.1%; CAD integrity is checked independently of that volume comparison. The same tests can be run with the native FreeCAD Python.

`kodak_battery/model.py` is the R7 geometry recipe. `csg.py` evaluates its source arithmetic and builds only supported Part primitives, face extrusions and Booleans. Bevel profile coordinates are snapped at 1e-10 mm to avoid trigonometric roundoff slivers; numerical components below 1e-9 mm³ are discarded only when one substantive solid remains. No print-scale geometry is intentionally changed by this numerical cleanup. Source JSON is restricted to finite numbers; recipe arithmetic is fixed in the Python source.

The measured 19 mm handle depth still maps to the main handle portion, excluding the estimated tab. Body width, contact depth, some tab dimensions and screw hardware remain provisional as explained in the R7 README. This migration adds no electrical specifications and does not establish physical camera compatibility.
