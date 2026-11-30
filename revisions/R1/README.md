# Kodak DCS Pro 14n replacement enclosure — UNVERIFIED CONCEPT

This is an editable mechanical starting point, not a measured replica or a camera-ready replacement. The referenced chat preview says ruled-background photos were uploaded, but those images were not accessible in this session. No photographs were inspected and no dimensions were derived from them. Every numeric dimension in this design is an explicit demonstration assumption. Do not use these exports as evidence of camera compatibility.

## Files and editing

Open `Kodak14n_UNVERIFIED_Concept.FCStd` in FreeCAD 1.0 or later. Open **Parameters** in the tree and change the values in column B, then recompute. Native Part primitives and Boolean expressions update the geometry; no Python feature proxy or external module is needed to edit the saved file. Intermediate features remain available in the tree but are hidden. Final parts are Tray, Lid and BlankCarrier.

The initial overall size is **75 × 40 × 25 mm**, purely for demonstrating the design. Wall and floor are 2 mm. The integral divider creates a nominal 18 mm rear electronics bay and a 51.5 mm front bay, each nominally 36 mm wide; corner bosses and the contact carrier consume some of that space. The divider is 12 mm high with a 6 × 4 mm top wire notch. These are not cell or board fit specifications. There are no assumed cell sizes, cell count, board dimensions or electrical requirements.

The lid has four clearance holes and shallow head recesses, with an interrupted locating tongue. Four tray bosses have pilot holes. Hole sizes are provisional; choose a real screw, engagement length and plastic-compatible attachment method before use. The lid is flush with the outside envelope. The front blank carrier has a retaining flange on the inside; remove the lid to withdraw the carrier into the cavity. It has no terminals, electrical openings or fasteners. Its eventual retention and contact hardware require design after measuring the original. A complete rail/latch/contact mechanism has not been reverse engineered.

Run `export_current.FCMacro` from FreeCAD's Macro dialog after editing to save the current document and regenerate STEP/STL files alongside the macro. It checks single-solid validity, closed meshes and part interference before exporting. Preserve your originals if you want both revisions. `build_enclosure.FCMacro` constructs a **new default model**, not your edited version; it overwrites the supplied default filenames.

STEP files retain the assembled coordinate system: X is the long/insertion axis, X=0 is the assumed contact end, Y is width, Z=0 is the bottom, and Z=Height is the lid outer face. `assembly_UNVERIFIED.step` contains three separate solids. Individual STEP files are also supplied. STL files use mm and are separately translated to the bed. The lid is flipped with its outside face down; the carrier has its flange face down. Recheck support needs and fit in the slicer. STEP/STL exports do not retain the native parameter history.

## Measurements required before fitting to a camera

All rows below are **unverified**. Measure the original and camera opening using calipers where possible. Photographs can locate features and estimate planar dimensions, but perspective, lens distortion and the height above the ruled paper limit accuracy. Include orthogonal views of every face, ruler spacing, and close-ups of the contact end and latch. Depths and hidden features require direct measurement.

| Measure on original / camera | Parameters or design action |
|---|---|
| Overall envelope at multiple sections; insertion direction; shoulders, corner radii and chamfers | Length, Width, Height; add measured outline transitions (current model is rectangular with sharp corners) |
| Opening clearance and insertion stop position | Establish datums and actual fit allowance before scaling the model |
| Both guide profiles, start/stop positions, depth and height | RailStart, RailLength, RailDepth, RailZ, RailHeight; current grooves are symmetrical illustrative reliefs, not verified guides |
| Actual locking feature, catch travel, retention load, access and release action | LatchWidth, LatchHeight, LatchZ, LatchDepth only describe a rectangular recess; replace with measured mechanism |
| Contact block outline, face depth, terminal count, spacing and protrusion | WindowWidth, WindowHeight, WindowZ, carrier parameters; design an actual insulated terminal carrier separately |
| Interior original walls, ribs and available volume | Wall, Floor, DividerThickness, DividerHeight and bay lengths |
| Actual cell pack and board envelopes including insulation, leads and strain relief | ElectronicsLength and cavity allocation; no component layout has been specified |
| Lid removal path and camera external clearance | LidThickness, TongueDepth, TongueWall, FitGap and fastener locations |
| Screw type, pilot, clearance, head and engagement | BossRadius, BossInset, PilotDiameter, ClearanceDiameter, HeadDiameter, HeadDepth |
| Printer/material shrinkage and sliding fit | Print a small fit coupon; tune FitGap and CarrierGap independently |

No voltage, chemistry, capacity, charging scheme, polarity, pinout, communication protocol, protection circuitry or camera compatibility is specified. Mechanical dimensions do not establish electrical suitability. Check fit with an empty, unpowered enclosure only after verifying the external geometry.

## Parameter limits

Dimensions are exposed for editing, not automatically constrained into a valid design for every combination. Keep positive cavity and bay lengths, divider top below the lid tongue, grooves shallower than the wall and within the side faces, and the latch recess shallower than the wall. Keep window and flange clear of the floor, lid tongue and bosses. Keep boss cylinders connected to the walls, pilot diameter below clearance diameter, head diameter smaller than the boss diameter, and head depth less than lid thickness. Keep tongue wall and engagement positive and the interrupted tongue segments clear of bosses. Recheck the smallest wall thickness and the actual assembly clearances after every substantial change. An export failure means the parameter combination needs correction; do not bypass it.

## Verification performed

FreeCAD 1.0.2 generated the native model and exports. The three default parts are valid single solids with closed STL meshes. Pairwise assembled solid intersection is zero within 0.000001 mm³. Changing Length from 75 to 80 mm recomputed the native expression model and passed the same solid/interference checks; the default was then restored. See `validation.json` for numerical results. These checks address CAD integrity, not physical fit, strength, thermal behavior or camera functionality.

Native expression approach follows the [FreeCAD expression documentation](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Expressions.md) and [Spreadsheet workbench documentation](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Spreadsheet_Workbench.md).
