"""Small helpers shared by the check scripts: frame reading and ArUco detection.

Works with PyAV (in the UMI conda env) or plain OpenCV, and with the ArUco API of
both OpenCV 4.6 and earlier (cv2.aruco.detectMarkers) and 4.7+ (ArucoDetector).
"""
import sys

import cv2
import numpy as np


def video_info(path):
    """Return (fps, n_frames_estimate)."""
    try:
        import av
        with av.open(path) as c:
            s = c.streams.video[0]
            fps = float(s.average_rate)
            n = s.frames or int(float(s.duration * s.time_base) * fps)
            return fps, n
    except ImportError:
        cap = cv2.VideoCapture(path)
        fps, n = cap.get(cv2.CAP_PROP_FPS), int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        return fps, n


def iter_frames(path, step=1, start=0, stop=None):
    """Yield (frame_index, BGR image) for frames start, start+step, ... < stop."""
    try:
        import av
        with av.open(path) as c:
            s = c.streams.video[0]
            s.thread_type = 'AUTO'
            for i, f in enumerate(c.decode(s)):
                if stop is not None and i >= stop:
                    break
                if i >= start and (i - start) % step == 0:
                    yield i, f.to_ndarray(format='bgr24')
        return
    except ImportError:
        pass
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f'Cannot open {path} (install PyAV: pip install av)')
    i = 0
    while True:
        ok, f = cap.read()
        if not ok or (stop is not None and i >= stop):
            break
        if i >= start and (i - start) % step == 0:
            yield i, f
        i += 1
    cap.release()


def read_frame(path, index):
    for _, f in iter_frames(path, start=index, stop=index + 1):
        return f
    sys.exit(f'Frame {index} not found in {path}')


def detect_aruco(img, dict_name='DICT_4X4_50'):
    """Return {id: corners(4x2)} for all markers found."""
    d = cv2.aruco.getPredefinedDictionary(getattr(cv2.aruco, dict_name))
    if hasattr(cv2.aruco, 'ArucoDetector'):
        corners, ids, _ = cv2.aruco.ArucoDetector(d, cv2.aruco.DetectorParameters()).detectMarkers(img)
    else:
        corners, ids, _ = cv2.aruco.detectMarkers(img, d, parameters=cv2.aruco.DetectorParameters_create())
    if ids is None:
        return {}
    return {int(i): np.asarray(c).reshape(4, 2) for i, c in zip(np.asarray(ids).ravel(), corners)}


def load_mask(path, shape):
    """Load slam_mask.png (255 = masked gripper/mirror area) resized to the frame shape."""
    m = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if m is None:
        sys.exit(f'Cannot read mask {path}')
    if m.shape != shape[:2]:
        m = cv2.resize(m, (shape[1], shape[0]), interpolation=cv2.INTER_NEAREST)
    return m > 127


def apply_mask(img, masked):
    out = img.copy()
    out[masked] = 0
    return out
