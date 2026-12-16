import subprocess
import sys
import json
from pathlib import Path
if sys.platform == "darwin":
    from mac_tools import get_ffmpeg_path
    from PySide6.QtCore import QSettings

from paths import (
    DATA_DIR,
    YTDLP_PATH,
    FFMPEG_PATH,
    FFPROBE_PATH,
    DENO_PATH
)


def download_audio(url, output_directory):
    if not url.strip():
        raise ValueError("URL Cannot be empty")
    if sys.platform == "darwin":
        settings = QSettings("blissDLX", "blissDLX")
        ffmpeg_path = get_ffmpeg_path(settings)

        if ffmpeg_path is None:
            raise FileNotFoundError(
                "Please locate FFmpeg through the Tools menu."
            )

        ffprobe_path = ffmpeg_path.parent / "ffprobe"
    else:
        ffmpeg_path = FFMPEG_PATH
        ffprobe_path = FFPROBE_PATH
    for dependency in (
        YTDLP_PATH,
        ffmpeg_path,
        ffprobe_path,
        DENO_PATH
    ):
        if not dependency.is_file():
            raise FileNotFoundError(
                f"Missing dependency: {dependency.name}"
            )

    output_directory = Path(output_directory).resolve()
    output_directory.mkdir(parents=True, exist_ok=True)

    command = [
        str(YTDLP_PATH),
        "--ignore-config",
        "--encoding", "utf-8",
        "--no-playlist",
        "--format", "bestaudio/best",
        "--extract-audio",
        "--audio-format", "wav",
        "--ffmpeg-location", str(ffmpeg_path.parent),
        "--js-runtimes", f"deno:{DENO_PATH}",
        "--output", str(output_directory / "%(title)s.%(ext)s"),
        "--print", "after_move:%(.{filepath,title})j",
        "--no-simulate",
        "--",
        url.strip() 
        ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=(
            subprocess.CREATE_NO_WINDOW
            if sys.platform == "win32"
            else 0
        )
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())

    finished_files = result.stdout.strip().splitlines()

    if len(finished_files) != 1:
        raise RuntimeError(
            "Expected exactly one finished audio file"
        )

    info = json.loads(finished_files[0])

    wav_path = Path(info["filepath"]).resolve()

    if wav_path.suffix.lower() != ".wav" or not wav_path.is_file():
        raise RuntimeError(
            f"Couldn't find the finished WAV: {wav_path}"
        )

    return wav_path, info["title"]