from dataclasses import dataclass
from datetime import time

@dataclass
class AppConfig:
    # 센서 폴링/화면 갱신
    sensor_poll_ms: int = 2000

    # ESP32-CAM 스냅샷 URL (예시: http://<ip>/capture)
    camera_snapshot_url: str = "http://192.168.0.50/capture"
    camera_poll_ms: int = 300

    # 자동 저장(카메라)
    camera_save_enabled: bool = True
    camera_save_minutes: int = 10
    camera_save_dir: str = "./captured_images"

    # 사용자 제어 파라미터
    min_temp: float = 18.0
    led_on: time = time(5, 0)
    led_off: time = time(19, 0)

    # DB
    sqlite_path: str = "./smartfarm.db"
