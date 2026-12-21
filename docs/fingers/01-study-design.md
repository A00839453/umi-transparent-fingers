# The 2x2 transparent finger study

## Question

**Do transparent or translucent fingers give a visuomotor policy more information, and so a better policy?** A transparent finger lets the wrist camera see the contact area between finger and object, the way UMI's side mirrors add views.

## Design

Four finger pairs. A policy is trained per pair on the same number of demos and evaluated the same way.

|  | Opaque | Transparent / translucent |
|---|---|---|
| **Flexible** | Orange Overture TPU 95A, finned (FDM). **Baseline** (UMI's finger) | Formlabs Flexible 80A v1.1, finned (SLA), translucent |
| **Rigid** | Orange PLA Basic, finned (FDM) | Formlabs Clear V5, **fully solid** (SLA), clear |

- Three cells use the same finned (fin-ray) geometry, the UMI finger.
- The clear rigid cell uses a fully solid block with the same outer shape and mounting. Fins scatter light and make the finger look much less transparent. Decided on 26 Nov.
- Material note: FDM cannot print glass-clear parts, only translucent ones (see the PETG tests in [02-fdm-prints.md](02-fdm-prints.md)). SLA can. So the flexible transparent finger is translucent and the rigid one is clear.

Models: [`cad/finger_finned_original.stl`](../../cad/finger_finned_original.stl) for the three finned cells and [`cad/finger_fully_solid.stl`](../../cad/finger_fully_solid.stl) for the clear rigid cell.

![Finger models](../images/finger_models.png)

## Protocol (decided 26 Nov)

- **Task:** pick the strawberry from a plate with four fake fruits (strawberry, lime, peach, probably a pomegranate). Always the strawberry.
- **Demos:** 200 usable demos per pair (800 total), same number for every pair. A 5-demo pilot first.
- **Gripper:** right handheld gripper R70 (finger tags 0/1, gripper id 0) for all pairs.
- **Robot:** Franka FR3 + WSG-50, with the same finger pair mounted as in the demos.
- **Training:** standard UMI config, unchanged ([../umi/08-training.md](../umi/08-training.md)).
- **Order:** start with the orange TPU baseline.
- **Not decided:** success criterion and number of evaluation trials per policy.

## Fairness checklist (recommendations, not yet adopted)

- Same operator, table, plate, fruit set, lighting and GoPro settings for all demos.
- Vary the strawberry position within a fixed region, using the **same list of positions** for every pair.
- **Interleave pairs across sessions** instead of recording all demos of one pair and then the next, so drift (lighting, battery, operator skill) is spread evenly.
- One rule for discarding a failed demo, applied to all pairs.
- Identical training recipe, hyperparameters and seed.
- Evaluate every policy on the same list of strawberry positions.
- Statistics: with 20 trials per policy, a success rate has a 95% interval of roughly +/- 20 percentage points. Differences smaller than that will not be conclusive; 30 or more trials helps.
- Fingers for the handheld gripper and for the WSG-50 in each cell: 4 fingers per cell, all from one print setting and cure version.
- Grip tape: the baseline fingers have black grip tape on the contact face, which blocks the view of the contact. All cells need the same grip solution that does not cover the camera's view (or the tape only on faces the camera does not look through).

## Two questions not to mix

1. **Robustness of the fixed public checkpoint to a finger change** (deployment only, no training). The checkpoint was trained with orange opaque fingers, so any other finger changes both appearance and stiffness.
2. **Whether a finger improves a learned policy** (needs demos and training per cell). This is the study.
