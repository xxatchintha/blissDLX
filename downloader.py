import yt_dlp
from pathlib import Path

def download_audio(url, output_directory):
    if not url.strip():
        raise ValueError("URL Cannot be empty")
    output_directory = Path(output_directory).resolve()
    output_directory.mkdir(parents=True, exist_ok=True)
    ydl_options = {
        "format": "bestaudio/best",
        "noplaylist": True, #prevents downloading an entire playlist accidentally, not within the scope of the project
        "outtmpl" : str(output_directory / "%(title)s.%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav"
            }
        ]
        }
    finished_files = []

    with yt_dlp.YoutubeDL(ydl_options) as ydl:
        ydl.add_post_hook(finished_files.append)
        ydl.extract_info(url, download=True)

    if len(finished_files) != 1:
        raise RuntimeError("Expected exactly one finished audio file")

    wav_path = Path(finished_files[0]).resolve()
    if wav_path.suffix.lower() != ".wav" or not wav_path.is_file():
        raise RuntimeError(f"Couldn't find the finished WAV: {wav_path}")

    return wav_path