from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from waveform import WaveformWidget
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QLineEdit
from PySide6.QtWidgets import QFileDialog
from pathlib import Path
from PySide6.QtCore import QSettings
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl
from PySide6.QtCore import QThread, Slot
from download_service import DownloadWorker
from urllib.parse import quote
from updater import UpdateWorker, should_update
from paths import LOGO_PATH, DOWNLOADS_DIR
import sys
if sys.platform == "darwin":
    from mac_tools import locate_ffmpeg, get_ffmpeg_path, setup_ytdlp
    from PySide6.QtWidgets import QMessageBox
    from PySide6.QtCore import QTimer

class MainWindow(QMainWindow):
    def __init__(self):
            super().__init__()
            self.thread = None
            self.worker = None
            self.update_thread = None
            self.current_title = None
            self.current_wav = None
            self.setWindowTitle("blissDLX - Ready")
            self.resize(500, 500)
            self.setMinimumSize(500,350)
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
            layout = QVBoxLayout()
            layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            layout.setContentsMargins(10, 0, 10, 10)
            layout.setSpacing(5)
            logo = QLabel()
            pixmap = QPixmap(str(LOGO_PATH))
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
            self.detect_button.clicked.connect(self.open_analyzer)
            self.lookup_button.clicked.connect(self.open_lookup)

            tunebat_layout.addWidget(self.detect_button)
            tunebat_layout.addWidget(self.lookup_button)

            layout.addLayout(tunebat_layout)
            self.url_input = QLineEdit()
            self.url_input.setPlaceholderText("Enter YouTube URL...")
            self.url_input.setMinimumHeight(35)
            layout.addWidget(self.url_input)

            self.download_button = QPushButton("Download WAV")
            self.download_button.setMinimumHeight(35)
            self.download_button.clicked.connect(self.start_download)
            layout.addWidget(self.download_button)
            self.settings = QSettings("blissDLX", "blissDLX")
            if sys.platform == "darwin":
                tools_menu = self.menuBar().addMenu("Tools")
                ffmpeg_action = tools_menu.addAction("Locate FFmpeg...")
                ffmpeg_action.triggered.connect(
                    lambda: locate_ffmpeg(self, self.settings)
                )
                QTimer.singleShot(0, self.check_ffmpeg)

            default_folder = DOWNLOADS_DIR
            self.output_folder = Path(self.settings.value("output_folder", str(default_folder)))

            folder_layout = QHBoxLayout()

            self.folder_input = QLineEdit(str(self.output_folder))
            self.folder_input.setReadOnly(True)
            self.folder_input.setMinimumHeight(35)
            self.folder_button = QPushButton("Browse...")
            self.folder_button.setMinimumHeight(35)

            folder_layout.addWidget(self.folder_input, 1)
            folder_layout.addWidget(self.folder_button)
            self.folder_button.clicked.connect(self.select_folder)

            layout.addLayout(folder_layout)
            container = QWidget()
            container.setLayout(layout)
            self.setCentralWidget(container)
            self.status_label = QLabel("Ready")
            self.statusBar().addWidget(self.status_label)
            self.check_for_updates()
    def check_ffmpeg(self):
        if get_ffmpeg_path(self.settings) is not None:
            return

        popup = QMessageBox(self)
        popup.setWindowTitle("FFmpeg Required")
        popup.setText("blissDLX requires FFmpeg to convert audio.")
        popup.setInformativeText(
            "Please locate your FFmpeg executable or view "
            "installation instructions."
        )

        locate_button = popup.addButton(
            "Locate Executable",
            QMessageBox.ButtonRole.AcceptRole
        )

        install_button = popup.addButton(
            "How to Install",
            QMessageBox.ButtonRole.ActionRole
        )

        popup.addButton(QMessageBox.StandardButton.Cancel)
        popup.exec()

        if popup.clickedButton() == locate_button:
            locate_ffmpeg(self, self.settings)

        elif popup.clickedButton() == install_button:
            QMessageBox.information(
                self,
                "Installing FFmpeg",
                "If you have Homebrew installed, run:\n\n"
                "brew install ffmpeg\n\n"
                "Then select Tools → Locate FFmpeg.\n\n"
                "Aditonally check the github repo for instructions\n"
            )
    def check_for_updates(self):
        if self.thread is not None:
            return

        if self.update_thread is not None:
            return

        if not should_update():
            return

        self.download_button.setEnabled(False)
        self.status_label.setText("Checking for updates...")

        self.update_thread = UpdateWorker()
        self.update_thread.completed.connect(self.update_finished)
        self.update_thread.finished.connect(self.update_cleanup)
        self.update_thread.start()


    @Slot(bool, str)
    def update_finished(self, success, message):
        print(message)

        if not success:
            self.statusBar().showMessage(
                "Update check failed. Using existing downloader.",
                5000
            )


    @Slot()
    def update_cleanup(self):
        self.update_thread.deleteLater()
        self.update_thread = None

        self.download_button.setEnabled(True)
        self.status_label.setText("Ready")
    def start_download(self):
        url = self.url_input.text().strip()

        if not url:
            self.statusBar().showMessage("Enter a YouTube URL!", 3000)
            return

        if self.thread is not None or self.update_thread is not None:
            return

        self.thread = QThread()
        self.worker = DownloadWorker(url, self.output_folder)

        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)

        self.worker.finished.connect(self.download_finished)
        self.worker.failed.connect(self.download_failed)

        self.worker.finished.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)

        self.thread.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.download_cleanup)
        self.download_button.setEnabled(False)
        self.status_label.setText("Downloading...")
        self.setWindowTitle("blissDLX - Downloading")

        self.thread.start()
    def clean_title(self, title):
        title = title.replace(" - ", " ")
        return title
    def open_analyzer(self):
        QDesktopServices.openUrl(
            QUrl("https://tunebat.com/Analyzer")
        )

    def open_lookup(self):
        if self.current_title:
            clean_title = self.clean_title(self.current_title)
            query = quote(clean_title, safe="")
            url = f"https://tunebat.com/Search?q={query}"
            QDesktopServices.openUrl(QUrl(url))
        else:
            self.statusBar().showMessage("Download a song first!", 3000)
    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Download Directory",
            str(self.output_folder)
        )
        if folder:
            self.output_folder = Path(folder)
            self.folder_input.setText(str(self.output_folder))
            self.settings.setValue("output_folder", str(self.output_folder))
    @Slot(str, str)
    def download_finished(self, wav_path, title):
        self.current_title = title
        self.current_wav = Path(wav_path)

        self.waveform.load_audio(self.current_wav)

        self.statusBar().showMessage("Download complete!", 3000)
    @Slot(str)
    def download_failed(self, error):
        self.statusBar().showMessage(f"Download failed: {error}", 5000)
    @Slot()
    def download_cleanup(self):
        self.worker = None
        self.thread = None

        self.download_button.setEnabled(True)
        self.status_label.setText("Ready")
        self.setWindowTitle("blissDLX - Ready")
    def closeEvent(self, event):
        if self.thread is not None or self.update_thread is not None:
            self.statusBar().showMessage(
                "Please wait for the current operation to finish!", 3000
            )
            event.ignore()
        else:
            event.accept()
    
app = QApplication([])

if sys.platform == "darwin":
    try:
        setup_ytdlp()
    except OSError as error:
        QMessageBox.critical(
            None,
            "blissDLX - Startup Error",
            f"Failed to set up yt-dlp:\n{error}"
        )
        sys.exit(1)

window = MainWindow()
window.show()
app.exec()