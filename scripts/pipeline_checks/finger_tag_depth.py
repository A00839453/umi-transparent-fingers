#!/usr/bin/env python3
"""Print the measured depth of the finger tags from step 04's tag_detection.pkl files.

Step 06 keeps a finger tag only if its depth z is within nominal_z +/- 0.008 m
(default 0.064 to 0.080 m). UMI's own example session gives 0.068 to 0.071 m.
With a correct camera calibration ours should be about the same (the real lens-to-tag
distance is about 0.07 m). With UMI's Max Lens Mod 1.0 intrinsics on our lenses it
came out at 0.052 to 0.058 m and step 06 rejected everything.

Example:
  python finger_tag_depth.py ~/umi_data/s5/demos           # all videos in a session
  python finger_tag_depth.py path/to/tag_detection.pkl
"""
import argparse
import glob
import os
import pickle

import numpy as np


def summarize(pkl, ids, zmin, zmax):
    with open(pkl, 'rb') as fp:
        results = pickle.load(fp)
    n = len(results)
    parts = []
    for tid in ids:
        z = np.array([r['tag_dict'][tid]['tvec'][2] for r in results if tid in r['tag_dict']])
        if len(z) == 0:
            parts.append(f'tag {tid}: not detected')
            continue
        ok = ((z > zmin) & (z < zmax)).mean() * 100
        parts.append(f'tag {tid}: {len(z)}/{n} frames, z median {np.median(z):.4f} '
                     f'(p5 {np.percentile(z, 5):.4f}, p95 {np.percentile(z, 95):.4f}), {ok:.0f}% inside window')
    return parts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path', help='a tag_detection.pkl or a folder to search recursively')
    ap.add_argument('--ids', default='0,1', help='finger tag ids (right gripper: 0,1; left: 6,7)')
    ap.add_argument('--nominal_z', type=float, default=0.072)
    ap.add_argument('--tol', type=float, default=0.008)
    args = ap.parse_args()

    ids = [int(x) for x in args.ids.split(',')]
    zmin, zmax = args.nominal_z - args.tol, args.nominal_z + args.tol
    files = [args.path] if args.path.endswith('.pkl') else sorted(
        glob.glob(os.path.join(os.path.expanduser(args.path), '**', 'tag_detection.pkl'), recursive=True))
    if not files:
        raise SystemExit('No tag_detection.pkl found (run pipeline step 04 first).')
    print(f'step 06 window: {zmin:.3f} to {zmax:.3f} m\n')
    for f in files:
        print(os.path.relpath(f, os.path.dirname(os.path.expanduser(args.path.rstrip('/')))))
        for line in summarize(f, ids, zmin, zmax):
            print('   ' + line)


if __name__ == '__main__':
    main()
