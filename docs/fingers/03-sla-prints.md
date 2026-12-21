# SLA prints (Formlabs Form 4)

## Equipment

| Item | Detail |
|---|---|
| Printer | Formlabs Form 4 "JustParrot", **Flex build platforms only** (the lab has three, no standard platform) |
| Clear resin | Clear V5, its own cartridge and tank |
| Flexible resin | Flexible 80A Resin **v1.1** (RS-C2-FL80-11, dated 2025-07-24 and 2027-07-24), new tank and mixer |
| Wash | Formlabs wash machine with IPA |
| Cure | Form Cure, preset "Clear V5 Full Cure": 60 C, 5 min, no preheat |

## Process constants for all Clear V5 tests (3 to 11)

- Same resin, same IPA, layer 0.050 mm.
- Wash: default 10 min, one bath. Cure: the Clear V5 default.
- Only geometry and orientation changed between tests.

## Test log

| Test | Date | Part | Orientation | Result |
|---|---|---|---|---|
| 3 | 5 Nov | Finned finger | Slightly tilted on supports | Clearer than PETG, but **sanding** made it frosted and scratched |
| 4 | 5 Nov | Finned finger | Same as 3, no sanding, IPA only | Clearest finned print: text readable through it, slight yellow tint, support marks |
| 5 | 5 Nov | Finned finger | Flat on the plate, no supports | Clean contact face, no support marks, still yellow-green and slightly cloudy |
| 6 | 9 Nov | Solid (first try) | Flat inner (long) face on the plate | **Failed**: detached mid-print, error 1.1.6 "Mixer detected debris". Cause not found. Tank cleaned. |
| 7 | 9-10 Nov (after the tank cleaning, before test 8) | Frame v1 (open window, 1.5 mm walls) | Not recorded | Printed, but **too fragile**: the curved wall bends under finger pressure |
| 8 | 10 Nov | Solid #1 | Curved face toward FRONT in PreForm, flat on a broad face, no supports | **Success**, the clearest. A keyboard is readable through 25.8 mm, slightly blurred, grey-green tint |
| 9 | 11 Nov | Solid #2 | Same as 8 (accidental repeat) | Printed. 85.50 mL, about 3 h 02 min |
| 10 | 12 Nov | Solid #3 | Inner face toward FRONT | Printed, different orientation from 8 and 9 |
| 11 | 17 Nov | Frame v4 pair (2.75 mm min wall) | Both in one job, with supports | Printed, mirror pair, support marks along one edge. 85.36 mL with supports, 2 h 33 min |
| 12 | 17-18 Nov | **Flexible 80A**, finned finger | Tilted 20 deg, dense supports | Intact, ribs not torn, pale translucent (lilac in photos), **about 61 mL of supports** for a 47.31 mL part, hard to clean |

Photos of every test: [05-photos.md](05-photos.md).

## Findings

- **The face printed against the build plate is clearer** than the last-printed face. The plate surface is smoother than the side against the tank film.
  - For the study, the camera-facing face of each finger should be the clear one.
  - The two fingers of a pair are mirror images (lug on opposite sides), so repeating the same orientation is not enough.
  - Record each finger's plate-side face.
- The yellow-green tint did not change with orientation. Suspected: a film of dissolved resin from the single bath in old, cloudy IPA, plus thickness. Recommended: fresh IPA, two baths (the first in used IPA, the second clean), then compare under the same light.
- Rainbow colours seen when looking at a screen through the finger are birefringence from internal stress (polarized screen light), not a clarity defect.
- Sanding ruins clarity. If polishing, coat with clear resin or lacquer afterwards.

## Solid finger model (Onshape `UMI_soft_finger_NOFINS`)

STL files for every variant are in [`cad/`](../../cad/README.md).


- Variables: `#width` 25.8 mm, `#thick_fin_width` 2.4, `#thin_fin_width` 1.2, `#contact_wall_width` 1.8.
- `Extrude 3` (folder `thick_fins`) creates the solid body. The fins are ribs added on top, so the base body is already solid.
- Solid STL: 40 x 25.8 x 123.36 mm, 84,875 mm3 (about 85 mL), watertight, 3 through holes of 4.0 mm. The base holes take dowel pins.

Frame variants (open window, not used in the study):

| Version | Change | Volume | Min wall |
|---|---|---|---|
| v1 | shell only | 28,912 mm3 | 1.5 mm (too fragile) |
| v2 | wall offset | 33,095 mm3 | 2.14 mm |
| v3 | + 1.5 mm inner fillet | 33,272 mm3 | 2.61 mm |
| v4 | 2 mm inner fillet | 33,407 mm3 | 2.75 mm |

The frame was dropped: an open window is not a transparent finger (the camera would see the background through it).

## Flexible 80A notes

- **Build platform:** a Formlabs support article lists the Flex platform as incompatible with Flexible 80A, while the product page lists it as compatible.
  - Formlabs support (case 01583821, 17 Nov) confirmed **v1.1 prints fine on the Flex platform**.
  - The parts just do not pop off by flexing the plate; remove them by hand.
- **Layer height:** PreForm offers nothing below **0.100 mm** for v1.1 on this Form 4 (the Clear V5 parts are 0.050 mm).
- **Wash:**
  - use **IPA, not Formlabs Resin Washing Solution**, which Formlabs lists as not compatible with Flexible 80A;
  - v1.1: two washes of 10 + 10 min, fresh IPA for the second, IPA 90% or more;
  - keep this IPA separate from the Clear V5 wash.
- **Cure (v1.1):** 10 min at 60 C.
- **Orientation:** Formlabs recommends at least 20 degrees off the plate. Comparison in PreForm (LEFT view, 0.100 mm):

  | Option | Tilt | Time | Total | Supports | Raft | Touchpoints |
  |---|---|---|---|---|---|---|
  | A | 45 deg | 2 h 38 m | 86.32 mL | 27.67 mL | 11.34 mL | 426 |
  | B | 45 deg, other way | 2 h 31 m | 74.18 mL | 16.07 mL | 10.80 mL | 357 |
  | C | 20 deg | 2 h 26 m | 79.24 mL | 21.02 mL | 10.91 mL | 458 |
  | **D (chosen)** | 20 deg, other way | 2 h 20 m | **69.19 mL** | **11.95 mL** | **9.93 mL** | 359 |

  Direction matters more than angle. Option D puts the supports on the inner (gripping) face, which gets grip tape anyway. Cut the nubs flush so the tape sits flat.
- Support removal: flush cutters close to the surface, from the outside edges inward, a hobby knife for detail. It is harder than with rigid parts because the part flexes.
- Properties (Formlabs): Shore 80A, elongation 120%, tensile 8.9 MPa; translucent, not clear.

## Not recorded (fill in if known)

- Plate-side face of tests 8 to 10 and the orientation of test 7.
- Wash and cure actually used for tests 11 and 12, and whether test 12 was washed before support removal.
- Which solid pair (from tests 8 to 10) is used for the clear rigid cell.
- Stiffness hand test of frame v4 against v1.
