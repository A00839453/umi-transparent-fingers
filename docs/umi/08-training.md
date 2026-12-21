# Training plan

Status: **not started** (no usable dataset yet; see [06-lens-mismatch.md](06-lens-mismatch.md)).

## Configuration (decided 26 Nov)

Use the **standard UMI training configuration, unchanged, for all four finger pairs**. Only the dataset path changes between runs.

```bash
conda activate umi
cd ~/universal_manipulation_interface
python train.py --config-name=train_diffusion_unet_timm_umi_workspace \
  task.dataset_path=~/umi_data/<pair>/dataset.zarr.zip
# multi-GPU (README): accelerate launch --num_processes <ngpus> train.py ...
```

Checked on the workstation (26 Nov), file `diffusion_policy/config/train_diffusion_unet_timm_umi_workspace.yaml`:

| Setting | Value |
|---|---|
| `batch_size` | 64 (lines 118 and 125, train and validation dataloaders) |
| `seed` | 42 (line 154) |
| `num_epochs` | 120 (line 160) |

- Other configs in the folder:
  - `train_diffusion_transformer_umi_workspace`;
  - the bimanual variants;
  - `train_diffusion_unet_image_workspace`;
  - `train_diffusion_unet_timm_robomimic_workspace`.
- Hydra saves the full resolved config in each run folder (`.hydra/config.yaml`). Keep it as the record of the recipe.
- Use the same GPU count, seed and settings for all four runs.

## Hardware

- Workstation: 1x RTX A6000 (48 GB).
- The paper trained the lab cup task on 4x A10G (24 GB each, batch 512), so expect much longer runs here. Do a short smoke test first to measure time per epoch.
- Packages pinned to make training start (from an earlier smoke test): `protobuf 4.25.8`, `huggingface_hub 0.25.2`, `tensorboard 2.14.1`. Save a `pip freeze`.

## Data amount

- Planned: **200 usable demos per finger pair** (UMI guide: 200 for one task in a fixed environment), 800 in total.
- Pilot yield was 3 of 5, so plan for more recordings than demos.
- For reference, the paper's lab cup task used 305 demos and the in-the-wild checkpoint 1400. The paper reports about 111 demos per hour with the handheld gripper.
- A first end-to-end proof is more valuable than a full dataset: one pair, a few dozen demos, a short training run, a test on the Franka.

## Image settings to keep consistent

- `07_generate_replay_buffer.py` default output is 224x224, with mirrors kept.
- Deployment uses `--mirror_swap`. Generate the dataset with the same mirror setting (`-ms`).
