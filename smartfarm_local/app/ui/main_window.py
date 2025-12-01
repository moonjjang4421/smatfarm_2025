from datetime import datetime, timedelta
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout,
    QTabWidget, QPushButton, QComboBox, QCheckBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap

import pyqtgraph as pg
from app.ui.widgets import MetricCard, ActuatorToggle

class MainWindow(QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.c = controller
        self.setWindowTitle("SmartFarm Local Monitor")
        self.resize(420, 820)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self._build_dashboard()
        self._build_history()
        self._build_alerts()

        # 시계
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._tick_clock)
        self.clock_timer.start(1000)
        self._tick_clock()

        # 데이터 갱신 UI 업데이트는 controller가 푸시함

        self.setStyleSheet("""
        QMainWindow{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #f8fafc, stop:1 #ffffff); }
        QTabWidget::pane { border: 0; }
        """)

    # -------- Dashboard --------
    def _build_dashboard(self):
        w = QWidget()
        root = QVBoxLayout(w)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(14)

        # Top bar (메뉴/제목/설정)
        top = QHBoxLayout()
        self.btn_menu = QPushButton("≡")
        self.btn_menu.setFixedSize(40, 40)
        self.btn_menu.setStyleSheet("border-radius:20px; background:rgba(255,255,255,0.8); border:1px solid rgba(0,0,0,0.06);")

        title = QLabel("Live Monitor")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#6b7280; font-weight:700;")

        self.btn_settings = QPushButton("⚙")
        self.btn_settings.setFixedSize(40, 40)
        self.btn_settings.setStyleSheet("border-radius:20px; background:rgba(255,255,255,0.8); border:1px solid rgba(0,0,0,0.06);")

        top.addWidget(self.btn_menu)
        top.addStretch(1)
        top.addWidget(title)
        top.addStretch(1)
        top.addWidget(self.btn_settings)
        root.addLayout(top)

        # Camera preview (tablet 느낌은 간소화)
        self.cam_label = QLabel()
        self.cam_label.setFixedHeight(180)
        self.cam_label.setAlignment(Qt.AlignCenter)
        self.cam_label.setStyleSheet("background:#111827; border-radius:22px; border:1px solid rgba(0,0,0,0.08);")
        root.addWidget(self.cam_label)

        # Clock
        self.clock = QLabel("--:--:--")
        self.clock.setAlignment(Qt.AlignCenter)
        self.clock.setStyleSheet("font-size:44px; font-weight:900; color:#111827;")
        root.addWidget(self.clock)

        # 2x2 metric cards
        grid = QGridLayout()
        grid.setSpacing(12)

        self.card_temp = MetricCard("Temperature", "°C")
        self.card_hum = MetricCard("Humidity", "%")
        self.card_wlv = MetricCard("Water Level", "cm")
        self.card_ph = MetricCard("pH", "pH")  # 나중에 센서 추가 시 연결

        grid.addWidget(self.card_temp, 0, 0)
        grid.addWidget(self.card_hum, 0, 1)
        grid.addWidget(self.card_wlv, 1, 0)
        grid.addWidget(self.card_ph, 1, 1)

        root.addLayout(grid)

        # Actuators quick toggles
        self.t_pump = ActuatorToggle("pump", "Pump")
        self.t_led = ActuatorToggle("led", "LED")
        self.t_heater = ActuatorToggle("heater", "Heater")

        self.t_pump.toggled.connect(self.c.set_actuator)
        self.t_led.toggled.connect(self.c.set_actuator)
        self.t_heater.toggled.connect(self.c.set_actuator)

        root.addWidget(self.t_pump)
        root.addWidget(self.t_led)
        root.addWidget(self.t_heater)

        root.addStretch(1)
        self.tabs.addTab(w, "Dashboard")

    # -------- History (온도/습도 그래프 분리 + 조정 쉽게) --------
    def _build_history(self):
        w = QWidget()
        root = QVBoxLayout(w)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(10)

        ctrl = QHBoxLayout()
        self.range_combo = QComboBox()
        self.range_combo.addItems(["10분", "1시간", "6시간", "12시간", "1일", "7일"])
        self.range_combo.setCurrentText("1시간")
        self.range_combo.currentTextChanged.connect(self.c.refresh_history)

        self.btn_zoom_in = QPushButton("줌+")
        self.btn_zoom_out = QPushButton("줌-")
        self.btn_reset = QPushButton("리셋")
        self.chk_auto_y = QCheckBox("Y자동")
        self.chk_auto_y.setChecked(True)

        self.btn_zoom_in.clicked.connect(lambda: self._zoom_all(0.6))
        self.btn_zoom_out.clicked.connect(lambda: self._zoom_all(1.6))
        self.btn_reset.clicked.connect(self._reset_xrange)
        self.chk_auto_y.stateChanged.connect(self._auto_y)

        ctrl.addWidget(QLabel("범위"))
        ctrl.addWidget(self.range_combo)
        ctrl.addStretch(1)
        ctrl.addWidget(self.btn_zoom_in)
        ctrl.addWidget(self.btn_zoom_out)
        ctrl.addWidget(self.btn_reset)
        ctrl.addWidget(self.chk_auto_y)

        root.addLayout(ctrl)

        axis1 = pg.DateAxisItem(orientation="bottom")
        axis2 = pg.DateAxisItem(orientation="bottom")
        axis3 = pg.DateAxisItem(orientation="bottom")

        self.plot_temp = pg.PlotWidget(axisItems={"bottom": axis1})
        self.plot_hum = pg.PlotWidget(axisItems={"bottom": axis2})
        self.plot_wlv = pg.PlotWidget(axisItems={"bottom": axis3})

        for p in [self.plot_temp, self.plot_hum, self.plot_wlv]:
            p.showGrid(x=True, y=True, alpha=0.2)

        self.plot_temp.setLabel("left", "Temperature (°C)")
        self.plot_hum.setLabel("left", "Humidity (%)")
        self.plot_wlv.setLabel("left", "Water Level (cm)")

        self.plot_hum.setXLink(self.plot_temp)
        self.plot_wlv.setXLink(self.plot_temp)

        self.line_temp = self.plot_temp.plot([], [], pen=pg.mkPen(width=3))
        self.line_hum = self.plot_hum.plot([], [], pen=pg.mkPen(width=3))
        self.line_wlv = self.plot_wlv.plot([], [], pen=pg.mkPen(width=3))

        root.addWidget(self.plot_temp, 1)
        root.addWidget(self.plot_hum, 1)
        root.addWidget(self.plot_wlv, 1)

        self.tabs.addTab(w, "History")

    def _reset_xrange(self):
        self.c.refresh_history()

    def _auto_y(self, _):
        en = self.chk_auto_y.isChecked()
        for p in [self.plot_temp, self.plot_hum, self.plot_wlv]:
            p.enableAutoRange(axis="y", enable=en)

    def _zoom_all(self, factor: float):
        xmin, xmax = self.plot_temp.getViewBox().viewRange()[0]
        cx = (xmin + xmax) / 2.0
        half = (xmax - xmin) / 2.0 * factor
        new_min, new_max = cx - half, cx + half
        for p in [self.plot_temp, self.plot_hum, self.plot_wlv]:
            p.setXRange(new_min, new_max, padding=0.0)

    # -------- Alerts --------
    def _build_alerts(self):
        w = QWidget()
        root = QVBoxLayout(w)
        root.setContentsMargins(14, 14, 14, 14)
        self.alert_label = QLabel("알림 탭(임계치 규칙/로그 연결 예정)")
        self.alert_label.setStyleSheet("color:#6b7280; font-weight:700;")
        root.addWidget(self.alert_label)
        root.addStretch(1)
        self.tabs.addTab(w, "Alerts")

    # -------- UI update hooks (controller가 호출) --------
    def set_camera_frame(self, qimg):
        pix = QPixmap.fromImage(qimg).scaled(
            self.cam_label.width(), self.cam_label.height(),
            Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
        )
        self.cam_label.setPixmap(pix)

    def set_dashboard(self, sample, act_state, ph_value=None):
        # 값
        self.card_temp.set_value(sample.temperature, "{:.1f}")
        self.card_hum.set_value(sample.humidity, "{:.1f}")
        self.card_wlv.set_value(sample.water_level, "{:.1f}")
        self.card_ph.set_value(ph_value if ph_value is not None else 6.8, "{:.1f}")

        # 상태(예시 규칙)
        self.card_temp.set_status("warning" if sample.temperature < self.c.cfg.min_temp else "normal")
        self.card_hum.set_status("normal")
        self.card_wlv.set_status("alert" if sample.water_level < 20 else "normal")
        self.card_ph.set_status("alert" if (ph_value is not None and (ph_value < 5.5 or ph_value > 7.5)) else "normal")

        # 미니 스파크라인(시간 대신 카운터 x)
        x = self.c.spark_x
        self.card_temp.push_point(x, sample.temperature)
        self.card_hum.push_point(x, sample.humidity)
        self.card_wlv.push_point(x, sample.water_level)
        self.card_ph.push_point(x, ph_value if ph_value is not None else 6.8)

        # 액추에이터 표시
        self.t_pump.set_on(act_state.pump)
        self.t_led.set_on(act_state.led)
        self.t_heater.set_on(act_state.heater)

    def set_history_series(self, xs, temps, hums, wlv):
        self.line_temp.setData(xs, temps)
        self.line_hum.setData(xs, hums)
        self.line_wlv.setData(xs, wlv)

    def _tick_clock(self):
        self.clock.setText(datetime.now().strftime("%H:%M:%S"))
