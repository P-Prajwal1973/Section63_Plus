from pathlib import Path
import os


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("SECTION63_DATA_DIR", ROOT_DIR / "backend" / "data"))
UPLOAD_DIR = DATA_DIR / "uploads"
DATABASE_PATH = DATA_DIR / "section63.sqlite3"
CHECKPOINT_PATH = Path(
    os.getenv(
        "SECTION63_CHECKPOINT",
        ROOT_DIR / "detection-model" / "video-detector" / "head.pt",
    )
)
MAX_UPLOAD_BYTES = int(os.getenv("SECTION63_MAX_UPLOAD_BYTES", 500 * 1024 * 1024))
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "SECTION63_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
