# Calibrating a different lens for the UMI pipeline

Status at handoff: **procedure written and the script tested on synthetic data; not yet run on the real lens.** This is the next step of the project.

Setup being calibrated: **GoPro HERO9 Black (Labs firmware, UMI QR settings) + Max Lens Mod 2.0**, camera Max Lens Mod setting OFF. The HERO9 body is the same as UMI's, so the IMU, the video mode and the IMU-to-camera rotation stay valid. Only the lens parameters change.

## What has to change

| Where | What | How |
|---|---|---|
| Intrinsics JSON (steps 04, 06, 07) | Focal length, centre, distortion at 2704x2028 | `calibrate_fisheye.py` writes it |
| ORB-SLAM3 settings yaml (steps 02, 03) | Same parameters, scaled to the SLAM image size | Copy UMI's yaml out of the docker, replace the camera values, mount it |
| SLAM / gripper mask (steps 02, 03, 07, deployment) | Polygons over the fingers and mirrors | Check with an overlay; adjust only if needed |

## Step by step

### 1. Lens and camera

- Fit a Max Lens Mod 2.0 on each HERO9 (gripper and robot). Camera setting **Max Lens Mod OFF**.
- Record a short clip and run:
  `python scripts/pipeline_checks/measure_fisheye_circle.py clip.MP4`
  Expect about 2438 px.

### 2. Board

- Print `assets/checkerboard_A4_10x7_25mm.pdf` at 100%. It has 10x7 squares, which is **9x6 inner corners**.
- Tape it **flat** on rigid cardboard or a clipboard. A bent board ruins the calibration.
- Measure one square with a caliper (it does not need to be exactly 25 mm).

### 3. Calibration video (about 60 to 90 s)

- Good, even light. Move **slowly** to avoid motion blur.
- Cover the **whole** fisheye circle: centre, all four corners and the edges. Close and far. Tilted in different directions, up to about 45 degrees.
- The edges matter most for a fisheye. If the script's coverage grid shows zeros at the edges, record again.
- The gripper fingers can be in the image. Keep the board fully visible in the frames you want used.

### 4. Run the calibration

```bash
conda activate umi
cp -r ~/universal_manipulation_interface/example/calibration ~/umi_data/calibration_mod2
python scripts/lens_calibration/calibrate_fisheye.py \
  --video /path/to/GX01xxxx.MP4 --square_mm <measured> \
  --out ~/umi_data/calibration_mod2/gopro_intrinsics_2_7k.json --debug_dir /tmp/calib_debug
```

- Check the RMS reprojection error. UMI's own calibration is 0.29 px; aim for under 0.5.
- The focal length should come out larger than UMI's 796.85 (the image is magnified).
- The centre should be near (1352, 1014).
- `aruco_config.yaml` stays the same (tag sizes do not change).

### 5. ORB-SLAM3 settings file

```bash
mkdir -p ~/umi_data/slam_settings
docker run --rm chicheng/orb_slam3:latest \
  cat /ORB_SLAM3/Examples/Monocular-Inertial/gopro10_maxlens_fisheye_setting_v1_720.yaml \
  > ~/umi_data/slam_settings/gopro9_maxlens2_720.yaml
```

- Open the copy and find the camera width/height and the fx, fy, cx, cy, k1 to k4 keys. Their names depend on the file version, e.g. `Camera1.fx` or `Camera.fx`.
- **Sanity check before editing:** UMI's focal 796.85 scaled to the SLAM width (960 / 2704 = 0.355) is 282.9. If the yaml's fx is about that, the yaml is a plain downscale of the JSON and the values in `<out>_orbslam_values.txt` can be pasted in directly.
  - If the yaml uses another width, rerun the script with `--slam_width <that width>`.
  - If fx does not match at all, stop: the yaml uses a different model and needs more thought.
- Replace only the camera intrinsics and distortion. **Leave the IMU section and the IMU-to-camera transform as they are.** The rotation is set by the HERO9 body; the lens changes the translation by a few mm. A full camera-IMU calibration (UMI credits OpenImuCameraCalibrator) would be more exact, but try without it first.

### 6. Point the pipeline at the new files

- Intrinsics JSON: run the pipeline with `-c ~/umi_data/calibration_mod2`. Steps 04 to 06 read it from there.
- **Check step 07 separately:** it looks for `<session>/calibration/gopro_intrinsics_2_7k.json` (lines 57 to 63 of `07_generate_replay_buffer.py`), but only when `--out_fov` is set. With the default it is not used.
- Yaml: in `scripts_slam_pipeline/02_create_map.py` (line 80) and `03_batch_slam.py` (line 117):
  - add a volume to the `docker run` command;
  - change the `--setting` path.

  Keep the original files as `.bak`.
  ```python
  '--volume', os.path.expanduser('~/umi_data/slam_settings') + ':/settings',
  ...
  '--setting', '/settings/gopro9_maxlens2_720.yaml',
  ```

### 7. Check the mask

The mask polygons (`draw_predefined_mask` in `umi/common/cv_util.py`) were drawn for UMI's lens. With a 13% larger image, the fingers and mirrors appear bigger and shifted.

- Run `scripts/pipeline_checks/mask_marker_check.py` on a mapping frame and look at the overlay. The red area must cover the fingers and the gripper body.
- If parts of the fingers stick out, adjust the finger and gripper polygons. Moving fingers in the unmasked area confuse SLAM.
- The **mirror** polygons also decide what `--mirror_swap` flips, in step 07 and in `eval_real.py`. Check that they line up with the mirrors in the new image.
- Any change to the polygons must be the same in training and deployment.

### 8. Validate before recording demos

1. Record a pilot: mapping, calibration, 2 or 3 demos.
2. Run the pipeline up to step 04, then `scripts/pipeline_checks/finger_tag_depth.py <session>/demos`. **Finger tags must be about 0.07 m (0.064 to 0.080).** If not, the calibration is wrong; do not continue.
3. Step 02 should succeed on the first or second try. Step 05's tag-to-SLAM standard deviation should be a few cm (s2 gave under 1 cm), not tens of cm.
4. Step 06 should keep the demos, and step 07 should write `dataset.zarr.zip`.

### 9. Deployment

The robot camera must have the same lens (Max Lens Mod 2.0). `eval_real.py` only uses an intrinsics file with `--sim_fov`, so no change is needed there. But the mask and mirror polygons above apply to the deployment image too.

## If it does not work

- Detections too few: check that `--cols/--rows` are the inner corners (9 and 6 for the provided board), slow down, add light.
- High RMS (> 1 px): blurry frames or a bent board. Re-record.
- Fallback: OpenImuCameraCalibrator (https://github.com/urbste/OpenImuCameraCalibrator), which UMI used for its own calibration. It can also calibrate the camera-IMU transform. A user in UMI GitHub issue #41 recalibrated a non-standard lens this way and replaced both the intrinsics JSON and the ORB-SLAM3 yaml.
