# WSG-50, UMI grippers and cameras

## WSG-50 (robot gripper)

<img src="../images/setup/wsg50_mirrors_tpu_fingers.jpg" width="420" alt="WSG-50 with the printed side mirrors and orange TPU 95A fingers">

The WSG-50 on the Franka with the printed UMI side mirrors and the baseline orange TPU 95A fingers.

- Web UI settings, Command Interface:
  - TCP/IP, text mode off (binary), port 1000, CRC on;
  - "error state on TCP disconnect" on. If it errors, press ACK in the panel.
- `cmd_measure.lua` uploaded and enabled as the startup script (`/user/cmd_measure.lua`). The UI should show `Script is running` and `Referenced`.
- Power: Mean Well RS-100-24 (24 V, 4.5 A). Brown to +V, blue to -V.
- Network: see [01-system-overview.md](01-system-overview.md). It must be on the USB-Ethernet adapter of the workstation.
- Driver test (read only):
  ```python
  from umi.real_world.wsg_binary_driver import WSGBinaryDriver
  WSGBinaryDriver('192.168.1.20', 1000).script_query()
  ```
- The measured width follows the commanded width, so a close to about 0.065 does **not** prove the gripper is holding something.

## UMI handheld gripper

- Two handheld grippers were built from the original UMI files. The study uses the **right gripper, labelled R70**:
  - finger tags 0 and 1, gripper id 0;
  - camera and robot index 0 in step 06.
- Geometry checked against the Onshape UMI_gripper CAD on 3 Dec: matches within about 1 mm. Measurements, CAD vs printed:

  | Distance | CAD | Printed |
  |---|---|---|
  | top_cover, edge to edge | 77.34 mm | 76.96 mm |
  | top_cover edge to finger_holder_left edge | 88.0 mm | 87.82 mm |
  | camera block face to finger_holder_left edge (with the HERO9 mounted) | 69.7 mm | 70.70 mm |
- Finger tags: ArUco DICT_4X4_50, **16 mm black square** (caliper: 16.05 mm). ArUco size is the black square only, without the white border. With the border it measures 20 mm, which caused one wrong fix.
- Distance from the front of the lens to the centre of a finger tag: 67 to 68 mm (the optical centre is a few mm behind the glass, so about UMI's nominal 0.072 m).

## Table marker

- ArUco **DICT_4X4_50, ID 13, 160 mm** black square. Defined in `gopro_slam.cc` lines 136 to 144 inside the ORB-SLAM3 docker. The UMI guide's "16mm" means 16 cm.
- Print `umi-gripper.github.io/share/table_marker.pdf`.
  - The PDF is US Letter; printing it on A4 at 100% gave 145 to 147 mm.
  - The scale had to be adjusted until the black square measured exactly 160 mm.
  - Measure it with a ruler.
- Orientation: as in the UMI tutorial videos (the first print was used upside down).
- Keep it flat and matte. A creased, glossy print was detected only intermittently.

## Cameras

### Which camera

UMI's calibration files are made for a **GoPro HERO9 Black + Max Lens Mod 1.0** (both in the UMI hardware BOM). The lab has:

| Camera | Lens | Notes |
|---|---|---|
| GoPro HERO12 Black (e.g. "L53") | Max Lens Mod 2.0 (official pairing) | Used for pilots s1 and s2. Not UMI's camera. |
| GoPro HERO9 Black (x2) | Unlabeled square fisheye lens | Used for s3 and s4. Image 22% larger than UMI's. |
| | **Max Lens Mod 2.0** (x2) | Fits the HERO9. Image 13% larger than UMI's. **Chosen for the recalibration.** |

See [06-lens-mismatch.md](06-lens-mismatch.md) for the measurements.

### HERO9 setup (GoPro Labs + UMI settings)

1. Download the GoPro Labs firmware for HERO9 Black (v1.72.70) from https://gopro.github.io/labs.
2. Copy the `UPDATE` folder to the root of the SD card and insert it in the camera; it updates on boot.
3. Scan the **UMI settings QR code** from the UMI data collection guide (its text starts with `!MHDMI=1mV0r27Tp60fWe0hS0sLcFg...`).
4. Scan the **timecode QR** at umi-gripper.github.io/qrlocal (refreshing QR; required for bimanual, part of the procedure anyway).
5. Leave the camera's **Max Lens Mod setting OFF.**
   - UMI wants the raw round fisheye image.
   - With the setting on, the camera dewarps the image into a rectangle and records GH (H.264) files instead of GX (HEVC).
6. Check a test clip with `ffprobe`. Expected values:
   - HEVC, 2704x2028, 60000/1001 fps;
   - firmware tag `HD9.01.01.72.70`.

   UMI's own example videos have exactly the same values.

If Linux mounts the SD card read-only or will not format it, format it in the camera.

### Deployment camera

The GoPro on the WSG-50 sends HDMI to an Elgato 4K S capture card on the workstation (the UMI guide lists an Elgato HD60 X). The deployment camera must use the **same camera model and lens** as the handheld gripper, for all four finger pairs.

## Deviations from the UMI hardware guide (to report)

- PETG-CF used for the WSG mount; holder colours differ.
- Elgato 4K S instead of HD60 X.
- GoPro run without a battery on the robot.
- `eval_real.py` line 275 patch; `height_threshold` changed (see the deployment doc); hold-based start pose.
- Dell USB-C Ethernet adapter on the NUC; USB IRQ thread priority.
- Table at base height; blue mug and flat plate instead of an espresso cup and saucer for the baseline.
- Lens: not Max Lens Mod 1.0 (see [06-lens-mismatch.md](06-lens-mismatch.md)).
- TPU fingers printed with Overture High Speed TPU 95A at 0.4 mm / 0.16 mm instead of Polymaker TPU 95A at 0.6 mm / 0.3 mm (see [../fingers/02-fdm-prints.md](../fingers/02-fdm-prints.md)).
