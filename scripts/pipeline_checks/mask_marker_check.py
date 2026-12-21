#!/usr/bin/env python3
"""Check whether the table marker is outside the SLAM mask in one frame, and save an overlay.

In session s3 the marker was detected in the full image but straddled the edge of
the masked gripper area, so ORB-SLAM3 (which ignores masked pixels) never saw it.
Also use the overlay to check that the mask still covers the fingers and mirrors
with a new lens: anything moving that sticks out of the mask confuses SLAM.

Example:
  python mask_marker_check.py mapping.mp4 --mask demos/mapping/slam_mask.png --frame 30 --out overlay.png
"""
import argparse

import cv2
import numpy as np

from _video import apply_mask, detect_aruco, load_mask, read_frame


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video')
    ap.add_argument('--mask', required=True, help='slam_mask.png written by 02_create_map.py')
    ap.add_argument('--frame', type=int, default=0)
    ap.add_argument('--id', type=int, default=13)
    ap.add_argument('--out', default='mask_overlay.png')
    args = ap.parse_args()

    img = read_frame(args.video, args.frame)
    masked = load_mask(args.mask, img.shape)
    print(f'mask covers {masked.mean() * 100:.1f}% of the image (UMI reference about 30%)')

    full = detect_aruco(img)
    blanked = detect_aruco(apply_mask(img, masked))
    small = detect_aruco(cv2.resize(apply_mask(img, masked), (960, 720), interpolation=cv2.INTER_AREA))
    print(f'full image      : ids {sorted(full)}')
    print(f'mask blanked    : ids {sorted(blanked)}   <- what SLAM can use')
    print(f'blanked, 960x720: ids {sorted(small)}')
    if args.id in full and args.id not in blanked:
        print(f'PROBLEM: ID {args.id} touches the masked area. Hold the gripper higher so the marker is '
              f'small and centred, away from the fingers.')
    elif args.id in blanked:
        print(f'OK: ID {args.id} is readable outside the mask.')
    else:
        print(f'ID {args.id} not detected in this frame.')

    over = img.copy()
    over[masked] = (0.5 * over[masked] + 0.5 * np.array([0, 0, 255])).astype(np.uint8)
    for i, c in full.items():
        cv2.polylines(over, [c.astype(np.int32)], True, (0, 255, 0), 4)
        cv2.putText(over, str(i), tuple(c[0].astype(int)), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 4)
    cv2.imwrite(args.out, over)
    print(f'overlay (red = masked) saved to {args.out}')


if __name__ == '__main__':
    main()
