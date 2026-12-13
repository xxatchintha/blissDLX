from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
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
            layout.addWidget(QPushButton("Detect on TuneBat"))
            layout.addWidget(QPushButton("Lookup on TuneBat"))
            container = QWidget()
            container.setLayout(layout)
            self.setCentralWidget(container)

app = QApplication([])
window = MainWindow()
window.show()
app.exec()