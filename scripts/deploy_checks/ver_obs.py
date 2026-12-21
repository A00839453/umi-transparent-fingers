#!/usr/bin/env python3
"""Show the exact 224x224 image the UMI policy receives on the robot.

RECONSTRUCTED from the lab notebook (the original ver_obs.py lived in the UMI repo
on the workstation). It copies the 1080p branch of umi/real_world/bimanual_umi_env.py:
centre crop and resize to 224x224, optional mirror swap, then the gripper mask.

Use it to check, after any camera, lens or finger change, that:
  - the gripper mask covers the gripper body and leaves the fingertips visible,
  - with --mirror_swap, only the mirror strips at the sides change,
  - a transparent finger actually shows the contact area at 224x224.

Run from the UMI repo root in the `umi` env (it imports UMI code):
  python /path/to/ver_obs.py --device /dev/video0 --out /tmp/obs
  python /path/to/ver_obs.py --image frame.png --out /tmp/obs     # a saved 1920x1080 frame

The Elgato needs USB permissions first: lsusb | grep -i elgato, then
sudo chmod 777 /dev/bus/usb/<Bus>/<Device>.
"""
import argparse
import os

import cv2
import numpy as np

from diffusion_policy.common.cv2_util import get_image_transform
from umi.common.cv_util import draw_predefined_mask


def grab(device, warmup=10):
    cap = cv2.VideoCapture(device, cv2.CAP_V4L2)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    cap.set(cv2.CAP_PROP_FPS, 60)
    frame = None
    for _ in range(warmup):
        ok, frame = cap.read()
    cap.release()
    if frame is None:
        raise SystemExit(f'No frame from {device}. Black/no signal: re-plug HDMI or power-cycle the GoPro.')
    return frame


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--device', help='v4l device, e.g. /dev/video0')
    src.add_argument('--image', help='a saved BGR frame (1920x1080)')
    ap.add_argument('--out', default='/tmp/obs')
    ap.add_argument('--res', type=int, default=224)
    args = ap.parse_args()

    bgr = grab(args.device) if args.device else cv2.imread(args.image)
    print('input shape:', bgr.shape, '(expected (1080, 1920, 3))')
    h, w = bgr.shape[:2]
    f = get_image_transform(input_res=(w, h), output_res=(args.res, args.res), bgr_to_rgb=True)
    base = np.ascontiguousarray(f(bgr))  # RGB, same as the policy input

    mirror_mask = draw_predefined_mask(np.ones((args.res, args.res, 3), np.uint8),
                                       color=(0, 0, 0), mirror=True, gripper=False, finger=False)
    is_mirror = mirror_mask[..., 0] == 0

    os.makedirs(args.out, exist_ok=True)
    variants = {}
    for swap in (False, True):
        img = base.copy()
        if swap:
            img[is_mirror] = img[:, ::-1, :][is_mirror]
        img = draw_predefined_mask(img, color=(0, 0, 0), mirror=False, gripper=True, finger=False, use_aa=True)
        variants['swap' if swap else 'noswap'] = img

    cv2.imwrite(os.path.join(args.out, 'obs_raw_crop.png'), base[..., ::-1])
    for k, img in variants.items():
        cv2.imwrite(os.path.join(args.out, f'obs_{k}.png'), img[..., ::-1])
    big = np.hstack([cv2.resize(x[..., ::-1], (448, 448), interpolation=cv2.INTER_NEAREST)
                     for x in (base, variants['noswap'], variants['swap'])])
    cv2.imwrite(os.path.join(args.out, 'obs_compare.png'), big)
    print(f'saved to {args.out}: obs_compare.png = raw crop | masked | masked + mirror swap')


if __name__ == '__main__':
    main()
