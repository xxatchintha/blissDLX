from PySide6.QtWidgets import QFrame


class WaveformWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumHeight(150)

        self.setStyleSheet("""
            background-color: #171717;
            border: 2px solid #555555;
            border-radius: 4px;
        """)