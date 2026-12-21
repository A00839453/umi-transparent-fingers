# Handoff: where things stand and what to do next

Written December 2026, at the end of the internship.

## In one paragraph

The UMI hardware works on the robot: the published UMI checkpoint runs on the Franka FR3 + WSG-50 and completed the cup task. All four finger pairs for the transparency study are printed. What does not work yet is turning **our own** recorded videos into a training dataset, because the GoPro lenses in the lab are not the lens UMI was calibrated for. The fix is to calibrate our lens and give the pipeline our own camera parameters. That calibration had just started when the internship ended.

## What works

- **Policy deployment on the Franka.** `eval_real.py` with `cup_wild_vit_l_1img.ckpt`, table at the height of the Franka base, `height_threshold 0.04`, `--mirror_swap`, start pose from `scripts/nuc/hold.py`. Full recipe: [umi/02-franka-deployment.md](umi/02-franka-deployment.md).
- **Robot stack.** Polymetis on the NUC (real-time kernel), UMI Franka interface server, WSG-50 over its own USB-Ethernet adapter. Start-up sequence: [umi/01-system-overview.md](umi/01-system-overview.md).
- **Fingers.** Orange TPU 95A (baseline), Flexible 80A (translucent, flexible), orange PLA (opaque, rigid), Clear V5 solid (clear, rigid). All designed and printed at least once; print settings in [fingers/](fingers/). Before collecting, confirm a finished pair for the robot and one for the handheld gripper in each cell (the records do not show the final Flexible 80A reprint or the PLA print result).
- **Recording procedure.** GoPro HERO9 with Labs firmware and the UMI QR settings, mapping / calibration / demo videos as in the UMI guide: [umi/04-data-collection.md](umi/04-data-collection.md).

## What is blocked and why

The SLAM pipeline fails or gives unusable output on our videos:
- ORB-SLAM3 mapping crashes in most runs and is non-deterministic.
- Only 3 of 5 pilot demos get localized.
- Step 06 rejects every gripper-width measurement, so no dataset is produced.

**Root cause: lens mismatch.** The fisheye image circle in our videos is 22% larger (unlabeled lens) or 13% larger (Max Lens Mod 2.0) than in UMI's example videos. UMI's camera parameters are hardcoded for Max Lens Mod 1.0, so every distance comes out about 0.82 of the real value: finger tags are measured at 5.6 cm instead of about 7 cm, and step 06 only accepts 6.4 to 8.0 cm. Evidence and measurements: [umi/06-lens-mismatch.md](umi/06-lens-mismatch.md).

No Max Lens Mod 1.0 lenses will be bought, so the agreed fix (with Floris, 9 Dec) is to **recalibrate**:
- Camera: keep the GoPro HERO9 body. Its IMU and firmware match UMI, so only the lens needs new parameters.
- Lens: **Max Lens Mod 2.0** on both HERO9s (handheld gripper and Franka camera). The lab has two, it is closest to UMI's lens, and it can be bought again.

## Next steps, in order

1. **Calibrate the lens** following [umi/07-lens-recalibration.md](umi/07-lens-recalibration.md):
   - print `assets/checkerboard_A4_10x7_25mm.pdf` and record about 1 minute of the board with the HERO9 + Mod 2.0;
   - run `scripts/lens_calibration/calibrate_fisheye.py` to produce a new intrinsics JSON;
   - make a copy of the ORB-SLAM3 settings file with the new values and point the pipeline at both.
2. **Validate:** rerun the finger-tag depth check (`scripts/pipeline_checks/finger_tag_depth.py`) on a pilot video. Tags must come out at about 0.07 m. If they do not, do not record demos yet.
3. **Check the SLAM mask** on a frame of the new lens (`scripts/pipeline_checks/mask_marker_check.py`). The lens is wider than UMI's, so the gripper and mirrors sit in slightly different places in the image.
4. **Pilot again:** mapping (gripper held high, marker small and centred), gripper calibration (marker in view), 5 demos without the marker. The pipeline must reach `dataset.zarr.zip` (step 07).
5. **Collect** demos for the baseline pair (orange TPU) and run one short training to prove the setup end to end. Then the other three pairs, using the protocol in [fingers/01-study-design.md](fingers/01-study-design.md).

## Things that cost a lot of time (read these before you start)

- After every NUC reboot the robot network must be brought up by hand (`scripts/nuc/network_setup.sh`).
- **Do not run `apt upgrade` on the NUC.** It once replaced `robotpkg-pinocchio` 3.9.0 with 4.1.0 and broke `franka_panda_client`. Four packages are on hold now.
- ORB-SLAM3 mapping (step 02) can crash on one run and succeed on the next with the same video. Rerun it by hand until a multi-MB `map_atlas.osa` is written, back it up, then rerun the pipeline. The pipeline skips step 02 when the map exists.
- The table marker (ID 13, 160 mm) must be fully visible **and outside the gripper mask** at the very start of the mapping video, or ORB-SLAM3 initializes without it and crashes.
- In `eval_real.py`, only press `C`, `S` or `Q` in the camera window. Do not use Ctrl-C (the arm goes limp).

## Open questions

- Success criterion and number of evaluation trials per finger pair (not decided; 20 trials gives roughly +/-20 points of uncertainty, 30 or more is better).
- Whether the camera-to-finger geometry of the Franka-side gripper matches the handheld gripper (it should, check it).
- Random NUC-to-Franka communication drops (about one every 1 to 2 hours). Cause never found. Retry the run when it happens.

## Where things are on the lab machines

| What | Where |
|---|---|
| UMI repo (workstation) | `~/universal_manipulation_interface`, conda env `umi` |
| UMI repo (NUC) | `~/umi_franka_project/universal_manipulation_interface`, conda env `polymetis-local` |
| Recorded sessions | `~/umi_data/straw_tpu_opaque_s1` to `s4` (workstation). **All recorded with the wrong lens model; do not use them for the study.** |
| UMI example session | `~/umi_ref/example_demo_session` (workstation) |
| Start pose script | `~/hold.py` (NUC); copy in `scripts/nuc/hold.py` |
| Deployment config | `example/eval_robots_config_franka.yaml` (workstation), backup `.bak` with the original values. Reconstructed copy and the `eval_real.py` patch in [`config/`](../config/README.md) |
| Finger models and photos | [`cad/`](../cad/README.md) (STL) and [fingers/05-photos.md](fingers/05-photos.md) |
