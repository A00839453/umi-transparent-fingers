# Timeline

All dates 2026, Japan time.

## October: UMI on the Franka
- **6 Oct:** Arrived at AIST Tokyo Waterfront. Assigned the UMI gripper project under Floris Erich. Goal: build a 1:1 replica of the UMI setup with a WSG-50 as the baseline, then compare finger designs.
- **Mid October (up to 19 Oct):** Brought up the UMI deployment stack on the Franka FR3 + WSG-50: Polymetis on the NUC, WSG-50 network and Lua script, Elgato capture, `eval_real.py`. Runs on 16 Oct hit Polymetis Cartesian limits and network drops.
- **20 to 21 Oct:** "Phase B" runs of the public `cup_wild` checkpoint (episodes 0 to 11). The policy reached the cup but stalled at the height limit. Diagnosis: the table was about 15 cm below the robot base, while UMI assumes the table is level with the base.
- **21 Oct:** Moved to an adjustable table at base height. Restored the original 200 Hz controller. Episode 13 approached well but pushed into a loose tablecloth.
- **22 Oct:**
  - Measured the physical TCP floor (z about 0.048) and set `height_threshold` to 0.04.
  - **Episode 15: first full success**, cup placed on the plate.
  - Afternoon: an `apt upgrade` on the NUC broke `franka_panda_client` (pinocchio 4.1.0); fixed by pinning 3.9.0.
  - Episodes 16 and 17: one failed lift, one cup placed on its side.
- **22 Oct onward:** The research plan became the 2x2 finger study (transparent vs opaque, rigid vs flexible).

## Late October to November: fingers
- **29 Oct:** FDM test 1, clear PETG on the Bambu Lab X1E. Came out frosted white, not transparent.
- **2 to 4 Nov:** FDM test 2, PETG with no fan and dried filament. Slightly clearer, still translucent. FDM ruled out for a clear finger.
- **5 Nov:** First SLA prints in Clear V5 on the Formlabs Form 4 (tests 3 to 5). Test 4 (no sanding, IPA only) was the clearest.
- **9 Nov:** Design change requested: a fully solid finger with no fins (fins scatter light). Test 6, the first solid print, detached mid-print.
- **10 to 12 Nov:** Tests 7 to 10. The thin frame (test 7) was too fragile. The solid fingers (tests 8 to 10) were clear enough to read text through 25.8 mm. Found that the face printed against the build plate is clearer than the last-printed face.
- **17 Nov:** Test 11, reinforced frame pair (v4). Confirmed with Formlabs support that Flexible 80A v1.1 can be printed on the Flex build platform.
- **17 to 18 Nov:** Test 12, first Flexible 80A finger. It printed fine but with about 61 mL of supports. A better orientation (20 degrees, about 12 mL of supports) was found.
- **19 Nov:** Orange PLA pair sliced. The 2x2 cells were fixed.
- **24 Nov:** Recorded the actual TPU print settings (Overture High Speed TPU 95A, not the guide's Polymaker).
- **26 Nov:** Decided the clear rigid cell uses the fully solid finger. Study protocol fixed: 200 demos per pair, task "pick the strawberry from the plate".

## Late November to December: data pipeline
- **26 Nov:** Pilot sessions s1 and s2 (HERO12 camera).
  - s1: ORB-SLAM3 crashed; the table marker was never detected.
  - Reprinted the marker at 160 mm and fixed its orientation.
  - s2: mapping crashed in the pipeline but succeeded when run by hand.
- **27 Nov:**
  - s2 localized 3 of 5 demos.
  - Step 06 failed: the finger tags were measured too close to the camera.
  - A wrong "20 mm tag" fix was tried and reverted.
  - Found the camera was a HERO12 Black, not UMI's HERO9, and switched to HERO9 with Labs firmware.
- **30 Nov:** Pilot s3 recorded with the HERO9.
- **2 Dec:**
  - Floris: the scene is too simple for SLAM, add visual features.
  - s3 mapping crashed. Found that the table marker straddled the edge of the gripper mask.
  - Studied UMI's example session and mapping procedure, then re-recorded the mapping and calibration as s4.
- **3 Dec:**
  - s4: mapping succeeded on the second manual run. 3 of 5 demos localized.
  - The tag pose was inconsistent across the map (std 36 to 160 cm). Step 06 failed again.
  - Checked the HERO9 tag depths, then UMI's own example session, then the gripper geometry against the CAD (it matches within 1 mm).
  - Found that our fisheye circle is about 23% larger than UMI's.
- **8 to 9 Dec:**
  - Measured the image circle per lens: UMI 2162 px, our unlabeled lens 2644 px (+22%), our Max Lens Mod 2.0 2438 px (+13%).
  - Confirmed the UMI docker has no ORB-SLAM3 settings for other lenses.
  - Added a brick-pattern poster behind the table; SLAM did not improve.
  - Reported the findings to Floris. No new lenses, so the decision was to recalibrate the HERO9 + Max Lens Mod 2.0.
- **Mid December:** Lens calibration started. This repository written as the handoff.
