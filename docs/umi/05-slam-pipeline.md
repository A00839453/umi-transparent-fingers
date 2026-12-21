# The UMI SLAM pipeline

Turns a session of GoPro videos into a training dataset. Run on the workstation:

```bash
conda activate umi
cd ~/universal_manipulation_interface
python run_slam_pipeline.py ~/umi_data/<session>                  # steps 00 to 06
python scripts_slam_pipeline/07_generate_replay_buffer.py \
  -o ~/umi_data/<session>/dataset.zarr.zip ~/umi_data/<session>   # step 07
```

`run_slam_pipeline.py` takes `-c <calibration_dir>` to use a different calibration folder (default `example/calibration`). That folder must contain `gopro_intrinsics_2_7k.json` and `aruco_config.yaml`.

## What each step does

| Step | Script | Does | Output |
|---|---|---|---|
| 00 | `00_process_videos.py` | Sorts `raw_videos` into `demos/` per video | `demos/mapping`, `demos/gripper_calibration_*`, `demos/demo_*` |
| 01 | `01_extract_gopro_imu.py` | Extracts the GoPro IMU (GPMF) with a docker | `imu_data.json` per video |
| 02 | `02_create_map.py` | ORB-SLAM3 (docker `chicheng/orb_slam3`, `gopro_slam`) builds the map from the mapping video, with the gripper/mirror mask | `demos/mapping/map_atlas.osa`, `mapping_camera_trajectory.csv` |
| 03 | `03_batch_slam.py` | Localizes every video in that map | `camera_trajectory.csv` per demo |
| 04 | `04_detect_aruco.py` | Detects ArUco tags and their 3D pose with the **intrinsics JSON** | `tag_detection.pkl` per video |
| 05 | `05_run_calibrations.py` | Table-marker-to-SLAM transform; gripper width range from the calibration video | `tx_slam_tag.json`, gripper range |
| 06 | `06_generate_dataset_plan.py` | Matches trajectories and gripper widths per demo | `dataset_plan.pkl` |
| 07 | `07_generate_replay_buffer.py` | Crops/resizes images to 224x224 and writes the dataset | `dataset.zarr.zip` |

## Where the camera model is hardcoded

| Used by | File | Notes |
|---|---|---|
| Steps 04, 06, 07 (tags, gripper width, image processing) | `example/calibration/gopro_intrinsics_2_7k.json` | Fisheye (Kannala-Brandt) model at 2704x2028: f 796.85, centre (1354.4, 1011.5), k1 to k4 |
| Steps 02, 03 (ORB-SLAM3) | `/ORB_SLAM3/Examples/Monocular-Inertial/gopro10_maxlens_fisheye_setting_v1_720.yaml` **inside the docker image**, path written in `02_create_map.py` line 80 and `03_batch_slam.py` line 117 | Camera intrinsics at 720p plus the IMU-to-camera transform and IMU noise |
| Steps 02, 03 (mask) | `draw_predefined_mask()` in `umi/common/cv_util.py` | Polygons in normalized image coordinates. Assumes UMI's lens framing. |
| Step 06 (tag filter) | `get_gripper_width(nominal_z=0.072, z_tolerance=0.008)` in `cv_util.py` line 220, `--nominal_z` option in step 06 | Keeps a finger tag only if its depth is 0.064 to 0.080 m |

The docker image (`chicheng/orb_slam3`) has settings only for:
- `gopro10_maxlens` (4 variants);
- `gopro9_maxlens`;
- `gopro9_wide`.

There is nothing for Max Lens Mod 2.0 or HERO12. To use another lens, see [07-lens-recalibration.md](07-lens-recalibration.md).

## Known problems and fixes

### Step 02 crashes (exit 139) or writes an empty map

- `returncode 139` is a segmentation fault inside `libORB_SLAM3.so` (`dmesg` shows a general protection fault at the same offset every time).
- The pipeline does not check the docker return code, only that `map_atlas.osa` exists. A crash after saving can leave a **360-byte empty map** that passes the check. Then every demo in step 03 loads an empty map (`keyframes 0`) and crashes.
- **Check the size**: a good map was 23 to 38 MB, with a `mapping_camera_trajectory.csv` of about 400 KB.
- The same video and command succeeded on one run and crashed on another (s2 and s4), so mapping is **non-deterministic** here.

