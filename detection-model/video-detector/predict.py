"""
predict.py
-----------
Step 3. Score a new video. Works for ANY video - no face needed.

Longer videos are scored in several windows (about one per 5 seconds, up to 24).
Each window is the same 6-frame unit the classifier was trained on; the window
scores are combined into one video score (see AGGREGATION).

CLI:
    python predict.py --video suspect.mp4 --checkpoint head_norm.pt
    python predict.py --video suspect.mp4 --checkpoint head_norm.pt --aggregation max

From other code (e.g. the FastAPI backend):
    from predict import VideoDetector
    detector = VideoDetector("head_norm.pt")   # load once at server start
    result = detector.predict("suspect.mp4")
"""
import argparse
import json

import torch

import common
import preprocess

AGGREGATION = "mean"   # "mean" | "max" | "top3"


def risk_band(p):
    # PLACEHOLDER thresholds - calibrate on your validation/unseen-test results
    # before trusting these bands in the certificate annexure.
    if p < 0.35:
        return "Low"
    if p < 0.65:
        return "Medium"
    return "High"


def aggregate_scores(probs, how=AGGREGATION):
    """Combine per-window probabilities into one video probability.
    mean : stable, fewest false alarms (default)
    max  : most sensitive to a short fake segment, but more false alarms on long videos
    top3 : average of the three highest windows (a middle ground)"""
    if how == "max":
        return max(probs)
    if how == "top3":
        top = sorted(probs, reverse=True)[:3]
        return sum(top) / len(top)
    return sum(probs) / len(probs)


class VideoDetector:
    def __init__(self, checkpoint, device=None):
        self.device = device or common.get_device()
        ckpt = torch.load(checkpoint, map_location="cpu")
        self.n_frames = ckpt["n_frames"]          # frames per window (same as training)
        self.head = common.Head(ckpt["in_dim"], ckpt["hidden"])
        self.head.load_state_dict(ckpt["state_dict"])
        self.head.eval()
        self.model, self.processor = common.load_backbone(self.device)

    def predict(self, video_path, aggregation=None):
        how = aggregation or AGGREGATION
        windows = preprocess.sample_windows(video_path, self.n_frames)
        if not windows:
            raise ValueError("Could not read at least 2 frames from this video")
        all_frames = [f for _, frames in windows for f in frames]
        emb = common.embed_frames(all_frames, self.model, self.processor, self.device)  # one batched pass

        probs, pos = [], 0
        for _, frames in windows:
            e = emb[pos:pos + len(frames)]
            pos += len(frames)
            x = torch.tensor(common.pool_features(e)).unsqueeze(0)
            with torch.no_grad():
                probs.append(torch.sigmoid(self.head(x)).item())

        prob = aggregate_scores(probs, how)
        span = (self.n_frames - 1) * preprocess.STEP_S
        return {
            "video": str(video_path),
            "fake_probability": round(prob, 4),
            "risk_band": risk_band(prob),
            "frames_analysed": len(all_frames),
            "windows_analysed": len(windows),
            "max_window_probability": round(max(probs), 4),
            "aggregation": how,
            "window_scores": [
                {"start_s": round(s, 2), "end_s": round(s + span, 2), "probability": round(p, 4)}
                for (s, _), p in zip(windows, probs)
            ],
            "backbone": common.MODEL_NAME,
        }


def main():
    ap = argparse.ArgumentParser(description="Score a video for AI generation")
    ap.add_argument("--video", required=True)
    ap.add_argument("--checkpoint", default="head_norm.pt")
    ap.add_argument("--aggregation", choices=["mean", "max", "top3"], default=None)
    args = ap.parse_args()
    print(json.dumps(VideoDetector(args.checkpoint).predict(args.video, args.aggregation), indent=2))


if __name__ == "__main__":
    main()
