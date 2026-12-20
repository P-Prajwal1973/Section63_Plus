import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from app.detector import Detector


class DetectorWindowScoresTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.checkpoint = Path(self.temp_dir.name) / "head.pt"
        self.checkpoint.touch()

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_prediction(self, prediction):
        class FakeVideoDetector:
            def predict(self, video_path):
                return prediction

        fake_predict_module = types.ModuleType("predict")
        fake_predict_module.VideoDetector = FakeVideoDetector
        detector = Detector(self.checkpoint)
        detector._instance = FakeVideoDetector()
        with patch.dict(sys.modules, {"predict": fake_predict_module}):
            return detector.predict(Path("sample.mp4"))

    def test_returns_each_window_score_for_the_timeline(self):
        result = self.run_prediction({
            "fake_probability": 0.55,
            "risk_band": "Medium",
            "frames_analysed": 12,
            "backbone": "test-model",
            "window_scores": [
                {"start_s": 0.0, "end_s": 2.0, "probability": 0.4},
                {"start_s": 5.0, "end_s": 7.0, "probability": 0.7},
            ],
        })

        self.assertEqual(
            result["windowScores"],
            [
                {"startSeconds": 0.0, "endSeconds": 2.0, "score": 0.4},
                {"startSeconds": 5.0, "endSeconds": 7.0, "score": 0.7},
            ],
        )

    def test_falls_back_to_overall_score_if_window_scores_are_unavailable(self):
        result = self.run_prediction({
            "fake_probability": 0.55,
            "risk_band": "Medium",
            "frames_analysed": 6,
            "backbone": "test-model",
        })

        self.assertEqual(
            result["windowScores"],
            [{"startSeconds": 0.0, "endSeconds": 0.0, "score": 0.55}],
        )


if __name__ == "__main__":
    unittest.main()
