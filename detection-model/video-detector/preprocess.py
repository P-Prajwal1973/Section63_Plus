"""
preprocess.py
--------------
Torch-free video preprocessing shared by extraction, prediction and diagnostics.

Why it exists: in GenVideo the real and fake clips differ in duration, fps,
resolution, aspect ratio and compression. A classifier can use those instead of
real AI-generation artifacts (the diagnostic scored 100% from metadata alone).
So EVERY video now gets the same treatment:
  * frames are taken at a FIXED time spacing (STEP_S seconds) from the middle of
    the video, so duration and fps no longer matter;
  * each frame is centre-cropped to 4:3 and resized to 298x224 (the size of the
    lowest-quality source, so nothing looks "sharper" just because it was larger);
  * each frame is re-compressed as JPEG at the same quality.
This removes the EASY shortcuts. It cannot prove that nothing else differs
(content and source still do) - see diagnose_shortcuts.py --pixel_stats.
"""
import math

import cv2
import numpy as np

TARGET_W, TARGET_H = 298, 224
STEP_S = 0.4
JPEG_QUALITY = 75


def normalize_frame(frame_bgr):
    """Same crop, size and compression for every frame (BGR in, BGR out)."""
    h, w = frame_bgr.shape[:2]
    target_ar = TARGET_W / TARGET_H
    if w / h > target_ar:                      # too wide -> crop the sides
        new_w = int(round(h * target_ar))
        x0 = (w - new_w) // 2
        frame_bgr = frame_bgr[:, x0:x0 + new_w]
    else:                                      # too tall -> crop top/bottom
        new_h = int(round(w / target_ar))
        y0 = (h - new_h) // 2
        frame_bgr = frame_bgr[y0:y0 + new_h]
    interp = cv2.INTER_AREA if frame_bgr.shape[1] >= TARGET_W else cv2.INTER_CUBIC
    frame_bgr = cv2.resize(frame_bgr, (TARGET_W, TARGET_H), interpolation=interp)
    ok, buf = cv2.imencode(".jpg", frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def frame_times(duration, n_frames, step_s=STEP_S):
    """Fixed spacing, centred in the video. Short videos just get fewer frames."""
    n = min(n_frames, int(duration / step_s) + 1)
    span = (n - 1) * step_s
    start = max(0.0, (duration - span) / 2)
    return [start + k * step_s for k in range(n)]


def sample_frames(video_path, n_frames, step_s=STEP_S):
    """Up to n_frames normalised RGB frames at a fixed time spacing."""
    cap = cv2.VideoCapture(str(video_path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    if total <= 0 or fps <= 0:
        cap.release()
        return frames
    for t in frame_times(total / fps, n_frames, step_s):
        idx = min(int(round(t * fps)), total - 1)
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if ok:
            frames.append(cv2.cvtColor(normalize_frame(frame), cv2.COLOR_BGR2RGB))
    cap.release()
    return frames


# ---------------------------------------------------------------------------
# Longer videos: score several windows instead of one.
# The classifier was trained on ONE window (n_frames frames, STEP_S apart), so
# every window keeps exactly that shape. More video -> more windows, never a
# longer window (a longer window would change the pooled features).
# ---------------------------------------------------------------------------
SECONDS_PER_WINDOW = 5.0   # about one window for every 5 s of video
MAX_WINDOWS = 24           # cap, so very long videos stay fast (24 windows = 144 frames)


def plan_windows(duration, n_frames, step_s=STEP_S,
                 seconds_per_window=SECONDS_PER_WINDOW, max_windows=MAX_WINDOWS):
    """Frame times for several windows spread evenly across the video.
    Short videos get ONE window, identical to sample_frames()."""
    k = max(1, min(max_windows, math.ceil(duration / seconds_per_window)))
    if k == 1:
        return [frame_times(duration, n_frames, step_s)]
    n = min(n_frames, int(duration / step_s) + 1)
    span = (n - 1) * step_s
    windows = []
    for i in range(k):
        centre = duration * (i + 0.5) / k
        start = min(max(0.0, centre - span / 2), max(0.0, duration - span))
        windows.append([start + j * step_s for j in range(n)])
    return windows


def sample_windows(video_path, n_frames, step_s=STEP_S,
                   seconds_per_window=SECONDS_PER_WINDOW, max_windows=MAX_WINDOWS):
    """List of (start_seconds, frames) per window. Windows with fewer than 2
    readable frames are dropped."""
    cap = cv2.VideoCapture(str(video_path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    out = []
    if total <= 0 or fps <= 0:
        cap.release()
        return out
    for times in plan_windows(total / fps, n_frames, step_s, seconds_per_window, max_windows):
        frames = []
        for t in times:
            idx = min(int(round(t * fps)), total - 1)
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frame = cap.read()
            if ok:
                frames.append(cv2.cvtColor(normalize_frame(frame), cv2.COLOR_BGR2RGB))
        if len(frames) >= 2:
            out.append((times[0], frames))
    cap.release()
    return out
