# Kodak DCS Pro 14n enclosure — photo-informed R2, FIT UNVERIFIED

This revision supersedes the earlier generic 75 × 40 × 25 mm concept. Ten supplied photographs show a long thin battery with a wider rear cap, a visible rotary lock, five narrow contact openings and one wider keyed opening. The user confirmed the main cutting-mat grid is **10 mm**. Dimensions below are approximate photo interpretations, not caliper measurements. The internal structure, lid screws and compartment layout are new design choices.

Open **Kodak14n_Photo_R2_FIT_UNVERIFIED.FCStd** in FreeCAD 1.0+. Edit column B in **Parameters**, then recompute. All geometry uses native expressions, primitives and Boolean features, so the saved file remains parametric without a custom Python module. Parameters distinguish PHOTO ESTIMATE, ASSUMPTION and DESIGN values. `parameters.csv` lists every default and its basis. The main grid spacing is a recorded calibration fact, not a global scaling control; edit the geometric parameters individually.

The three exported parts are **Tray** (including the enlarged curved cap), **Lid** (with transverse raised rib), and **ContactNose** (with five narrow slots and a larger keyed opening). The tray has a floor, screw bosses and an integral notched divider. Its rear electronics bay is nominally 20 mm long; the forward bay is nominally 91.1 mm long before local boss/nose intrusions. Nominal interior width is 37 mm and floor-to-lid clearance 10 mm, reduced near lid tongues. These dimensions do not specify a cell or electronics layout.

The contact nose has an internal spigot and two side screw provisions. The lid uses four recessed screw positions and two locating tongue strips. Fastener sizes, screw lengths, printed pilot diameters and engagement must be selected and checked. No metal contacts, wiring or electrical polarity assignment are modeled. The visible lock is represented by an empty cylindrical seat and an axial passage in the rear cap: **this is not a functioning latch or a validated mount for the original lock**. Measure the removed mechanism and design its retention and travel before fitting to the camera. The cap's quarter-round corner is a simplified interpretation of its side profile; other original edge radii and sculpted finger recesses remain unmodeled.

STEP exports use assembled coordinates: X=0 is the contact end, X=140 mm the rear cap end, Y=0 and Y=40 the main body sides, and Z=0 and Z=13 the main body bottom/top. The cap projects to Y=-3..43 and Z=-2..15 mm; the top rib reaches Z=13.7 mm. Individual STL files are independently translated to a zero bed datum and use mm. The lid STL is flipped so its outside faces the bed, but its raised rib prevents a fully flat bearing surface; **use appropriate supports or reorient in the slicer**. The cap's curved profile and negative bottom offset can also require supports for the tray. Check slicing rather than assuming any part prints without supports.

Run `export_R2.FCMacro` after changing the active document to save it and refresh STEP/STL outputs. It validates solid integrity, part overlap and closed meshes before writing. The builder macro in the package makes a fresh default R2 document and overwrites the default R2 output filenames; it does not preserve your parameter edits. Keep your customized revision in its own folder.

## Photo estimates and what to measure

| Feature | R2 default | Photo interpretation / remaining verification |
|---|---:|---|
| Total axial length | 140 mm | Around 14 grid intervals; plausible photo range roughly 134–144 mm. Measure stop-to-contact datum directly. |
| Main body width | 40 mm | Around 4 intervals; roughly 37–41 mm across views. Measure width at front, middle and rear. |
| Main body thickness | 13 mm | Side views suggest roughly 11–14 mm. Thickness is especially sensitive to perspective. |
| Rear cap length / width / thickness | 18 / 46 / 17 mm | Approximate widened cap silhouette; measure projections and all camera-facing stops. |
| Cap corner radius | 6 mm | Simplified curve, not fitted from an orthographic profile. |
| Narrow contact openings | 5 × 1.8 mm, 5.5 mm pitch | Five visible narrow openings; equal pitch approximation. Measure each center independently. |
| Slot axial length / internal depth | 6 / 4 mm | Length is a photo estimate; internal depth is an assumption. Requires original block measurement. |
| Wide key opening | 3.5 mm at Y=34 mm | Sixth wider opening visible. Coordinate handedness and size need checking against the camera. |
| Raised transverse rib | 20 × 3 × 0.7 mm at X=16 mm | Position and broad outline from photos; protrusion height is assumed. |
| Rotary lock seat / depth / axle | Ø11 / 4 / Ø3 mm | Diameter is a coarse visual estimate; depth and axle are provisional. No locking action designed. |
| Walls, lid, pilots and internal divider | See Parameters | New design allowances, not deductions about the original interior. |

The ranges above describe uncertainty in visual interpretation; they are not statistical bounds or manufacturing tolerances. The battery is elevated above the mat. Local grid scaling therefore contains parallax even where the mat appears square. Grid points behind/around the battery cannot fully correct its elevated surfaces without camera calibration or a known object-plane dimension. No claim of submillimeter photo accuracy is made. No clearance has been silently subtracted from the photo-derived exterior dimensions.

The original camera guides and lock engagement are not established from these views. Unsupported generic grooves from R1 were removed; the side seam in the photographs was not treated as proof of a guide groove. Compare the actual camera cavity and original cross-section before adding rails, shoulders, bevels or notches. Use a small empty fit sample first, after correcting the measured dimensions.

## Source observations

The images are identified by the beginning of their supplied clipboard filenames (all ten were visible in the user message):

| Photo | Observation used |
|---|---|
| 53d1ffd4 | End-on contact block: five narrow slots and one larger opening; asymmetrical outline. Hand and oblique view prevent reliable scaling. |
| 0c56d84a | Rear end cap and rotary lock face, curved external cap. |
| 84fd33a6 | Broad face and grid: body/cap proportions, transverse rib, contact end and cap screw flange. |
| ee1221e5 | Thin side profile and cap height transition; longitudinal shell seam. |
| 0e7d458a | Opposite broad face and label; overall proportions and cap screw layout. |
| 2102135b | Close contact region: five narrow openings and transverse raised feature. |
| 49404097 | Oblique lock detail; hidden mechanism and engagement cannot be measured. |
| e22670f8 | Full broad face, asymmetric keyed sixth opening and terminal markings. Markings are recorded visually, not assigned to modeled circuitry. |
| 531fa304 | Side profile with curved cap and shell seam. |
| f00e15fc | Opposite side profile, thickness and cap transition. |

The label visibly states Li-ion, 7.4 Volts and 1700 mAh on the photographed pack. This is only a transcription of that pack's label, not a validated specification for the camera or a proposed cell/charging design. No cell count, replacement chemistry, protection, charging, terminal mapping or communication protocol has been inferred.

## Checks and editing limits

FreeCAD 1.0.2 generated three valid single solids, closed STL meshes and no assembled part overlap within 0.000001 mm³. Independent Length=145, Width=42 and Height=14 mm changes passed recompute and the same assembly checks; defaults were restored. See `validation.json`.

The parameter sheet is not an automatic design solver: keep positive cavity/bay lengths, the divider below the lid tongues, the cap radius below the cap dimensions, holes inside their mounting stock, and contact openings clear of one another and the flange. Increasing slot pitch does not automatically move the wide key opening. Check every actual slot center against the original. Keep the boss cylinders joined to the walls and the side tongue strips clear of both bosses and the divider. Verify minimum walls, hardware accessibility and mechanical strength after editing. CAD validity checks cannot establish camera fit, retention strength, print quality or electrical suitability.
