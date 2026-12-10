"""Central settings: folder paths, limits and allowed values."""
import os
from pathlib import Path

# Folder that contains this file. All paths are built from it, so the app works
# no matter which folder the terminal is opened in.
APP_DIR = Path(__file__).resolve().parent

# DOCVERIFY_HOME is only used by the automated tests, to avoid touching real data.
DATA_ROOT = Path(os.environ.get("DOCVERIFY_HOME", APP_DIR))

DB_PATH = DATA_ROOT / "data" / "docverify.db"
UPLOAD_DIR = DATA_ROOT / "uploads"
QR_DIR = DATA_ROOT / "generated_qr"
SAMPLE_DIR = DATA_ROOT / "assets" / "samples"
STYLE_PATH = APP_DIR / "assets" / "style.css"

MAX_FILE_MB = 10  # keep equal to maxUploadSize in .streamlit/config.toml
MAX_FILE_BYTES = MAX_FILE_MB * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000

ALLOWED_EXTENSIONS = ["pdf", "png", "jpg", "jpeg"]
CATEGORIES = ["Certificate", "Academic Record", "Identity Document", "Other"]

AUTHENTIC = "AUTHENTIC"
TAMPERED = "TAMPERED"
NOT_REGISTERED = "NOT REGISTERED"


def ensure_folders() -> None:
    for folder in (DB_PATH.parent, UPLOAD_DIR, QR_DIR, SAMPLE_DIR):
        folder.mkdir(parents=True, exist_ok=True)
