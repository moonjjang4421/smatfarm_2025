import os
from datetime import datetime, timedelta
import requests

from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QImage

class CameraPoller(QThread):
    frame = pyqtSignal(QImage)
    status = pyqtSignal(str)
    saved = pyqtSignal(str)

    def __init__(self, url: str, poll_ms: int, save_enabled: bool, save_minutes: int, save_dir: str):
        super().__init__()
        self.url = url
        self.poll_ms = poll_ms
        self.save_enabled = save_enabled
        self.save_minutes = save_minutes
        self.save_dir = save_dir

        self._running = True
        self._session = requests.Session()
        self._last_save = None
        self._last_img = None

        os.makedirs(self.save_dir, exist_ok=True)

    def stop(self):
        self._running = False

    def run(self):
        self.status.emit("카메라: 연결 시도 중")
        while self._running:
            try:
                r = self._session.get(self.url, timeout=2)
                r.raise_for_status()
                img = QImage.fromData(r.content)
                if img.isNull():
                    self.status.emit("카메라: 이미지 디코딩 실패")
                else:
                    self._last_img = img
                    self.frame.emit(img)
                    self.status.emit("카메라: 수신 중")
                    self._maybe_save()
            except Exception as e:
                self.status.emit(f"카메라: 오류 - {e.__class__.__name__}")
            self.msleep(max(50, int(self.poll_ms)))

    def _maybe_save(self):
        if not self.save_enabled or self._last_img is None:
            return
        now = datetime.now()
        if self._last_save is None or (now - self._last_save) >= timedelta(minutes=int(self.save_minutes)):
            fname = now.strftime("%Y%m%d_%H%M%S") + ".jpg"
            path = os.path.join(self.save_dir, fname)
            self._last_img.save(path, "JPG")
            self._last_save = now
            self.saved.emit(path)
