# Kodak DCS Pro 14n — measured revision R7

R7 uses the user's measured dimensions and splits the model into two native FreeCAD assembly containers: **BatterySegmentAssembly** (Tray, Lid and ContactNose) and **HandleAssembly** (Handle). All four parts have separate STL and STEP exports. The full assembly, battery segment assembly and handle assembly also have individual STEP files. The printed handle is attached through its projecting tab using two countersunk screws; hardware is not included in the CAD.

## Measured exterior and slot geometry

| Parameter | R7 value / interpretation |
|---|---|
| Overall axial length | 135 mm |
| Battery segment thickness | 13.5 mm |
| Handle thickness | 18 mm |
| Handle axial main portion | 19 mm, entered as CapLength; see datum note below |
| Handle tab width | 22 mm |
| Large opening | Nearest edge Y=4.44 mm; width 3 mm |
| Five narrow openings | Width 1.37 mm; nearest edges Y=8.78, 14.0475, 19.315, 24.5825, 29.85 mm |
| Narrow slot pitch | (29.85−8.78)/4 = 5.2675 mm |
| Near/bottom edge in handle-right broad-face view | 3 mm inward, 7.85 mm Z drop from the top face |
| Far/top edge in the same view | 6 mm inward, 7.85 mm Z drop from the top face |
| Half-cylinder indent | User-specified radius/depth 2 mm |

All slot offsets are to the nearest opening edge, as confirmed by the user. They are positioned directly from Y=0, the near/bottom long edge in the handle-right view. They remain open on the broad top face. The 6 mm and 3 mm bevels are on **opposite Y sides**, not stacked above/below one another in Z. Both descend from Z=13.5 to Z=5.65 mm. The main body width is still the provisional 40 mm, so the top flat spans Y=3..34 mm. These asymmetric slopes continue from the connector end to the handle shoulder at X=116 mm.

The measured 19 mm handle dimension is currently mapped to the main handle portion X=116..135 mm. The projecting tab remains an estimated 9 mm long and extends to X=107 mm; its overall axial span including that tab is therefore 28 mm. If the 19 mm measurement instead includes the projecting tab, CapLength and TabLength must be revised before printing. The model makes this datum mapping explicit rather than treating the unmeasured tab length as confirmed.

## Handle attachment and print separation

The separate handle has two **90-degree included-angle conical countersinks**, not flat counterbores. Defaults are 2.4 mm shank clearance, 4.5 mm head diameter and 1.05 mm countersink depth. The tab remains an estimated 2 mm thick and its two screw centers are provisionally 12 mm apart. Each hole aligns with a 1.8 mm pilot in a 6 mm receiver boss beneath the battery segment's fixed rear roof. The pilots leave a nominal 0.8 mm closed bottom in each boss; screw engagement and length must be selected accordingly. These sizes are new mechanical allowances, not confirmed screw specifications. Choose compatible hardware and tune the pilots to your print/material; do not infer a ready-to-order screw length from the model.

The tab seats on the fixed roof at Z=13.5 mm. A 0.2 mm axial separation is provided between the main handle face and the battery segment end, while the tab spans the joint. With screws removed, the handle can withdraw axially; checks at 1, 5 and 20 mm withdrawal showed no solid collision. The lid is separately removable ahead of the tab/roof strip. Its front screw bosses were shifted behind the indent backing pad and all four axes moved inward to retain stock behind the larger bevels.

The cavity follows offset versions of the outside slopes, leaving material behind the beveled walls. The inner slopes are inset 1.5 mm in Y, giving approximately 1.40 mm normal wall thickness at the 3 mm bevel and 1.19 mm at the 6 mm bevel; these are design allowances requiring strength and print review. The nose spigot also follows the sloped interior, with additional clearance. Compared with R5, usable internal volume and the opening for electronics installation are reduced. Check actual cells, board, insulation, leads and fasteners against the final cavity. No components or electrical behavior are specified.

STLs are in mm and translated independently to the bed. The tray's flat bottom faces the bed. The lid's outside face faces the bed. **The handle's rear face faces the bed**, so its length builds vertically toward the projecting tab. Check slicer previews for the lock recess, countersinks, tab, nose spigot, groove and other overhangs; support-free printing is not guaranteed. STEP exports keep the assembled coordinate system.

## Editing and exports

Open `Kodak14n_Photo_R7_FIT_UNVERIFIED.FCStd` in FreeCAD 1.0 or later and edit column B of **Parameters**. The native expression/Sketcher/Part feature model remains editable without Python feature plugins. `parameters.csv` records all defaults and their provenance. `export_R7.FCMacro` validates, saves and refreshes all four part exports and all three assembly STEP exports. The builder macro in the parent directory creates a fresh default R7 document into `measured_revision_R7`; it overwrites default outputs and does not preserve custom edits.

Small underside and connector-end bevels are still provisional at 1 mm (EndEdgeBevel). They are independent of the two measured major long-edge bevels. Width 40 mm, handle width 46 mm, handle curvature, tab length/thickness, screw spacing, slot axial length/depth, groove axial location/length and original lock-seat dimensions still require measurement. The original rotary locking mechanism and finger recesses are not reconstructed. The cap includes a provisional empty seat and axle passage only. No terminal metal, wiring, pinout, chemistry, cell count, charging or protection design has been inferred.

The four default parts pass solid validity, closed STL and assembled noninterference checks. Additional checks cover measured slot offsets, the unequal bevel dimensions, countersink geometry and alignment, axial handle separation, native parameter changes, saved-file reopening, and STEP reimports with 4/3/1 solids for the full/battery/handle exports. Defaults were restored after parameter edits; see `validation.json`. These checks establish CAD integrity, not physical camera fit or strength.
