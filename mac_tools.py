import subprocess
from pathlib import Path
from PySide6.QtWidgets import QFileDialog, QMessageBox
from PySide6.QtCore import QSettings
import shutil

from paths import (
    IS_FROZEN,
    DATA_DIR,
    YTDLP_PATH,
    BUNDLED_YTDLP_PATH
)

def validate_ffmpeg(ffmpeg_path: Path) -> bool:
    if not ffmpeg_path.is_file():
        return False
    
    ffprobe_path = ffmpeg_path.parent / "ffprobe"
    if not ffprobe_path.is_file():
        return False

    try:
        for executable in (ffmpeg_path, ffprobe_path):
            result = subprocess.run(
                [str(executable), "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode != 0:
                return False

    except (OSError, subprocess.TimeoutExpired):
        return False

    return True

def locate_ffmpeg(parent, settings: QSettings) -> bool:
    filename, _ = QFileDialog.getOpenFileName(
        parent,
        "Locate FFmpeg",
        "/opt/homebrew/bin",
        options=QFileDialog.Option.DontResolveSymlinks
    )

    if not filename:
        return False

    ffmpeg_path = Path(filename)

    if ffmpeg_path.name != "ffmpeg" or not validate_ffmpeg(ffmpeg_path):
        QMessageBox.warning(
            parent,
            "Invalid FFmpeg installation",
            "Please select a working ffmpeg executable with ffprobe "
            "in the same directory."
        )
        return False

    settings.setValue("ffmpeg_path", str(ffmpeg_path))
    return True

def get_ffmpeg_path(settings: QSettings) -> Path | None:
    saved_path = settings.value("ffmpeg_path", "")

    if saved_path:
        ffmpeg_path = Path(saved_path)

        if ffmpeg_path.name == "ffmpeg" and validate_ffmpeg(ffmpeg_path):
            return ffmpeg_path

    return None
def setup_ytdlp():
    if not IS_FROZEN:
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not YTDLP_PATH.exists():
        shutil.copy2(BUNDLED_YTDLP_PATH, YTDLP_PATH)
        YTDLP_PATH.chmod(0o755)