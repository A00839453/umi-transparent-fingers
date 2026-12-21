# Scripts

All Python scripts run in the UMI conda env on the workstation (`conda activate umi`) unless noted. They need `opencv-python`, `numpy` and, for GoPro HEVC videos, `av` (PyAV), all already in the `umi` env.

| Script | Run on | What it does |
|---|---|---|
| `nuc/network_setup.sh` | NUC | Brings up the NUC-Franka link after a reboot |
| `nuc/hold.py` | NUC (`polymetis-local`) | Moves the arm to the UMI start pose in 12 s and holds it |
| `pipeline_checks/marker_per_second.py` | Workstation | Seconds in which table marker ID 13 is detected (optionally with the SLAM mask) |
| `pipeline_checks/mask_marker_check.py` | Workstation | Is the marker outside the SLAM mask? Saves an overlay of the mask on a frame |
| `pipeline_checks/finger_tag_depth.py` | Workstation | Finger-tag depth from step 04's `tag_detection.pkl` (should be about 0.07 m) |
| `pipeline_checks/measure_fisheye_circle.py` | Workstation | Width of the fisheye image circle (UMI: 2162 px) |
| `deploy_checks/ver_obs.py` | Workstation (run from the UMI repo root) | Saves the 224x224 policy image: centre crop, mirror swap, gripper mask. Reconstructed from the notebook. |
| `lens_calibration/calibrate_fisheye.py` | Workstation | Fisheye calibration from a checkerboard video; writes a UMI intrinsics JSON and ORB-SLAM3 values |

Testing:
- The pipeline checks and the calibration script were tested on synthetic videos. On a synthetic fisheye with known parameters, the calibration recovered the focal length within 0.1 px and the centre within 0.2 px.
- They have not yet been run on new lab footage.
- `hold.py` is reconstructed from the notebook; the original is `~/hold.py` on the NUC.
