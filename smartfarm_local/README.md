# SmartFarm Local App (Raspberry Pi)

## 설치
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## 실행
python -m app.main

## 교체 포인트
- app/services/hardware_service.py
  - 더미 -> 실제 GPIO/SmartFarmDevice/MQTT 연동으로 교체
- app/services/camera_service.py
  - ESP32-CAM /capture 스냅샷을 주기적으로 받아 표시/저장
- app/storage/sqlite_store.py
  - 센서/상태/이미지 경로 저장(SQLite)
