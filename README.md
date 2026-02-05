# SysMon Dashboard

A Raspberry Pi–hosted system monitoring service built with Python and FastAPI.
Collects, stores, and visualizes real-time system metrics via a web dashboard.

## Features
- CPU, memory, disk, temperature, and network monitoring
- Time-series data storage using SQLite
- REST API built with FastAPI
- Live dashboard with Chart.js
- Configurable alert thresholds and structured logging
- Runs as a systemd service on Linux
- Accessible via mDNS (`bread.local`)

## Tech Stack
- Python
- FastAPI
- SQLite
- psutil
- Chart.js
- Linux (systemd)
- Raspberry Pi

## Dashboard
![Dashboard](screenshot-dashboard.png)

## Run Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001
