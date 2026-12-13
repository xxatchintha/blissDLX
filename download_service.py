from PySide6.QtCore import QObject, Signal, Slot
from downloader import download_audio

class DownloadWorker(QObject):
    finished = Signal(str, str)
    failed = Signal(str)

    def __init__(self, url, output_directory):
        super().__init__()
        self.url = url
        self.output_directory = output_directory
    @Slot()
    def run(self):
        try:
            wav_path, title = download_audio(
                self.url,
                self.output_directory
            )
            self.finished.emit(str(wav_path), title)

        except Exception as error:
            self.failed.emit(str(error))