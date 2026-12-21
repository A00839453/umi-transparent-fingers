# Recording UMI data

## What a session is

A dataset is one or more **sessions**, each recorded in one place. Each session has:
1. one **mapping** video (builds the SLAM map);
2. one **gripper calibration** video (learns the finger-tag range);
3. N **demo** videos.

The UMI guide recommends **200 demos for one task in a fixed environment**.

## Procedure (from the UMI Data Collection Instruction)

0. Camera ready: GoPro Labs firmware, UMI settings QR, timecode QR ([03-wsg50-and-gripper.md](03-wsg50-and-gripper.md)).
1. **Mapping video** (about 60 s), with the 160 mm table marker (ID 13) in the middle of the workspace:
   - **Step 1 (20 s):** hold the gripper **high above the table** so the marker looks small and centred in the fisheye circle, well clear of the fingers. Move slowly left and right while looking at the marker.
   - **Step 2 (10 s):** slowly rotate to scan the surroundings.
   - **Step 3 (30 s):** move as you would during the task to cover the whole workspace densely.
2. **Gripper calibration video:** open and close the gripper 5 times. In the guide's video the marker is in view (looking down at the table).
3. **Demos:** remove the marker, then do the task. Repeat. Other static objects on the table stay where they are.

### Lessons from the pilots

- **The marker must be clearly detected in the first seconds of the mapping video, outside the gripper mask.** In every crashed run ORB-SLAM3 initialized without the marker. In s3 the marker sat at the edge of the masked gripper area, so SLAM could not see it. Check a new mapping video with `scripts/pipeline_checks/marker_per_second.py` and `mask_marker_check.py` before running SLAM.
- The scene needs texture. The UMI guide says to avoid large plain surfaces (white walls, plain tables). UMI's own example demo has several static objects around the task (game controllers, jars, a mug and saucer). Add a few fixed, matte objects on the table away from the plate and the gripper path, and keep them identical for all sessions.
  - A brick-pattern poster on the white panel was added in December. It did not change SLAM results, but those runs had the lens problem, so keep it.
- Keep the Franka parked in one fixed pose (or out of view) during recording. A static arm in the background is not a confound between finger pairs, but at deployment it will not be there.
- Do not mix demos recorded in different scene layouts in one session.

## Files

- Copy only the `.MP4` files from `DCIM/100GOPRO`. The `.LRV` (low-res proxy) and `.THM` (thumbnail) files are not used.
- Layout expected by `scripts_slam_pipeline/00_process_videos.py`:
  ```
  <session>/raw_videos/mapping.mp4                     # otherwise the largest file is renamed to this
  <session>/raw_videos/gripper_calibration/GX01xxxx.MP4 # otherwise the first video per camera serial is used
  <session>/raw_videos/GX01xxxx.MP4 ...                 # demos
  ```
  Name and place mapping and calibration explicitly. Record in a fixed order (mapping, calibration, demos) and write down the file names.

## Study scene and task

- Black table, pale blue plate with four fake fruits: a strawberry, a lime, a peach and probably a pomegranate.
- Task: **pick the strawberry from the plate, always the strawberry.**
- Recommended variation (not yet applied):
  - keep the plate and marker spot taped;
  - change the strawberry's position on the plate between demos, from a fixed list of positions cycled the same way for every finger pair;
  - start the gripper from slightly different poses.

  A policy trained on one fixed layout memorizes it.

## Pilot sessions (all unusable for the study: wrong lens model)

| Session | Date | Camera | Files | Outcome |
|---|---|---|---|---|
| `straw_tpu_opaque_s1` | 26 Nov | HERO12 (serial C3501325973370) | GX011182 mapping, GX011183 calibration, GX011184 to 88 demos | Marker never detected (crumpled print, wrong orientation). ORB-SLAM3 segfault (exit 139), no map. |
| `straw_tpu_opaque_s2` | 26 Nov | HERO12 | GX011189 mapping, GX011190 calibration, GX011191 to 95 demos | Marker reprinted at 160 mm, detected 0 to 25 s. Pipeline step 02 wrote a 360-byte empty map. Manual rerun succeeded (109 keyframes, 23 MB). 3 of 5 demos localized. Step 06 failed (tag depth). |
| `straw_tpu_opaque_s3` | 30 Nov | HERO9 (serial C3441327934510), unlabeled lens | GX010004 mapping, GX010006 calibration, GX010008 to 12 demos | Step 02 crashed in the pipeline and by hand. Cause: marker straddling the edge of the gripper mask. |
| `straw_tpu_opaque_s4` | 2 to 3 Dec | HERO9, unlabeled lens | GX010013 mapping (gripper held high), GX010014 calibration, s3 demos | Marker used for init. Map built on the 2nd manual run (188 keyframes, 38 MB). 3 of 5 demos localized. Tag-to-map std [91.7, 36.2, 160.5] cm. Step 06 failed. |

All sessions are on the workstation under `~/umi_data/`.
