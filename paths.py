
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "blissDLX_data"

ASSETS_DIR = DATA_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "logo.png"
DOWNLOADS_DIR = DATA_DIR / "downloads"

EXE_SUFFIX = ".exe" if sys.platform == "win32" else ""

YTDLP_PATH = DATA_DIR / f"yt-dlp{EXE_SUFFIX}"
FFMPEG_PATH = DATA_DIR / f"ffmpeg{EXE_SUFFIX}"
FFPROBE_PATH = DATA_DIR / f"ffprobe{EXE_SUFFIX}"
DENO_PATH = DATA_DIR / f"deno{EXE_SUFFIX}"
