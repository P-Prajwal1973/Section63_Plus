import sys
from pathlib import Path


class Detector:
    def __init__(self, checkpoint: Path):
        self.checkpoint = checkpoint
        self._instance = None

    def predict(self, video_path: Path):
        if not self.checkpoint.is_file():
            raise RuntimeError(f"Detector checkpoint not found: {self.checkpoint}")
        model_dir = self.checkpoint.parent
        if str(model_dir) not in sys.path:
            sys.path.insert(0, str(model_dir))
        try:
            from predict import VideoDetector
        except Exception as exc:
            raise RuntimeError(
                "The video detector could not be loaded. "
                "Restart the backend after installing backend\\requirements.txt."
            ) from exc

        if self._instance is None:
            self._instance = VideoDetector(str(self.checkpoint))
        prediction = self._instance.predict(str(video_path))
        score = float(prediction["fake_probability"])
        windows = prediction.get("window_scores", [])
        window_scores = [
            {
                "startSeconds": float(window["start_s"]),
                "endSeconds": float(window["end_s"]),
                "score": float(window["probability"]),
            }
            for window in windows
        ]
        if not window_scores:
            window_scores = [{"startSeconds": 0.0, "endSeconds": 0.0, "score": score}]
        return {
            "riskScore": score,
            "windowScores": window_scores,
            "model": f"{prediction['backbone']} + trained classifier head",
            "riskBand": prediction["risk_band"],
            "framesAnalysed": prediction["frames_analysed"],
        }
