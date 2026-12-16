import sys
from pathlib import Path

IS_MAC = sys.platform == "darwin"
IS_FROZEN = getattr(sys, "frozen", False)

if IS_FROZEN:
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

if IS_MAC and IS_FROZEN:
    BUNDLE_DIR = Path(sys._MEIPASS) / "blissDLX_data"
    DATA_DIR = Path.home() / "Library" / "Application Support" / "blissDLX"
else:
    BUNDLE_DIR = BASE_DIR / "blissDLX_data"
    DATA_DIR = BUNDLE_DIR

ASSETS_DIR = BUNDLE_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "logo.png"
DOWNLOADS_DIR = DATA_DIR / "downloads"

EXE_SUFFIX = ".exe" if sys.platform == "win32" else ""

YTDLP_PATH = DATA_DIR / f"yt-dlp{EXE_SUFFIX}"
BUNDLED_YTDLP_PATH = BUNDLE_DIR / f"yt-dlp{EXE_SUFFIX}"

FFMPEG_PATH = DATA_DIR / f"ffmpeg{EXE_SUFFIX}"
FFPROBE_PATH = DATA_DIR / f"ffprobe{EXE_SUFFIX}"
DENO_PATH = BUNDLE_DIR / f"deno{EXE_SUFFIX}"