Practical rule:
1. Run step 02 by hand with its own log files, until a multi-MB map is saved.
2. Back it up (`map_atlas_GOOD.osa`).
3. Rerun the pipeline. It skips step 02 when `demos/mapping/map_atlas.osa` exists.

Manual step 02 (same command the script builds; replace the paths):

```bash
cd ~/umi_data/<session>/demos/mapping
docker run --rm \
  --volume "$PWD":/data --volume "$PWD":/map \
  chicheng/orb_slam3:latest \
  /ORB_SLAM3/Examples/Monocular-Inertial/gopro_slam \
  --vocabulary /ORB_SLAM3/Vocabulary/ORBvoc.txt \
  --setting /ORB_SLAM3/Examples/Monocular-Inertial/gopro10_maxlens_fisheye_setting_v1_720.yaml \
  --input_video /data/raw_video.mp4 --input_imu_json /data/imu_data.json \
  --output_trajectory_csv /data/mapping_camera_trajectory.csv \
  --save_map /map/map_atlas.osa --mask_img /data/slam_mask.png \
  > map_manual_stdout.txt 2> map_manual_stderr.txt; echo "exit $?"
ls -lh map_atlas.osa mapping_camera_trajectory.csv
grep -c "tag_init_success=1" map_manual_stdout.txt   # must be > 0
```

`slam_mask.png` is written by `02_create_map.py`. If it is missing, run the pipeline once first.

**Every crash so far initialized the map without the table marker** (`tag_init_success=1` count = 0), and every success initialized with it. So: marker clearly in view and **outside the gripper mask** at the very start of the mapping video. See [04-data-collection.md](04-data-collection.md).

Do not press Ctrl-C during a manual run if you want its log: the next run overwrites it. Step 03 also overwrites `demos/mapping/slam_stdout.txt` (it re-runs the mapping video in localization mode), so the step-02 log from the pipeline is lost after step 03.

### Step 03: some demos fail (returncode 1)

- Log ends with `Relocalization() failed` / `Lost tracking on 60 >= 60 frames. Terminating!`: SLAM could not place the demo in the map.
- Pilot yield was 3 of 5 in both s2 and s4. At that yield, 200 usable demos needs about 330 recordings. Count the target as **usable demos after the pipeline**.

### Step 04 sits at 0/7 for minutes

- Seen once on s2, after step 03 had failed on every video. It was aborted.
- When step 03 worked, step 04 completed normally.

### Step 05: tag-to-SLAM standard deviation

- Prints the spread of the table marker's position across the mapping video.
- Good: s2 gave [0.70, 0.18, 0.78] cm.
- Bad: s4 gave [91.7, 36.2, 160.5] cm, i.e. the map's scale or the tag poses are inconsistent (consistent with the lens problem).

### Step 06: `IndexError: list index out of range` at `get_interp1d(gripper_timestamps, gripper_widths)`

- No gripper-width samples for a demo. All finger-tag detections were rejected by the depth filter (0.064 to 0.080 m) because they were measured at 0.052 to 0.058 m.
- **Do not fix this by changing the tag size or `--nominal_z`.** The tags are 16 mm and the real distance is about 0.07 m. The depth is wrong because the intrinsics do not match the lens. See [06-lens-mismatch.md](06-lens-mismatch.md).

### Step 07 and mirror swap

`07_generate_replay_buffer.py` has a `--mirror_swap` (`-ms`) flag, and deployment uses `eval_real.py --mirror_swap`. Use the **same setting in both** so training and deployment images match (not yet tested with our data).

## Useful checks (scripts in `scripts/pipeline_checks/`)

| Script | Answers |
|---|---|
| `marker_per_second.py` | Is ID 13 detected in the first seconds of the mapping video? |
| `mask_marker_check.py` | Is the marker outside the SLAM mask in a given frame? |
| `finger_tag_depth.py` | What depth are the finger tags measured at? (should be about 0.07 m) |
| `measure_fisheye_circle.py` | How wide is the fisheye image circle? (UMI: 2162 px) |
