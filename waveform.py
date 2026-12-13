from PySide6.QtWidgets import QFrame
import wave
import numpy as np
from pathlib import Path
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtCore import Qt, QMimeData, QUrl
from PySide6.QtGui import QDrag
from PySide6.QtWidgets import QApplication

class WaveformWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.wav_path = None
        self.peaks = None

        self.setMinimumHeight(150)

        self.setStyleSheet("""
            background-color: #171717;
            border: 2px solid #555555;
            border-radius: 4px;
        """)
        self.drag_start_position = None

    def load_audio(self, wav_path):
        wav_path = Path(wav_path).resolve()

        with wave.open(str(wav_path), "rb") as audio:
            channels = audio.getnchannels()
            sample_width = audio.getsampwidth()
            frame_count = audio.getnframes()
            frames = audio.readframes(frame_count)
        samples = np.frombuffer(frames, dtype="<i2")
        samples = samples.astype(np.float32) / 32768.0

        samples = samples.reshape(-1, channels)
        samples = np.max(np.abs(samples), axis=1)
        chunks = np.array_split(samples, min(1000, len(samples)))

        self.peaks = np.array([
            np.max(chunk) for chunk in chunks
        ])

        self.wav_path = wav_path
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setToolTip("Drag this waveform into your DAW")
        self.update()

        print("Channels:", channels)
        print("Sample width:", sample_width)
        print("Frame count:", frame_count)

        self.wav_path = wav_path

    def paintEvent(self, event):
        super().paintEvent(event)

        if self.peaks is None:
            return

        painter = QPainter(self)
        painter.setPen(QPen(QColor("#B5A5E8"), 1))

        width = self.width() - 20
        height = self.height() - 20
        centre = self.height() / 2

        for i, peak in enumerate(self.peaks):
            x = 10 + (i / len(self.peaks)) * width
            amplitude = peak * height / 2

            painter.drawLine(
                int(x),
                int(centre - amplitude),
                int(x),
                int(centre + amplitude)
            )

        painter.end()
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.wav_path is not None:
                self.drag_start_position = event.position().toPoint()

        super().mousePressEvent(event)
    def mouseMoveEvent(self, event):
        if self.drag_start_position is None:
            return

        if not (event.buttons() & Qt.MouseButton.LeftButton):
            return

        distance = (
            event.position().toPoint() - self.drag_start_position
        ).manhattanLength()

        if distance < QApplication.startDragDistance():
            return

        if self.wav_path is None or not self.wav_path.is_file():
            return

        mime_data = QMimeData()
        mime_data.setUrls([
            QUrl.fromLocalFile(str(self.wav_path.resolve()))
        ])

        drag = QDrag(self)
        drag.setMimeData(mime_data)

        self.drag_start_position = None

        drag.exec(Qt.DropAction.CopyAction)
    def mouseReleaseEvent(self, event):
        self.drag_start_position = None
        super().mouseReleaseEvent(event)