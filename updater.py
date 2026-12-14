import subprocess
import sys
import time

from PySide6.QtCore import QThread, Signal
from paths import YTDLP_PATH, DATA_DIR


UPDATE_INTERVAL = 86400
UPDATE_FILE = DATA_DIR / "last_update.txt"


def should_update():
    try:
        last_update = float(UPDATE_FILE.read_text())
        return time.time() - last_update >= UPDATE_INTERVAL

    except (OSError, ValueError):
        return True


class UpdateWorker(QThread):
    completed = Signal(bool, str)

    def run(self):
        try:
            result = subprocess.run(
                [
                    str(YTDLP_PATH),
                    "--ignore-config",
                    "-U"
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=60,
                creationflags=(
                    subprocess.CREATE_NO_WINDOW
                    if sys.platform == "win32"
                    else 0
                )
            )

            if result.returncode == 0:
                UPDATE_FILE.write_text(str(time.time()))
                self.completed.emit(True, result.stdout.strip())
            else:
                self.completed.emit(False, result.stderr.strip())

        except Exception as error:
            self.completed.emit(False, str(error))