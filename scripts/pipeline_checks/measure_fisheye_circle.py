#!/usr/bin/env python3
"""Measure the width of the round fisheye image in a raw GoPro video.

This is how the lens mismatch was found: with the same 2704x2028 video mode,
UMI's example mapping video (Max Lens Mod 1.0) gives 2162 px, our unlabeled
lens 2644 px (+22%) and our Max Lens Mod 2.0 2438 px (+13%).

It takes one frame, averages a few rows through the image centre and finds the
first and last column brighter than --threshold. Use a frame of a normally lit
scene. A very low threshold picks up noise in the black border (a threshold of 12
saturated at 2704 px for every video), so keep the default 40.

Example:
  python measure_fisheye_circle.py GX010016.MP4
"""
import argparse

import numpy as np

from _video import read_frame


def span(profile, thr):
    idx = np.where(profile > thr)[0]
    return (int(idx[0]), int(idx[-1]), int(idx[-1] - idx[0] + 1)) if len(idx) else (None, None, 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video')
    ap.add_argument('--frame', type=int, default=60)
    ap.add_argument('--threshold', type=float, default=40)
    ap.add_argument('--band', type=int, default=5, help='rows/cols averaged around the centre line')
    args = ap.parse_args()

    img = read_frame(args.video, args.frame)
    gray = img.mean(axis=2)
    h, w = gray.shape
    row = gray[h // 2 - args.band:h // 2 + args.band + 1].mean(axis=0)
    col = gray[:, w // 2 - args.band:w // 2 + args.band + 1].mean(axis=1)
    l, r, cw = span(row, args.threshold)
    t, b, ch = span(col, args.threshold)
    print(f'frame {args.frame}, image {w}x{h}, threshold {args.threshold}')
    print(f'horizontal: columns {l} to {r} -> circle width {cw} px')
    print(f'vertical  : rows {t} to {b} -> {ch} px' + ('  (cut off by the frame)' if ch >= h - 2 else ''))
    if w == 2704:
        print(f'vs UMI Max Lens Mod 1.0 (2162 px): {cw / 2162:.3f}x')
    if cw >= w - 2:
        print('WARNING: spans the whole width. Threshold too low or the image is not a raw fisheye.')


if __name__ == '__main__':
    main()
