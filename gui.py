from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
import sys

class MainWindow(QMainWindow):
    def __init__(self):
            super().__init__()
            self.setWindowTitle("blissDLX - Ready")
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