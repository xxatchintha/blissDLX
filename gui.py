from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from waveform import WaveformWidget
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QLineEdit
import sys

class MainWindow(QMainWindow):
    def __init__(self):
            super().__init__()
            self.setWindowTitle("blissDLX - Ready")
            self.resize(700, 500)
            self.setMinimumSize(500,350)
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
            layout = QVBoxLayout()
            layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            layout.setContentsMargins(10, 0, 10, 10)
            layout.setSpacing(5)
            logo = QLabel()
            pixmap = QPixmap("assets/logo.png")
            logo.setPixmap(pixmap.scaled(
                350, 100,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
            logo.setAlignment(
                Qt.AlignmentFlag.AlignHCenter |
                Qt.AlignmentFlag.AlignTop
            )
            logo.setFixedHeight(logo.pixmap().height())
            layout.addWidget(logo)
            self.waveform = WaveformWidget()
            layout.addWidget(self.waveform)
            tunebat_layout = QHBoxLayout()

            self.detect_button = QPushButton("Detect on TuneBat")
            self.lookup_button = QPushButton("Lookup on TuneBat")
            self.detect_button.setMinimumHeight(35)
            self.lookup_button.setMinimumHeight(35)

            tunebat_layout.addWidget(self.detect_button)
            tunebat_layout.addWidget(self.lookup_button)

            layout.addLayout(tunebat_layout)
            self.url_input = QLineEdit()
            self.url_input.setPlaceholderText("Enter YouTube URL...")
            self.url_input.setMinimumHeight(35)
            layout.addWidget(self.url_input)
            container = QWidget()
            container.setLayout(layout)
            self.setCentralWidget(container)
            self.download_button = QPushButton("Download WAV")
            self.download_button.setMinimumHeight(35)
            layout.addWidget(self.download_button)

app = QApplication([])
window = MainWindow()
window.show()
app.exec()