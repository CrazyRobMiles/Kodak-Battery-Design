# Kodak Battery Design: designing from photographs with AI

This repository records an iterative attempt to design a replacement battery **enclosure** for the Kodak Professional DCS Pro 14n camera, using photographs, a 10 mm cutting-mat grid, user measurements and AI-assisted FreeCAD modeling.

## Current build: Tiny-freecad

The current build runs directly in Python using [Tiny-freecad](https://github.com/CrazyRobMiles/Tiny-freecad). You no longer need to load an FCMacro in FreeCAD to generate the latest enclosure.

From this repository in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-view.txt
.\.venv\Scripts\python.exe build.py --view
```

Edit **parameters.json** to change the dimensions, or run `build.py --watch` to rebuild in the viewer when that file changes. Add `--exploded` to inspect the separate handle, lid and contact nose. Omitting `--view` builds the STL files without opening a window.

[Full setup, parameter, printing and native-export instructions](TINY_FREECAD.md) describe the new workflow. Tiny-freecad generates the STL parts and validation report in `build/`. For new STEP/FCStd files, `export_native.py` runs the same recipe with the installed native FreeCAD Python; Tiny-freecad itself cannot save those formats. The archived R1–R7 builds below retain the earlier macro workflow and are not overwritten by new parameter builds.

The migration preserves the measured R7 geometry and its remaining fit assumptions. All eight regression tests pass with Tiny-freecad and native FreeCAD. Tiny-freecad's default part volumes differ from the archived R7 native solids by less than 0.027%, with closed meshes and no part interference. Physical camera fit remains unverified.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Design history

It is a case study as well as a collection of CAD files: the early assumptions, mistaken interpretations and subsequent corrections are preserved. The archive shows why photographs help establish shape, while measurements and clear reference directions remain essential.

![Latest assembled and exploded model](revisions/R7/measured_revision_R7/preview_R7.png)

## Start here

- [Read the starting conversation](starting-conversation.md): the original prompt and assistant response supplied by the user.
- [Read the design conversation](conversation.md), including the photographs and clarification exchanges.
- [Open the latest revision, R7](revisions/R7/measured_revision_R7/), or its [native FreeCAD document](revisions/R7/measured_revision_R7/Kodak14n_Photo_R7_FIT_UNVERIFIED.FCStd).
- [Read the detailed R7 instructions and remaining measurements](revisions/R7/measured_revision_R7/README_R7.md).
- Review the [machine-readable user-facing transcript](conversation-messages.json) and [file manifest](manifest.json).

## What is included

| Location | Contents |
|---|---|
| `build.py`, `kodak_battery/` | Current Tiny-freecad geometry, build command, viewer and validation workflow |
| `parameters.json`, `parameter_notes.json` | Editable dimensions in mm and their measurement/design provenance |
| `export_native.py` | Optional command-line STEP/FCStd export using native FreeCAD Python |
| `TINY_FREECAD.md`, `tests/` | Current workflow instructions and geometry regression tests |
| `conversation.md` | Actual saved user/assistant design messages, progress updates and clarification questions; image and file links made portable |
| `conversation-messages.json` | The same selected user-facing messages as structured data |
| `photos/` | Fourteen image attachments recovered from the design conversation, including the marked-up corrections and angled views; capture metadata removed |
| `revisions/R1/` | Initial generic concept and its original README, before the photographs were accessible |
| `revisions/R2/` … `revisions/R7/` | Saved native CAD, build/export macros, STEP/STL files, preview images, parameter listings where available, validation reports and revision READMEs |
| `manifest.json` | SHA-256 hashes and sizes of archived files, excluding the manifest itself |

Files are kept in their original relative build layouts. Historical READMEs and macros are preserved, including their limitations and outdated assumptions. Temporary geometry dumps, FreeCAD backup files, duplicate delivery ZIPs, private internal session data and development scratch scripts are excluded.

## How the design evolved

| Revision | What changed | Read it |
|---|---|---|
| R1 | Generic 75 × 40 × 25 mm concept, hollow tray, divided electronics bay and removable lid. All external dimensions were assumptions because the photographs were initially inaccessible. | [README](revisions/R1/README.md) |
| R2 | Ten photos and confirmed 10 mm grid established the thin, elongated body, wider curved handle, five narrow slots and a larger keyed opening. | [README](revisions/R2/photo_revision/README_R2.md) |
| R3 | Marked-up photo led to a cap tab and 2 mm half-cylinder recess. The connector opening direction was incorrectly interpreted as bottom-facing. | [README](revisions/R3/corrected_revision_R3/README_R3.md) |
| R4 | Restored openings to the photographed broad top face. | [README](revisions/R4/corrected_revision_R4/README_R4.md) |
| R5 | Angled views clarified the connector row's handedness and continuous external bevels. Initial bevel sizes remained provisional. | [README](revisions/R5/corrected_revision_R5/README_R5.md) |
| R6 | Applied physical dimensions and nearest-edge slot offsets; an intermediate build awaiting clarification of the unequal bevels. | [Archive note](revisions/R6/README.md) |
| R7 | Applied the 3/6 mm inward, 7.85 mm Z bevels; separated the handle from the battery segment and added countersunk tab holes with matching receiver bosses. | [README](revisions/R7/measured_revision_R7/README_R7.md) |

All design revisions were produced on 3 November 2026. This repository archive was prepared on 30 November 2026. R7 is the latest saved design, not a verified production replacement. R3's error and its correction are deliberately retained as part of the example.

## Latest design and confirmed dimensions

R7 contains four printable parts: **Tray**, **Lid**, **ContactNose** and **Handle**, organized into separate battery-segment and handle assembly containers. It includes a cell/control-electronics cavity, a notched divider, a removable lid, a replaceable contact nose and an independently printable handle attached through its tab.

User-provided dimensions include 135 mm overall length, 13.5 mm battery thickness, 18 mm handle thickness, a 19 mm handle-depth measurement, 22 mm tab width and a 2 mm-deep half-cylinder indent. The large opening is 3 mm wide with its nearest edge 4.44 mm from the reference edge. Five 1.37 mm-wide small slots have nearest edges at 8.78, 14.0475, 19.315, 24.5825 and 29.85 mm. Opposite long-edge bevels descend 7.85 mm from the broad top face and extend inward 3 mm and 6 mm.

**A remaining datum ambiguity is preserved:** R7 maps the 19 mm handle-depth measurement to the main handle portion, excluding an estimated 9 mm projecting tab. The detailed README explains this and other dimensions still requiring verification. Main body width, slot depth, tab length/thickness, fasteners and the original lock mechanism are not fully established by the supplied measurements.

## Using the files

1. Open the R7 `.FCStd` document in FreeCAD 1.0 or later.
2. Edit column B in its **Parameters** sheet, then recompute. The geometry uses native expressions and features, so it remains editable without a custom Python feature plugin.
3. Run `export_R7.FCMacro` alongside the saved R7 files to validate and regenerate the four part exports and full/separate assembly STEP files. Running a builder creates a fresh default revision and can overwrite that revision's default output filenames.
4. Inspect the STL files in a slicer. They use mm and independent print-bed placements; STEP files use the assembled coordinate system. Consult the revision instructions for orientation and support considerations.

Build macros are in each revision's root. For example, run `revisions/R7/build_measured_R7.FCMacro` in FreeCAD to build the saved default R7 geometry into its adjacent `measured_revision_R7` folder. Export/build macros execute Python; review them before running. Editing a STEP or STL does not preserve the native model's parameter history.

## What was checked—and what remains open

Saved validation reports document CAD checks: valid single solids, closed STL meshes, assembled noninterference, parameter edits, and STEP reimport. R7 also checked the measured slot positions, unequal bevel dimensions, countersink alignment and axial handle withdrawal. These reports are historical results from the design session, not a claim that every check has been rerun on another installation.

No physical print fit, camera insertion, locking strength, load-bearing performance or electrical compatibility was established in this conversation. The original rotary lock and electrical contacts are not reproduced. This project specifies no replacement cells, wiring, polarity, pinout, charging scheme or protection circuitry. It is an enclosure design study; the label visible in a photograph is not treated as a replacement electrical specification.

## Reading this as an AI design example

The useful result came from repeated human observation and correction: supplying additional angles, distinguishing top-face openings from row order, giving measured slot edges, and explaining which direction a bevel dimension describes. The AI generated and revised parametric geometry and exports, but also made mistakes visible in the early builds. Keeping those steps makes this repository an account of the process, rather than presenting the final preview as a one-shot reconstruction.

The continuation transcript is extracted from the saved user-facing messages. It omits internal instructions, hidden reasoning, tool traces, credentials and local computer paths. The opening prompt and assistant response from the earlier referenced ChatGPT conversation were supplied by the user on 30 November 2026 and are included separately, with that provenance identified. Photo attachments come from the cached continuation messages and may have lower resolution than the camera originals. No license has been selected for this repository; none is implied by this archive.
