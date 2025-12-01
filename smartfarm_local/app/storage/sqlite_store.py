import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
from app.models import SensorSample, ActuatorState

class SQLiteStore:
    def __init__(self, path: str):
        self.path = path
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _init_db(self):
        with self._connect() as con:
            cur = con.cursor()
            cur.execute("""
            CREATE TABLE IF NOT EXISTS sensor_log(
                ts TEXT PRIMARY KEY,
                temperature REAL,
                humidity REAL,
                water_level REAL
            )
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS actuator_log(
                ts TEXT PRIMARY KEY,
                pump INTEGER,
                led INTEGER,
                heater INTEGER
            )
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS image_log(
                ts TEXT PRIMARY KEY,
                path TEXT
            )
            """)
            con.commit()

    def insert_sensor(self, s: SensorSample):
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO sensor_log VALUES(?,?,?,?)",
                (s.ts.isoformat(), s.temperature, s.humidity, s.water_level)
            )
            con.commit()

    def insert_actuator(self, ts: datetime, a: ActuatorState):
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO actuator_log VALUES(?,?,?,?)",
                (ts.isoformat(), int(a.pump), int(a.led), int(a.heater))
            )
            con.commit()

    def insert_image(self, ts: datetime, path: str):
        with self._connect() as con:
            con.execute(
                "INSERT OR REPLACE INTO image_log VALUES(?,?)",
                (ts.isoformat(), path)
            )
            con.commit()

    def fetch_sensors(self, start: datetime, end: datetime, limit: int = 5000) -> List[Tuple]:
        with self._connect() as con:
            cur = con.cursor()
            cur.execute(
                "SELECT ts, temperature, humidity, water_level FROM sensor_log WHERE ts BETWEEN ? AND ? ORDER BY ts ASC LIMIT ?",
                (start.isoformat(), end.isoformat(), limit)
            )
            return cur.fetchall()
