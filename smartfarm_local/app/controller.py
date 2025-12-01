import os
from datetime import datetime, timedelta

from app.config import AppConfig
from app.utils.log import setup_logger
from app.storage.sqlite_store import SQLiteStore
from app.services.hardware_service import HardwareService
from app.services.camera_service import CameraPoller

class Controller:
    def __init__(self, cfg: AppConfig, window):
        self.cfg = cfg
        self.log = setup_logger()
        self.win = window

        os.makedirs(self.cfg.camera_save_dir, exist_ok=True)

        self.store = SQLiteStore(self.cfg.sqlite_path)
        self.hw = HardwareService(cfg)

        self.spark_x = 0

        self.camera = None

    # ---- camera ----
    def start_camera(self):
        if self.camera is not None and self.camera.isRunning():
            return
        self.camera = CameraPoller(
            url=self.cfg.camera_snapshot_url,
            poll_ms=self.cfg.camera_poll_ms,
            save_enabled=self.cfg.camera_save_enabled,
            save_minutes=self.cfg.camera_save_minutes,
            save_dir=self.cfg.camera_save_dir
        )
        self.camera.frame.connect(self.win.set_camera_frame)
        self.camera.status.connect(lambda s: self.log.info(s))
        self.camera.saved.connect(self._on_image_saved)
        self.camera.start()

    def stop_camera(self):
        if self.camera:
            self.camera.stop()
            self.camera.wait(1000)
            self.camera = None

    def _on_image_saved(self, path: str):
        self.store.insert_image(datetime.now(), path)
        self.log.info(f"image saved: {path}")

    # ---- sensor tick ----
    def tick(self):
        sample = self.hw.read_sensors()

        # 자동 제어(원하면 토글로 분리 가능)
        self.hw.apply_auto_control(sample)

        # DB 저장
        self.store.insert_sensor(sample)
        self.store.insert_actuator(sample.ts, self.hw.act)

        # UI 업데이트
        self.spark_x += 1
        self.win.set_dashboard(sample, self.hw.act, ph_value=6.8)

    def set_actuator(self, key: str, on: bool):
        self.hw.set_actuator(key, on)
        # 즉시 UI 반영(센서 tick 전)
        latest = self.hw.read_sensors()
        self.win.set_dashboard(latest, self.hw.act, ph_value=6.8)

    # ---- history ----
    def _range_to_delta(self, text: str):
        if text == "10분": return timedelta(minutes=10)
        if text == "1시간": return timedelta(hours=1)
        if text == "6시간": return timedelta(hours=6)
        if text == "12시간": return timedelta(hours=12)
        if text == "1일": return timedelta(days=1)
        return timedelta(days=7)

    def refresh_history(self):
        now = datetime.now()
        span = self._range_to_delta(self.win.range_combo.currentText())
        start = now - span
        rows = self.store.fetch_sensors(start, now, limit=5000)

        xs, temps, hums, wlv = [], [], [], []
        for ts, t, h, w in rows:
            dt = datetime.fromisoformat(ts)
            xs.append(dt.timestamp())
            temps.append(t)
            hums.append(h)
            wlv.append(w)

        if xs:
            self.win.set_history_series(xs, temps, hums, wlv)
            # X 범위 리셋(조정 쉽게)
            self.win.plot_temp.setXRange(xs[0], xs[-1], padding=0.01)
