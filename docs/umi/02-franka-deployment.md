# Running UMI policies on the Franka FR3 + WSG-50

Verified on 22 Oct 2026: the public checkpoint `cup_wild_vit_l_1img.ckpt` placed the cup on the plate on the first try (episode 15) with the recipe below.

| Franka FR3 at the start pose (table level with the base) | WSG-50 with side mirrors and orange TPU 95A fingers |
|---|---|
| <img src="../images/setup/franka_fr3_start_pose.jpg" width="400" alt="Franka FR3 at the start pose"> | <img src="../images/setup/wsg50_mirrors_tpu_fingers.jpg" width="400" alt="WSG-50 with side mirrors and TPU fingers"> |

## Recipe that works

| Item | Setting |
|---|---|
| Table | Adjustable table at the height of the Franka base plane, flat and fixed. **No loose tablecloth** (episode 13 bunched it up and stalled) and no boxes. |
| Start pose | `scripts/nuc/hold.py`, joints `[-0.033, -0.102, -0.035, -2.265, -0.037, 1.64, 0.731]`. TCP at about (0.62 to 0.65, 0.00, 0.175 to 0.22). **Never start with the fingers resting on the table** (episode 14 did and dragged along the table). |
| Scene | Cup at about x 0.72, y -0.10 (TCP position at the grasp), plate to its left. Keep the plate in the camera view. |
| `height_threshold` | **0.04** (physical TCP floor measured at about 0.048 with the fingers on the table) |
| Flags | `--mirror_swap`; Franka controller at 200 Hz (repo default); latencies from the repo example (not measured on this setup) |
| Camera | GoPro on the WSG-50, HDMI to an Elgato 4K S (goes through the 1080p60 code branch, which applies the mirror swap and the gripper mask) |

## Running `eval_real.py`

```bash
conda activate umi
cd ~/universal_manipulation_interface
python eval_real.py --robot_config=example/eval_robots_config_franka.yaml \
  -i cup_wild_vit_l_1img.ckpt -o data/eval_cup_wild_example --mirror_swap
```

- Wait for `Ready!`. With the camera window focused: **`C` starts the policy, `S` stops it, `Q` quits.**
- **Any other key in that window can crash the program** (`AttributeError` in `match_replay_buffer`).
- **Never use Ctrl-C**: it kills the Franka controller and the arm goes limp. The `IndexError` and `queue.Full` messages on exit are harmless.
- `assert self.is_ready` on start usually means old processes are still alive:
  `pkill -f eval_real.py; sleep 2; pkill -9 -f eval_real.py; pkill -f resource_tracker`
- **Elgato permissions** (the USB bus/device number changes after every USB reset):
  ```bash
  lsusb | grep -i elgato
  sudo chmod 777 /dev/bus/usb/<Bus>/<Device>
  ```
  If the window is black, there is no HDMI signal: power-cycle the GoPro or re-plug the HDMI.
- Each episode is saved in `data/<out>/replay_buffer.zarr` (keys `action`, `robot0_eef_pos`, `robot0_gripper_width`, ...) and `videos/<ep>/0.mp4`.
  - The saved video is the **raw** camera, not the image the policy receives.
  - Zarr axes: x forward from the base, y to the left, z up.

## Config (`example/eval_robots_config_franka.yaml`)

A reconstructed copy is in [`config/eval_robots_config_franka.yaml`](../../config/eval_robots_config_franka.yaml), and the `eval_real.py` change in [`config/eval_real_line275.patch`](../../config/eval_real_line275.patch). Both were rebuilt from the notebook; prefer the originals on the workstation if they still exist.


The file is JSON-style (quoted keys).

| Key | Value |
|---|---|
| `robot_ip` | `150.18.115.246` |
| `gripper_ip` / port | `192.168.1.20` / `1000` |
| `tcp_offset` | `0.235` |
| `height_threshold` | `0.04` (repo original -0.135; backup in `.bak`) |
| latencies | `robot_obs_latency 0.0001`, `robot_action_latency 0.1`, `gripper_obs_latency 0.01`, `gripper_action_latency 0.1` (repo example values, not measured) |

- Quick edit:
  `sed -i 's/"height_threshold": [^,]*,/"height_threshold": X,/' example/eval_robots_config_franka.yaml`
- Code changes from upstream:
  - `eval_real.py` line 275 patched: the human-control loop reads `ActualTCPPose` instead of `TargetTCPPose`, which the Franka controller does not report;
  - `umi/real_world/bimanual_umi_env.py` restored to the original 200 Hz (100 Hz was tried and did not fix the drops).

## How the table limit works

- `solve_table_collision` is applied to every policy action. It takes 4 points in the TCP plane (x = +/- width/2, y = +/- 12.75 mm), rotates them with the TCP orientation, and raises the commanded z if the lowest one is below `height_threshold`.
- With the current gripper tilt, the lowest point is about 9.5 mm below the TCP, so the clamp floor is `height_threshold + 0.0095`.
- UMI assumes **the table is level with the robot base** (UR5e example: `height_threshold = -0.024`). Our first table was about 15 cm lower, which put the policy right at the Polymetis limits. Raising the table fixed it.

