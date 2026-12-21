# Troubleshooting: errors seen and fixes

## Robot side

| Symptom | Cause | Fix |
|---|---|---|
| Desk page does not load from the NUC | Robot network not up after a reboot | `scripts/nuc/network_setup.sh` |
| Desk shows "One or multiple joint errors were recognized" (`Generic joint error`), robot drawn red, System `Recovery` | Joint error (e.g. after a reflex or collision) | Empty the gripper, stand clear, **ACKNOWLEDGE & EXECUTE** (runs the self-test), then unlock joints and Activate FCI. Screenshots in [01-system-overview.md](01-system-overview.md#franka-desk-what-each-state-looks-like) |
| `franka_panda_client: error while loading shared libraries: libpinocchio_parsers.so.3.9.0` | `apt upgrade` installed pinocchio 4.1.0 | Pin 3.9.0 and friends, `ldconfig` (see [01-system-overview.md](01-system-overview.md)). Never `apt upgrade` the NUC. |
| `communication_constraints_violation`, sometimes every ~14 s | Latency spikes on the NUC-Franka link (cause unknown) | Wait > 1 min without violations, or Ctrl-C Polymetis, Deactivate/Activate FCI, restart. Retry the episode. |
| Arm goes limp, client shows `no controller running`, `queue.Full` | Any limit, reflex or communication drop ends the controller; or Ctrl-C in `eval_real.py` | Restart Polymetis and the interface server, run `hold.py` again |
| Cut by "EE position" x = 0.1 or z = -0.15 | Polymetis Cartesian limits on its internal EE point | Keep TCP x >= 0.50, z >= -0.12; use a table level with the base |
| `joint_velocity_violation` | Fast SpaceMouse rotation with the long tool | Rotate slowly |
| Arm sags when `eval_real` starts | `move_to_joint_positions` leaves a gap | Use `hold.py` (impedance ramp that keeps holding) |
| `Key 'limits' is not in struct` (Hydra) | Wrong override path for Polymetis limits | Limits are probably under `robot_client.executable_cfg` (not verified) |
| Joint 4 limit | Polymetis lower limit -2.97 rad on joint 4 | Choose start poses away from it |
| Elgato black window or permission error | USB device number changes after each USB reset; no HDMI signal | `lsusb \| grep -i elgato`, `sudo chmod 777 /dev/bus/usb/<Bus>/<Device>`; power-cycle the GoPro |
| `assert self.is_ready` | Leftover `eval_real` processes | `pkill -f eval_real.py; sleep 2; pkill -9 -f eval_real.py; pkill -f resource_tracker` |
| `AttributeError` in `match_replay_buffer` | A key other than C/S/Q pressed in the camera window | Only press C, S, Q |
| Gripper closes to about 0.065 but nothing is held | Measured width just follows the command | Look at the video, not the width |
| WSG-50 does not link on the workstation's 10 GbE port | i40e port only does 1000BASE-T | Use the USB-Ethernet adapter |

## Pipeline side

| Symptom | Cause | Fix |
|---|---|---|
| Step 02 `returncode 139`, no map, or a 360-byte `map_atlas.osa` | ORB-SLAM3 segfault; map initialized without the marker; wrong lens model | Marker clear of the mask at the start; rerun step 02 by hand until a multi-MB map; fix the lens calibration |
| `tag_init_success=0` on every frame | Marker not visible to SLAM (crumpled, glossy, upside down, too low in the image, inside the mask) | Flat matte print at 160 mm; gripper held high at the start; check with `marker_per_second.py --mask` |
| Step 03 demo `Relocalization() failed` / `Lost tracking` | Demo could not be placed in the map | Better scene texture, correct lens model; count yield per session |
| Step 04 stuck at 0/N | Seen after step 03 failed everywhere | Fix SLAM first |
| Step 05 tag std of tens of cm | Inconsistent map scale or tag poses | Lens calibration |
| Step 06 `IndexError` in `get_interp1d(gripper_timestamps, gripper_widths)` | All finger tags rejected by the 0.064-0.080 m depth filter | Correct intrinsics ([07-lens-recalibration.md](07-lens-recalibration.md)). Do not change tag size or `nominal_z`. |
| Videos are GH files and the image is rectangular | Camera's Max Lens Mod setting is ON | Turn it OFF |
| SD card read-only / cannot format on Linux | Card state | Format it in the camera |
| Table marker prints at 145-147 mm on A4 | PDF is US Letter, printer rescales | Adjust the scale and measure until the black square is exactly 160 mm (the right percentage depends on the printer) |

## Printing

| Symptom | Cause | Fix |
|---|---|---|
| Office paper printer error 024-959 when printing the marker | Paper size mismatch (PDF in US Letter, tray in A4) | Print on A4 and adjust the scale until the marker measures 160 mm |
| Form 4 error 1.1.6 "Mixer detected debris", part detached | Unexplained (test 6); debris or adhesion suspected | Clean the tank (plastic tools, filter resin, cleaning sheet) |
| Clear V5 parts yellow-green and cloudy | Single bath in old, cloudy IPA suspected; thick sections | Fresh IPA, two baths |
| Flexible 80A part covered in supports | Orientation | 20 degrees, the low-support direction (about 12 mL instead of 61 mL) |
