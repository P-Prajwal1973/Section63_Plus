"""
diagnose_shortcuts.py
----------------------
Checks whether a near-perfect score could come from SHORTCUTS instead of real
AI-generation artifacts. No GPU and no torch needed.

Check A (--root): can a model that sees ONLY duration / fps / resolution / aspect
        ratio tell real from fake? Reads the ORIGINAL file headers, so it will
        stay high after preprocessing - it describes the dataset, not your model.
Check B (--features): which feature group (mean / std / diff of the embeddings)
        separates the classes on its own?
Check C (--root --pixel_stats): AFTER normalisation, can simple image statistics
        (sharpness, brightness, saturation, JPEG size, motion) separate the
        classes? If one of them alone scores ~1.0, a shortcut is still left.

Example:
    python diagnose_shortcuts.py --root C:\\Users\\Monish\\gv\\train --features C:\\Users\\Monish\\features_norm --pixel_stats
"""
import argparse
import random
from pathlib import Path

import cv2
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

import preprocess

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
META_NAMES = ["duration_s", "fps", "width", "height", "aspect"]
STAT_NAMES = ["sharpness", "brightness", "saturation", "jpeg_size", "motion"]


def select_videos(root, max_per_class, seed):
    """Same videos, same order as extract_features.py (same seed and shuffle)."""
    root = Path(root)
    rng = random.Random(seed)
    chosen = []
    for label, cls in (("real", 0), ("fake", 1)):
        vids = sorted(p for p in (root / label).rglob("*") if p.suffix.lower() in VIDEO_EXTS)
        rng.shuffle(vids)
        chosen += [(v, cls) for v in vids[:max_per_class]]
    return chosen


def video_meta(path):
    cap = cv2.VideoCapture(str(path))
    n, fps = cap.get(cv2.CAP_PROP_FRAME_COUNT), cap.get(cv2.CAP_PROP_FPS)
    w, h = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    cap.release()
    if not (n > 0 and fps > 0 and w > 0 and h > 0):
        return None
    return [n / fps, fps, w, h, w / h]


def frame_stats(frames_rgb):
    gray = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames_rgb]
    sharp = np.mean([cv2.Laplacian(g, cv2.CV_64F).var() for g in gray])
    bright = np.mean([g.mean() for g in gray])
    sat = np.mean([cv2.cvtColor(f, cv2.COLOR_RGB2HSV)[..., 1].mean() for f in frames_rgb])
    jpeg = np.mean([len(cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 90])[1]) for f in frames_rgb])
    motion = (np.mean([np.abs(a.astype(np.float32) - b.astype(np.float32)).mean()
                       for a, b in zip(gray[:-1], gray[1:])]) if len(gray) > 1 else 0.0)
    return [sharp, bright, sat, jpeg, motion]


def split_acc(model, X, y, seed):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=seed)
    model.fit(Xtr, ytr)
    return model.score(Xte, yte)


def report_table(title, names, X, y, seed):
    print(f"\n=== {title} ({len(y)} videos: {(y == 0).sum()} real, {(y == 1).sum()} fake) ===")
    print(f"{'':12}{'real median':>14}{'fake median':>14}")
    for i, name in enumerate(names):
        print(f"{name:12}{np.median(X[y == 0, i]):>14.2f}{np.median(X[y == 1, i]):>14.2f}")
    rf = RandomForestClassifier(n_estimators=200, random_state=seed)
    print(f"\nAll together -> accuracy {split_acc(rf, X, y, seed):.3f}   (50% = no signal)")
    for i, name in enumerate(names):
        acc = split_acc(DecisionTreeClassifier(max_depth=3, random_state=seed), X[:, [i]], y, seed)
        print(f"  {name:12} alone -> {acc:.3f}")


def check_metadata(root, max_per_class, seed):
    rows, labels = [], []
    for v, cls in select_videos(root, max_per_class, seed):
        m = video_meta(v)
        if m is not None:
            rows.append(m)
            labels.append(cls)
    report_table("Check A: original file metadata only", META_NAMES, np.array(rows), np.array(labels), seed)


def check_pixel_stats(root, max_per_class, seed, n_frames):
    rows, labels = [], []
    for v, cls in select_videos(root, max_per_class, seed):
        frames = preprocess.sample_frames(v, n_frames)
        if len(frames) >= 2:
            rows.append(frame_stats(frames))
            labels.append(cls)
    report_table("Check C: image statistics AFTER normalisation", STAT_NAMES, np.array(rows), np.array(labels), seed)


def load_pooled(feat_dir):
    X, y = [], []
    for label, cls in (("real", 0), ("fake", 1)):
        for f in sorted((Path(feat_dir) / label).glob("*.npy")):
            emb = np.load(f)
            mean = emb.mean(axis=0)
            std = emb.std(axis=0) if len(emb) > 1 else np.zeros_like(mean)
            diff = np.abs(np.diff(emb, axis=0)).mean(axis=0) if len(emb) > 1 else np.zeros_like(mean)
            X.append(np.concatenate([mean, std, diff]))
            y.append(cls)
    return np.array(X), np.array(y)


def check_features(feat_dir, seed):
    X, y = load_pooled(feat_dir)
    d = X.shape[1] // 3
    parts = {"mean (what it looks like)": X[:, :d], "std (variation across frames)": X[:, d:2 * d],
             "diff (frame-to-frame change)": X[:, 2 * d:], "all three": X}
    print(f"\n=== Check B: which feature groups separate the classes ({len(y)} videos) ===")
    for name, Xs in parts.items():
        acc = split_acc(make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)), Xs, y, seed)
        print(f"  {name:32} -> {acc:.3f}")


def main():
    ap = argparse.ArgumentParser(description="Check a real/fake dataset for shortcut signals")
    ap.add_argument("--root", help="Folder with real/ and fake/ videos (same one used for extraction)")
    ap.add_argument("--features", help="Folder from extract_features.py")
    ap.add_argument("--pixel_stats", action="store_true", help="Run Check C (decodes frames; slower)")
    ap.add_argument("--frames", type=int, default=6, help="Use the SAME value as extraction")
    ap.add_argument("--max_per_class", type=int, default=400, help="Use the SAME value as extraction")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    if not (args.root or args.features):
        raise SystemExit("Give --root and/or --features")
    if args.root:
        check_metadata(args.root, args.max_per_class, args.seed)
        if args.pixel_stats:
            check_pixel_stats(args.root, args.max_per_class, args.seed, args.frames)
    if args.features:
        check_features(args.features, args.seed)
    print("\nHow to read this: if any single item scores far above 50%, the data has a shortcut and a "
          "high score on it does not prove the model found AI artifacts.")


if __name__ == "__main__":
    main()