## Kinematics

- TCP = flange x `tx_flange_tip`, with `tx_flange_tip` = Rz(45) Rx(90) T[-0.0336, 0, 0.247]. This is the repo's value and matches the printed WSG adapter from the paper (rotates the WSG 90 degrees).
- Measured with the fingers resting on the bare table: TCP = (0.533, 0.007, 0.048). The TCP z axis points about 52 degrees below horizontal in the start pose.
- With the arm in the start pose, the pad centres were 17 to 18.5 cm above the table (17.6 expected if the table is level with the base).
- Not done: a TCP pivot test (rotate about the TCP and check the pads stay still).

## Polymetis limits (`franka_hardware`)

- `cartesian_pos_lower [0.1, -0.8, -0.15]`, `upper [1.0, 0.8, 1.5]`, margin 0.05 m, `collision_behavior` 40.
- These limits apply to Polymetis' internal "EE position" point, which is **neither the flange nor the TCP** (exact definition unknown). Observed:
  - the z = -0.15 limit tripped with the TCP at about z -0.13;
  - the x = 0.1 limit tripped with the TCP at about x 0.44.
- Practical rule: keep the TCP at x >= 0.50 and z >= -0.12.
- Any limit or reflex ends the custom controller: the client sees "no controller running", then `queue.Full`, and the arm goes limp.
- A Hydra override of `robot_client.limits.joint_pos_lower` failed with "Key 'limits' is not in struct". The limits are probably under `robot_client.executable_cfg` (not verified).

## SpaceMouse

Velocity control: deflection = velocity, release = stop (`eval_real.py` lines 388 to 389: `dpos = sm_state[:3] * (0.5/frequency)`, `drot_xyz = sm_state[3:] * (1.5/frequency)`). A fast rotation with the tool 25 cm from the flange can trigger `joint_velocity_violation`.

## Episode log

| Ep | Date | Setup | Result |
|---|---|---|---|
| 0 to 3 | 20 Oct | low table, `height_threshold` -0.135 | Reaches the cup, gripper cycles at the cup width, TCP stuck at z -0.14 |
| 4 to 7, 10, 11 | 20 to 21 Oct | 20 cm box as a table | Fingers rub or push the box; ep 11 backed off and tripped the Polymetis x limit |
| 8, 9 | 21 Oct | table, -0.12 | Stuck at the z limit with the gripper cycling; mirror swap on/off made no difference |
| 13 | 21 Oct | table level with base, 0.01, loose tablecloth | Good approach, then pushed forward into a bunched-up cloth for 24 s; target at x 0.94, near the reach limit |
| 14 | 22 Oct | 0.04, no cloth | Started with the fingers on the table (hold not run); lifted the cup, dropped it away from the plate |
| **15** | **22 Oct** | **recipe above** | **Success: cup placed on the plate** (controller dropped after the task was done) |
| 16 | 22 Oct | same | Grasped but did not lift; dragged the cup along the table for 660 steps |
| 17 | 22 Oct | same | Reached the plate but released 1 cm higher and faster than ep 15; cup landed on its side |

Takeaways:
- Arm and policy track each other within about 1 cm, so mechanics, network and latency are not the problem.
- Same start pose and grasp width in 15 and 16, so the difference is policy variability or the cup position.
- Baseline success rate was never measured (planned 5 to 10 runs moving the cup +/- 5 cm).

## What the UMI paper and repo say (useful context)

- `cup_wild` was trained on 1400 demos in 30 locations; 71.7% success in two new environments. On a Franka FR2 the same checkpoint got 18/20.
- "Generalize" means new environments and objects **for the same task and the same camera setup** (wrist fisheye + side mirrors).
- Mirror swap gives the best result (100% vs 85% with raw mirrors). The training dataset name (`..._ms_wild_...`) suggests the checkpoint was trained with it.
- Quasi-static tasks run at 10 Hz, which executes at 0.5x the demo speed (dataset at ~20 Hz, `obs_down_sample_steps 3`, action horizon 16). `Submitted 11 steps` is normal: actions already past due are dropped.
- Policy observations:
  - `robot0_eef_pos` and `robot0_eef_rot_axis_angle`, relative to the current pose;
  - `robot0_eef_rot_axis_angle_wrt_start`, the rotation since `C` was pressed;
  - gripper width;
  - one 224x224 image.
- Two image branches in `bimanual_umi_env.py`:
  - a capture device whose v4l path contains `Cam_Link_4K` goes through the 4K branch with **no mirror swap and no mask**;
  - anything else goes through the 1080p60 branch, which applies both.
  - Our Elgato 4K S goes through the 1080p60 branch (checked with `ls -l /dev/v4l/by-id/` and `v4l2-ctl`: YUYV 1920x1080 at 60 fps).
- The README warns the policy does poorly in direct sunlight.
- The paper uses TPU 95A soft fingers on both the handheld gripper and the robot.

## Not done

- Latency calibration (the UMI repo's `scripts/calibrate_robot_latency.py` needs a SpaceMouse; a scripted +/- 3 cm motion test was proposed but not run).
- Measuring the cup position with a tape from the base axis (only estimated from the TCP).
