# Robot config (reconstructed)

The originals stayed on the lab workstation. These were rebuilt from the lab notebook and checked against the upstream UMI repo (the config parses, the patch applies to upstream `eval_real.py`).

| File | Goes to | What |
|---|---|---|
| `eval_robots_config_franka.yaml` | `example/eval_robots_config_franka.yaml` in the UMI repo | Franka FR3 + WSG-50 config: `robot_type franka`, NUC at `150.18.115.246`, WSG-50 at `192.168.1.20:1000`, `tcp_offset 0.235`, `height_threshold 0.04` |
| `eval_real_line275.patch` | UMI repo root: `git apply eval_real_line275.patch` | `TargetTCPPose` to `ActualTCPPose` in the human-control loop (the Franka controller only reports `ActualTCPPose`) |

Other changes on the lab machines (not files here):
- `umi/real_world/bimanual_umi_env.py` back at the original 200 Hz (no change).
- NUC: 4 `robotpkg` packages pinned (see `docs/umi/01-system-overview.md`).
- WSG-50: `cmd_measure.lua` is the one shipped in the UMI repo (`umi/real_world/cmd_measure.lua`), uploaded as the startup script.
