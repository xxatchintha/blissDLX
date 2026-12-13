from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
from PySide6.QtCore import Qt
import sys

class MainWindow(QMainWindow):
    def __init__(self):
            super().__init__()
            self.setWindowTitle("blissDLX - Ready")
            self.resize(700, 500)
            self.setMinimumSize(500,350)
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
            layout = QVBoxLayout()
            layout.addWidget(QPushButton("Detect on TuneBat"))
            layout.addWidget(QPushButton("Lookup on TuneBat"))
            container = QWidget()
            container.setLayout(layout)
            self.setCentralWidget(container)

app = QApplication([])
window = MainWindow()
window.show()
app.exec()