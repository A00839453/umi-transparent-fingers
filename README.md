# UMI Transparent Fingers: Franka FR3 + WSG-50

Work log and handoff documentation from Jose (Jesús) Durón's technical training at AIST Tokyo Waterfront (October to December 2026), supervised by Floris Erich.

The project is a study of whether **transparent or translucent gripper fingers give a visuomotor policy more information about contact**, using the [Universal Manipulation Interface (UMI)](https://umi-gripper.github.io/) handheld gripper for data collection and a **Franka FR3 + Weiss WSG-50** for deployment.

## Status at handoff (December 2026)

| Area | Status |
|---|---|
| UMI baseline on Franka FR3 + WSG-50 | **Working.** The public `cup_wild_vit_l_1img.ckpt` checkpoint placed the cup on the plate on 22 Oct 2026. Recipe in [docs/umi/02-franka-deployment.md](docs/umi/02-franka-deployment.md). |
| Finger fabrication (2x2 study) | **All four cells designed and printed at least once**: TPU 95A, Flexible 80A, PLA, Clear V5. Some final pairs are not confirmed in the records (see the "Not recorded" lists in [docs/fingers/](docs/fingers/)). |
| UMI data pipeline (SLAM, dataset) | **Blocked by a lens mismatch, fix in progress.** The lab's GoPro lenses are not the Max Lens Mod 1.0 that UMI's calibration assumes. Next step: calibrate the lab lens (HERO9 + Max Lens Mod 2.0). See [docs/umi/06-lens-mismatch.md](docs/umi/06-lens-mismatch.md) and [docs/umi/07-lens-recalibration.md](docs/umi/07-lens-recalibration.md). |
| Demonstrations and training | Not started at scale (pilot sessions only). 200 demos per finger pair were planned. |

**If you are picking this up, start with [docs/HANDOFF.md](docs/HANDOFF.md).**

## Repository layout

```
docs/
  HANDOFF.md                     Where things stand and what to do next
  timeline.md                    What happened, week by week
  umi/
    01-system-overview.md        Hardware, computers, network, architecture
    02-franka-deployment.md      Running UMI policies on the Franka FR3 + WSG-50
    03-wsg50-and-gripper.md      WSG-50 setup, gripper build, cameras
    04-data-collection.md        Recording mapping, calibration and demo videos
    05-slam-pipeline.md          Running the UMI SLAM pipeline and its pitfalls
    06-lens-mismatch.md          Why the pipeline failed with the lab's lenses
    07-lens-recalibration.md     How to calibrate a different lens for UMI
    08-training.md               Training configuration and plan
    09-troubleshooting.md        Errors seen and how they were fixed
  images/                        Desk screenshots, finger photos, model previews
  fingers/
    01-study-design.md           The 2x2 transparent finger study
    02-fdm-prints.md             TPU, PLA and PETG prints (Bambu Lab X1E)
    03-sla-prints.md             Clear V5 and Flexible 80A prints (Formlabs Form 4)
    04-confounders.md            Differences between cells to report
    05-photos.md                 Photos of every print test
presentations/                   Progress slides shown to Floris (pptx + pdf)
cad/                             Finger STL models (finned, fully solid, frames)
config/                          Franka eval config and eval_real.py patch (reconstructed)
scripts/
  nuc/                           Run on the NUC (Polymetis side)
  pipeline_checks/               Diagnostics for UMI videos and pipeline output
  lens_calibration/              Fisheye calibration for a non-standard lens
  deploy_checks/                 ver_obs.py: the 224x224 image the policy sees
assets/
  checkerboard_A4_10x7_25mm.pdf  Printable board for the lens calibration
```

## Machines

| Machine | Hostname | Role |
|---|---|---|
| Workstation | `robot-X11DAi-N` (user `pbd`) | UMI repo, SLAM pipeline, training (1x RTX A6000 48 GB), `eval_real.py` |
| NUC | `pc116102` (user `robot`) | Real-time kernel, Polymetis, Franka interface server |
| Franka FR3 controller | `192.168.1.100` | Desk web UI at `https://192.168.1.100/desk` |
| WSG-50 | `192.168.1.20` | Gripper, binary TCP protocol on port 1000 |

## Upstream projects

- UMI: Chi et al., *Universal Manipulation Interface*, RSS 2024. Code: https://github.com/real-stanford/universal_manipulation_interface

## Notes on sources

Everything here was written from the lab notebook kept during the internship. Values marked "measured" were measured on the real hardware; values marked "not verified" are recommendations that were never tested. Dates are 2026, Japan time.
