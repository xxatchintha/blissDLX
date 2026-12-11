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
    with yt_dlp.YoutubeDL(ydl_options) as ydl:
        info = ydl.extract_info(url, download=True)
        print(info.get("title"))