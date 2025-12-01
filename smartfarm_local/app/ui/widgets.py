from PyQt5.QtWidgets import QWidget, QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QFrame
from PyQt5.QtCore import Qt, pyqtSignal
import pyqtgraph as pg

class MetricCard(QFrame):
    def __init__(self, title: str, unit: str):
        super().__init__()
        self.setObjectName("MetricCard")
        self.title = QLabel(title)
        self.title.setStyleSheet("color:#5b5b5b; font-weight:600;")
        self.value = QLabel("-")
        self.value.setStyleSheet("font-size:22px; font-weight:800; color:#111;")
        self.unit = QLabel(unit)
        self.unit.setStyleSheet("color:#777; font-weight:600;")
        self.status = QLabel("Normal")
        self.status.setStyleSheet("color:#16a34a; font-weight:700; font-size:11px;")
        self.dot = QLabel("●")
        self.dot.setStyleSheet("color:#16a34a;")

        top = QHBoxLayout()
        top.addWidget(self.title)
        top.addStretch(1)

        valrow = QHBoxLayout()
        valrow.addWidget(self.value)
        valrow.addWidget(self.unit)
        valrow.addStretch(1)

        srow = QHBoxLayout()
        srow.addWidget(self.dot)
        srow.addWidget(self.status)
        srow.addStretch(1)

        # 미니 스파크라인
        self.spark = pg.PlotWidget()
        self.spark.setMaximumHeight(60)
        self.spark.setMinimumHeight(60)
        self.spark.setMouseEnabled(x=False, y=False)
        self.spark.hideAxis('left')
        self.spark.hideAxis('bottom')
        self.spark.setContentsMargins(0, 0, 0, 0)
        self.spark.setBackground(None)
        self.line = self.spark.plot([], [], pen=pg.mkPen(width=3))
        self.spark.setMenuEnabled(False)

        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addLayout(valrow)
        lay.addLayout(srow)
        lay.addWidget(self.spark)

        self.setStyleSheet("""
        QFrame#MetricCard{
          background:white;
          border:1px solid rgba(0,0,0,0.06);
          border-radius:16px;
          padding:10px;
        }""")

        self._series_x = []
        self._series_y = []

    def set_value(self, v: float, fmt: str = "{:.1f}"):
        self.value.setText(fmt.format(v))

    def set_status(self, level: str):
        # normal / warning / alert
        if level == "warning":
            c = "#f59e0b"
            t = "Warning"
        elif level == "alert":
            c = "#ef4444"
            t = "Alert"
        else:
            c = "#16a34a"
            t = "Normal"
        self.dot.setStyleSheet(f"color:{c};")
        self.status.setStyleSheet(f"color:{c}; font-weight:700; font-size:11px;")
        self.status.setText(t)
        self.line.setPen(pg.mkPen(color=c, width=3))

    def push_point(self, x: float, y: float, maxlen: int = 40):
        self._series_x.append(x)
        self._series_y.append(y)
        if len(self._series_x) > maxlen:
            self._series_x = self._series_x[-maxlen:]
            self._series_y = self._series_y[-maxlen:]
        self.line.setData(self._series_x, self._series_y)

class ActuatorToggle(QFrame):
    toggled = pyqtSignal(str, bool)

    def __init__(self, key: str, title: str):
        super().__init__()
        self.key = key
        self.title = QLabel(title)
        self.title.setStyleSheet("font-weight:700;")
        self.state = QLabel("OFF")
        self.state.setStyleSheet("color:#ef4444; font-weight:800;")
        self.btn = QPushButton("켜기")
        self.btn.clicked.connect(self._click)

        row = QHBoxLayout(self)
        row.addWidget(self.title)
        row.addStretch(1)
        row.addWidget(self.state)
        row.addWidget(self.btn)

        self.setStyleSheet("""
        QFrame{
          background:white;
          border:1px solid rgba(0,0,0,0.06);
          border-radius:16px;
          padding:8px;
        }""")

    def _click(self):
        next_on = (self.state.text() == "OFF")
        self.toggled.emit(self.key, next_on)

    def set_on(self, on: bool):
        self.state.setText("ON" if on else "OFF")
        self.state.setStyleSheet(("color:#16a34a;" if on else "color:#ef4444;") + " font-weight:800;")
        self.btn.setText("끄기" if on else "켜기")
