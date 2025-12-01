from dataclasses import dataclass
from datetime import datetime

@dataclass
class SensorSample:
    ts: datetime
    temperature: float
    humidity: float
    water_level: float

@dataclass
class ActuatorState:
    pump: bool = False
    led: bool = False
    heater: bool = False

@dataclass
class AlertItem:
    ts: datetime
    level: str   # "normal" | "warning" | "alert"
    message: str
