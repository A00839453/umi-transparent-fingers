#!/usr/bin/env python3
"""Calibrate a GoPro fisheye lens from a checkerboard video, for the UMI pipeline.

Writes:
  - a UMI-format intrinsics JSON (same layout as example/calibration/gopro_intrinsics_2_7k.json)
  - a text file with the values to paste into a copy of the ORB-SLAM3 settings yaml

Model: OpenCV fisheye (Kannala-Brandt, k1..k4), the same model UMI uses
(umi/common/cv_util.py parse_fisheye_intrinsics).

Example:
  python calibrate_fisheye.py --video GX010020.MP4 --square_mm 25.0 \
      --out ~/umi_data/calibration_mod2/gopro_intrinsics_2_7k.json

Board: assets/checkerboard_A4_10x7_25mm.pdf = 10x7 squares = 9x6 INNER corners.
Measure one printed square with a caliper and pass that value as --square_mm.

Requires: opencv-python (contrib not needed), numpy, and either PyAV (`av`, in the
UMI conda env) or an OpenCV build that can decode HEVC.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

# UMI's reference calibration (HERO9 + Max Lens Mod 1.0), for comparison only.
UMI_REF = dict(f=796.8544625226342, cx=1354.4265245977356, cy=1011.4847310011687)


def iter_frames(path, step):
    """Yield (index, BGR frame) for every `step`-th frame."""
    try:
        import av  # PyAV decodes GoPro HEVC reliably
        with av.open(path) as container:
            stream = container.streams.video[0]
            stream.thread_type = 'AUTO'
            for i, frame in enumerate(container.decode(stream)):
                if i % step == 0:
                    yield i, frame.to_ndarray(format='bgr24')
        return
    except ImportError:
        pass
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f'Cannot open {path}. Install PyAV (pip install av) or use the umi env.')
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if i % step == 0:
            yield i, frame
        i += 1
    cap.release()


def detect(gray, pattern, detect_scale):
    """Find inner corners. Detect on a downscaled image for speed, refine at full res."""
    small = cv2.resize(gray, None, fx=detect_scale, fy=detect_scale, interpolation=cv2.INTER_AREA)
    flags = cv2.CALIB_CB_EXHAUSTIVE | cv2.CALIB_CB_NORMALIZE_IMAGE
    ok, corners = cv2.findChessboardCornersSB(small, pattern, flags=flags)
    if not ok:
        return None
    corners = corners.astype(np.float32) / detect_scale
    term = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.01)
    corners = cv2.cornerSubPix(gray, corners, (7, 7), (-1, -1), term)
    return corners.reshape(-1, 2)


def spread_select(views, max_views, w, h, grid=6):
    """Pick up to max_views detections, preferring board positions not seen yet."""
    if len(views) <= max_views:
        return views
    chosen, seen = [], set()
    # first pass: one view per new grid cell (by board centroid)
    for v in views:
        c = v['corners'].mean(axis=0)
        cell = (int(c[0] / w * grid), int(c[1] / h * grid))
        if cell not in seen:
            seen.add(cell)
            chosen.append(v)
    rest = [v for v in views if v not in chosen]
    if len(chosen) < max_views and rest:
        idx = np.linspace(0, len(rest) - 1, max_views - len(chosen)).astype(int)
        chosen += [rest[i] for i in sorted(set(idx))]
    return chosen[:max_views]


def coverage_map(views, w, h, grid=4):
    cov = np.zeros((grid, grid), dtype=int)
    for v in views:
        for x, y in v['corners']:
            cov[min(int(y / h * grid), grid - 1), min(int(x / w * grid), grid - 1)] += 1
    return cov


def _flag(name):
    """Fisheye flag constant; its location differs between OpenCV 4.x and 5.x."""
    for mod in (getattr(cv2, 'fisheye', None), cv2):
        if mod is not None and hasattr(mod, name):
            return getattr(mod, name)
    if hasattr(cv2, 'FISHEYE_' + name):
        return getattr(cv2, 'FISHEYE_' + name)
    raise AttributeError(f'OpenCV has no fisheye flag {name}')


def calibrate(obj, img, size, f_guess):
    w, h = size
    K = np.array([[f_guess, 0, w / 2], [0, f_guess, h / 2], [0, 0, 1]], dtype=np.float64)
    D = np.zeros((4, 1), dtype=np.float64)
    flags = (_flag('CALIB_RECOMPUTE_EXTRINSIC') | _flag('CALIB_FIX_SKEW')
             | _flag('CALIB_USE_INTRINSIC_GUESS'))
    term = (cv2.TERM_CRITERIA_COUNT + cv2.TERM_CRITERIA_EPS, 200, 1e-9)
    rms, K, D, rvecs, tvecs = cv2.fisheye.calibrate(obj, img, size, K, D, flags=flags, criteria=term)
    return rms, K, D, rvecs, tvecs


def per_view_errors(obj, img, K, D, rvecs, tvecs):
    errs = []
    for o, i, r, t in zip(obj, img, rvecs, tvecs):
        proj, _ = cv2.fisheye.projectPoints(o, r, t, K, D)
        errs.append(float(np.sqrt(np.mean(np.sum((proj.reshape(-1, 2) - i.reshape(-1, 2)) ** 2, axis=1)))))
    return np.array(errs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--video', required=True)
    ap.add_argument('--square_mm', type=float, required=True, help='measured side of one printed square')
    ap.add_argument('--cols', type=int, default=9, help='inner corners per row (default 9)')
    ap.add_argument('--rows', type=int, default=6, help='inner corners per column (default 6)')
    ap.add_argument('--step', type=int, default=10, help='use every Nth frame (default 10)')
    ap.add_argument('--max_views', type=int, default=80)
    ap.add_argument('--detect_scale', type=float, default=0.5)
    ap.add_argument('--f_guess', type=float, default=None,
                    help='initial focal length in px (default: UMI value scaled to the image width)')
    ap.add_argument('--slam_width', type=int, default=960, help='image width ORB-SLAM3 works at (default 960)')
    ap.add_argument('--out', required=True, help='output intrinsics JSON path')
    ap.add_argument('--debug_dir', default=None, help='save a few annotated detections here')
    args = ap.parse_args()

    pattern = (args.cols, args.rows)
    objp = np.zeros((1, args.cols * args.rows, 3), np.float64)
    objp[0, :, :2] = np.mgrid[0:args.cols, 0:args.rows].T.reshape(-1, 2) * (args.square_mm / 1000.0)

    views, n_frames, size, fps = [], 0, None, None
    try:
        import av
        with av.open(args.video) as c:
            fps = float(c.streams.video[0].average_rate)
    except Exception:
        cap = cv2.VideoCapture(args.video)
        fps = cap.get(cv2.CAP_PROP_FPS) or None
        cap.release()

    for idx, frame in iter_frames(args.video, args.step):
        n_frames += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        size = (gray.shape[1], gray.shape[0])
        corners = detect(gray, pattern, args.detect_scale)
        if corners is not None:
            views.append(dict(frame=idx, corners=corners))
            if args.debug_dir and len(views) <= 10:
                os.makedirs(args.debug_dir, exist_ok=True)
                dbg = frame.copy()
                cv2.drawChessboardCorners(dbg, pattern, corners.reshape(-1, 1, 2).astype(np.float32), True)
                cv2.imwrite(os.path.join(args.debug_dir, f'det_{idx:06d}.jpg'), dbg)
        if n_frames % 20 == 0:
            print(f'frames checked {n_frames}, board found in {len(views)}', flush=True)
    print()
    if size is None:
        sys.exit('No frames read from the video.')
    w, h = size
    if len(views) < 15:
        sys.exit(f'Only {len(views)} detections. Need at least 15: slower motion, better light, '
                 f'check --cols/--rows match the INNER corners of your board.')

    views = spread_select(views, args.max_views, w, h)
    f_guess = args.f_guess or UMI_REF['f'] * w / 2704.0
    obj = [objp.copy() for _ in views]
    img = [v['corners'].reshape(1, -1, 2).astype(np.float64) for v in views]

    # calibrate, drop outlier views (> 3x median error), calibrate again
    for it in range(3):
        try:
            rms, K, D, rvecs, tvecs = calibrate(obj, img, size, f_guess)
        except cv2.error as e:
            sys.exit(f'Calibration failed: {e}\nTry more varied views or a different --f_guess.')
        errs = per_view_errors(obj, img, K, D, rvecs, tvecs)
        keep = errs <= max(3 * np.median(errs), 0.5)
        if keep.all() or it == 2:
            break
        print(f'dropping {int((~keep).sum())} outlier views (error > {3 * np.median(errs):.2f} px)')
        obj = [o for o, k in zip(obj, keep) if k]
        img = [i for i, k in zip(img, keep) if k]
        views = [v for v, k in zip(views, keep) if k]

    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    k = D.ravel().tolist()
    print('\n=== Result ===')
    print(f'views used        : {len(obj)}')
    print(f'RMS reprojection  : {rms:.3f} px   (UMI reference: 0.29 px; aim for < 0.5)')
    print(f'fx, fy            : {fx:.2f}, {fy:.2f}   (UMI Max Lens Mod 1.0: {UMI_REF["f"] * w / 2704:.2f})')
    print(f'cx, cy            : {cx:.2f}, {cy:.2f}   (image centre: {w / 2:.1f}, {h / 2:.1f})')
    print(f'k1..k4            : {", ".join(f"{x:.6f}" for x in k)}')
    print('board coverage (corner counts, 4x4 image grid; zeros = no data there):')
    print(coverage_map(views, w, h))

    out = {
        'final_reproj_error': float(rms),
        'fps': fps,
        'image_height': h,
        'image_width': w,
        'intrinsic_type': 'FISHEYE',
        'intrinsics': {
            'aspect_ratio': float(fy / fx),
            'focal_length': float(fx),
            'principal_pt_x': float(cx),
            'principal_pt_y': float(cy),
            'radial_distortion_1': k[0],
            'radial_distortion_2': k[1],
            'radial_distortion_3': k[2],
            'radial_distortion_4': k[3],
            'skew': 0.0,
        },
        'nr_calib_images': len(obj),
        'stabelized': False,
    }
    out_path = os.path.expanduser(args.out)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w') as fp:
        json.dump(out, fp, indent=4)
    print(f'\nwrote {out_path}')

    # Values for the ORB-SLAM3 settings file, which works on a downscaled image.
    s = args.slam_width / w
    slam_h = round(h * s)
    lines = [
        f'# ORB-SLAM3 camera values for {args.slam_width}x{slam_h} (scale {s:.6f} from {w}x{h})',
        f'# Calibrated from {os.path.basename(args.video)}, RMS {rms:.3f} px, {len(obj)} views',
        f'# CHECK FIRST: UMI\'s own focal scaled the same way is {UMI_REF["f"] * s:.4f}.',
        '# The original gopro10_maxlens yaml should contain about that value for fx/fy.',
        '# If it does, replace these keys in your copy of the yaml (key names may be',
        '# Camera1.fx or Camera.fx depending on the file version; keep the file\'s own names):',
        f'fx: {fx * s:.6f}',
        f'fy: {fy * s:.6f}',
        f'cx: {cx * s:.6f}',
        f'cy: {cy * s:.6f}',
        f'k1: {k[0]:.8f}',
        f'k2: {k[1]:.8f}',
        f'k3: {k[2]:.8f}',
        f'k4: {k[3]:.8f}',
        '# Distortion coefficients do not change with image scale.',
        '# Leave the IMU section and the IMU-to-camera transform as they are (same HERO9 body).',
    ]
    slam_path = os.path.splitext(out_path)[0] + '_orbslam_values.txt'
    with open(slam_path, 'w') as fp:
        fp.write('\n'.join(lines) + '\n')
    print(f'wrote {slam_path}')
    print('\n'.join(lines[6:14]))


if __name__ == '__main__':
    main()
