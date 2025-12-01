from datetime import datetime, timedelta
from dataclasses import dataclass
import random

from app.models import SensorSample, ActuatorState
from app.config import AppConfig

class HardwareService:
    """
    구현 교체 포인트:
    - 지금은 더미 데이터
    - 실제로는 SmartFarmDevice.measure_* / GPIO / MQTT 구독 값으로 대체
    """

    def __init__(self, cfg: AppConfig):
        self.cfg = cfg
        self.act = ActuatorState()
        self._t = 22.0
        self._h = 55.0
        self._w = 78.0  # cm 가정

    def read_sensors(self) -> SensorSample:
        # 더미: 약간 변동 + 히터/펌프 영향
        self._t += random.uniform(-0.15, 0.15) + (0.08 if self.act.heater else -0.03)
        self._h += random.uniform(-0.5, 0.5)
        self._w += random.uniform(-0.05, 0.05) + (-0.12 if self.act.pump else 0.04)

        self._t = max(5.0, min(40.0, self._t))
        self._h = max(10.0, min(95.0, self._h))
        self._w = max(0.0, min(200.0, self._w))

        return SensorSample(datetime.now(), self._t, self._h, self._w)

    def set_actuator(self, name: str, on: bool):
        if name == "pump":
            self.act.pump = on
        elif name == "led":
            self.act.led = on
        elif name == "heater":
            self.act.heater = on
        else:
            raise ValueError("unknown actuator")

    def apply_auto_control(self, sample: SensorSample):
        # 히터: 히스테리시스
        if sample.temperature < self.cfg.min_temp and not self.act.heater:
            self.act.heater = True
        elif sample.temperature > (self.cfg.min_temp + 2) and self.act.heater:
            self.act.heater = False

        # LED: 스케줄
        now = datetime.now().time()
        on_t, off_t = self.cfg.led_on, self.cfg.led_off
        if on_t < off_t:
            should_on = (on_t <= now < off_t)
        elif on_t > off_t:
            should_on = (now < off_t) or (now >= on_t)
        else:
            should_on = False
        self.act.led = should_on
