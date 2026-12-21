#!/usr/bin/env python3
"""Check in which seconds of a video the table marker (ID 13) is detected.

Use it on a new mapping video BEFORE running SLAM. ORB-SLAM3 needs the marker
clearly detected at the very start of the mapping video (seconds 0 to 5).
With --mask, the SLAM mask is blanked first, which is what ORB-SLAM3 sees.

Example:
  python marker_per_second.py ~/umi_data/s5/raw_videos/mapping.mp4 \
      --mask ~/umi_data/s5/demos/mapping/slam_mask.png
"""
import argparse

from _video import apply_mask, detect_aruco, iter_frames, load_mask, video_info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video')
    ap.add_argument('--id', type=int, default=13)
    ap.add_argument('--mask', default=None, help='slam_mask.png to blank before detecting')
    ap.add_argument('--scale', type=float, default=1.0,
                    help='downscale factor before detection (0.355 = the 960x720 image SLAM uses)')
    args = ap.parse_args()

    import cv2
    fps, n = video_info(args.video)
    step = max(int(round(fps)), 1)
    hits, total, masked = [], 0, None
    for i, img in iter_frames(args.video, step=step):
        if args.mask:
            if masked is None:
                masked = load_mask(args.mask, img.shape)
            img = apply_mask(img, masked)
        if args.scale != 1.0:
            img = cv2.resize(img, None, fx=args.scale, fy=args.scale, interpolation=cv2.INTER_AREA)
        sec = int(round(i / fps))
        found = detect_aruco(img)
        total += 1
        if args.id in found:
            hits.append(sec)
        print(f'{sec:4d} s  ids {sorted(found)}')
    print(f'\nID {args.id} detected in {len(hits)} of {total} sampled seconds: {hits}')
    first = [s for s in hits if s <= 5]
    print('OK: marker visible in the first 5 s' if first else
          'WARNING: marker NOT detected in the first 5 s. ORB-SLAM3 will likely initialize without it and crash.')


if __name__ == '__main__':
    main()
