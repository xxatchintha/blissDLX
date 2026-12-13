from PySide6.QtWidgets import QFrame
import wave
import numpy as np
from pathlib import Path

class WaveformWidget(QFrame):
    def __init__(self, parent=None):
        self.wav_path = None
        self.peaks = None
        super().__init__(parent)

        self.setMinimumHeight(150)

        self.setStyleSheet("""
            background-color: #171717;
            border: 2px solid #555555;
            border-radius: 4px;
        """)
    def load_audio(self, wav_path):
        wav_path = Path(wav_path).resolve()

        with wave.open(str(wav_path), "rb") as audio:
            channels = audio.getnchannels()
            sample_width = audio.getsampwidth()
            frame_count = audio.getnframes()
            frames = audio.readframes(frame_count)

        print("Channels:", channels)
        print("Sample width:", sample_width)
        print("Frame count:", frame_count)

        self.wav_path = wav_path