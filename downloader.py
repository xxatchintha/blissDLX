import yt_dlp
from pathlib import Path

def download_audio(url, output_directory):
    output_directory = Path(output_directory).resolve()
    output_directory.mkdir(parents=True, exist_ok=True)
    ydl_options = {
        "format": "bestaudio/best"
        "noplaylist": True #prevents downloading an entire playlist accidentally, not within the scope of the project
        "outtmpl" :
        }