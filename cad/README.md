# Finger models (STL)

Exported from Onshape on 17 Nov 2026. The source is the Onshape document `UMI_soft_finger_NOFINS`, built from the UMI soft finger. All four share the same outer envelope and mounting (3 through holes of 4.0 mm, lug), so they fit the UMI handheld gripper and the WSG-50 mount the same way.

![Finger models](../docs/images/finger_models.png)

| File | Used for | Size (mm) | Volume | Notes |
|---|---|---|---|---|
| `finger_finned_original.stl` | **Opaque flexible** (orange TPU 95A), **translucent flexible** (Flexible 80A), **opaque rigid** (orange PLA) | 40 x 25.8 x 123.36 | 47,027 mm3 (47.0 mL) | The UMI fin-ray finger. PreForm reports 47.31 mL. |
| `finger_fully_solid.stl` | **Clear rigid** (Clear V5) | 40 x 25.8 x 123.36 | 84,875 mm3 (84.9 mL) | Fins filled in so the camera looks through one clear block. Printed in tests 6, 8, 9, 10. |
| `finger_frame_v1_nofins.stl` | Not used | 40 x 25.8 x 123.36 | 28,912 mm3 | Open window, 1.5 mm min wall. Test 7: too fragile. |
| `finger_frame_v4_reinforced.stl` | Not used | 40 x 25.8 x 123.36 | 33,407 mm3 | Open window, 2.75 mm min wall (2 mm inner fillet). Test 11. Dropped because the camera sees the background through the window. |

All meshes are watertight single bodies (checked with trimesh).

## Making a pair

A gripper needs a left and a right finger: mirror images, with the lug on opposite sides. Mirror the STL in the slicer for the second finger. The frame mesh is symmetric across the 25.8 mm thickness, so for the frames the same STL serves both.

For the clear finger, the face printed against the build plate comes out clearer. Orient both fingers of a pair so the face the camera looks through is the plate side (see [../docs/fingers/03-sla-prints.md](../docs/fingers/03-sla-prints.md)).

## Onshape model

- Variables: `#width` 25.8 mm, `#thick_fin_width` 2.4, `#thin_fin_width` 1.2, `#contact_wall_width` 1.8.
- `Extrude 3` (folder `thick_fins`) makes the solid body. The fins are ribs on top of it.
- The frame is cut with `Extrude 1` (Remove, `fin_area` region, through all), then `Move face 1` (wall offset) and `Fillet 3` (inner corner).
