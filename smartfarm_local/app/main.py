import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer

from app.config import AppConfig
from app.ui.main_window import MainWindow
from app.controller import Controller

def main():
    app = QApplication(sys.argv)

    cfg = AppConfig()
    win = MainWindow(controller=None)
    ctrl = Controller(cfg, win)
    win.c = ctrl  # 윈도우가 controller 참조

    # 카메라 시작
    ctrl.start_camera()

    # 센서 폴링 타이머
    timer = QTimer()
    timer.timeout.connect(ctrl.tick)
    timer.start(cfg.sensor_poll_ms)

    # 최초 표시용
    ctrl.tick()
    ctrl.refresh_history()

    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
