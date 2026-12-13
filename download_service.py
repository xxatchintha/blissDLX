from PySide6.QtCore import QObject, Signal, Slot
from downloader import download_audio
class DownloadWorker(QObject):
    finished = Signal(str, str)
    failed = Signal(str)

    def __init__(self, url, output_directory):
        super().__init__()
        self.url = url
        self.output_directory = output_directory