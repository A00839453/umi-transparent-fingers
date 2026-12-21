# Finding: the lab's lenses are not the lens UMI is calibrated for

Found 3 to 9 Dec 2026. This explains the SLAM crashes, the low demo yield and the step-06 failure.

## Summary

UMI's camera parameters (intrinsics JSON and ORB-SLAM3 settings) are for a **GoPro HERO9 + Max Lens Mod 1.0**. The lenses in the lab give a **larger (magnified) image**. With UMI's parameters, every distance computed from the image comes out about **0.82 of the real value**, so the finger tags appear about 1.5 cm closer than they are. Step 06 rejects all of them, and SLAM works with a wrong camera model.

## What matches UMI (checked)

| Item | Check |
|---|---|
| Camera | GoPro HERO9 Black, Labs firmware `HD9.01.01.72.70`, UMI settings QR, HEVC 2704x2028 at 60000/1001 fps. UMI's example session (`~/umi_ref/example_demo_session`, camera serial C3441328164125) has the **same firmware tag and video mode** (ffprobe). |
| Gripper | Printed parts match the Onshape CAD within about 1 mm (see [03-wsg50-and-gripper.md](03-wsg50-and-gripper.md)) |
| Markers | Finger tags 16 mm black square (caliper 16.05 mm); table marker 160 mm, DICT_4X4_50 ID 13 |
| Camera setting | Max Lens Mod **off** (correct for UMI: with it on the camera dewarps the image and records GH files) |

## What differs

### Finger-tag depth (same pipeline steps 00 and 04, same config)

| Session | Finger tag depth (median) |
|---|---|
| UMI example session | 0.068 to 0.071 m (tag 0: 0.0711, tag 1: 0.0683 to 0.0688) |
| Ours, HERO12 (s2) | 0.056 to 0.060 m |
| Ours, HERO9 + unlabeled lens (s4) | 0.052 to 0.058 m |
| Real distance (ruler, lens front to tag centre) | 67 to 68 mm, so about 70+ mm to the optical centre |

Step 06 keeps a tag only between 0.064 and 0.080 m, so **every** gripper-width sample was rejected.

### Fisheye image circle width

Measured on the raw 2704 px frame: row through the centre, threshold 40, frame 60 (`scripts/pipeline_checks/measure_fisheye_circle.py`).

| Video | Circle width | vs UMI |
|---|---|---|
| UMI example mapping (Max Lens Mod 1.0) | 2162 px | reference |
| Our unlabeled lens on HERO9 (s4 mapping) | 2644 px | **+22%** |
| Our **Max Lens Mod 2.0** on HERO9 (GX010016) | 2438 px | **+13%** |

The +22% matches the depth error exactly: 0.071 / 0.058 = 1.22.

A second measurement with threshold 12 saturated at 2704 px for every video (noise in the black border) and is not valid.

## Consequences

- **Step 06:** no gripper widths, no dataset.
- **SLAM (very likely, not proven):** ORB-SLAM3 uses the same wrong camera model.
  - Mapping crashed in most runs and was non-deterministic.
  - The marker position in the map varied by 36 to 160 cm across the mapping video (step 05).
  - Only 3 of 5 demos localized.
  - Adding texture to the scene (brick-pattern poster) did not change this, which also points to the camera model rather than the scene.
- **Data recorded so far (s1 to s4) is not usable for the study.**

## Things that were tried and were wrong (do not repeat)

| Hypothesis | Why it was wrong |
|---|---|
| Finger tags are 20 mm, not 16 mm | 20 mm included the white border. ArUco size is the black square: 16.05 mm. |
| The gripper geometry is different | Matches the CAD within 1 mm |
| The HERO12 camera is the cause | The HERO9 gave the same wrong depths |
| The Max Lens Mod setting is wrong | ON dewarps the image; OFF is correct for UMI |
| Change `--nominal_z` to 0.056 | Lets step 06 run but keeps every measurement about 18% too small and leaves SLAM with the wrong model |
| The scene needs more texture | Added; no change. Still worth having once the lens is fixed. |

## Options that were considered

1. **Buy two Max Lens Mod 1.0** (gripper + robot camera): the pipeline then works unchanged. Not possible (no budget).
2. **Recalibrate a lens the lab has.** Chosen. Keep the HERO9 body (firmware, IMU and video mode match UMI) and calibrate the **Max Lens Mod 2.0**. Procedure: [07-lens-recalibration.md](07-lens-recalibration.md).

Whatever is used, the **same camera and lens model** must be on the handheld gripper and on the Franka, for all four finger pairs.
