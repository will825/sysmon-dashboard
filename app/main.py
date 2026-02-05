import asyncio
import time
import logging
import platform
import socket
import subprocess
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from .logging_config import setup_logging
from .config import COLLECT_INTERVAL_SEC
from .collector import get_metrics
from .db import init_db, insert_metrics, fetch_history, db_ok, latest_ts

log = logging.getLogger("sysmon")

app = FastAPI(title="SysMon Dashboard", version="1.0.0")

# Serve the web dashboard
app.mount("/static", StaticFiles(directory="web"), name="static")

@app.on_event("startup")
async def startup_event():
    setup_logging()
    init_db()
    app.state.collector_paused = False
    log.info("SysMon starting up. Initializing database and starting collector task...")
    asyncio.create_task(collector_loop())
def get_uptime_seconds() -> int | None:
    # Linux: /proc/uptime is the simplest and most reliable
    try:
        with open("/proc/uptime", "r") as f:
            return int(float(f.read().split()[0]))
    except Exception:
        return None

def get_os_pretty_name() -> str | None:
    # Tries /etc/os-release PRETTY_NAME, falls back to platform
    try:
        with open("/etc/os-release", "r") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except Exception:
        pass
    return None

async def collector_loop():
    prev_net = None
    while True:
        if getattr(app.state, "collector_paused", False):
            await asyncio.sleep(COLLECT_INTERVAL_SEC)
            continue

        try:
            m = get_metrics(prev_net=prev_net)
            prev_net = {"ts": m["ts"], "in": m["net_bytes_in"], "out": m["net_bytes_out"]}

            insert_metrics(m)

            # Optional alerts (safe if temp is None)
            from .config import CPU_TEMP_WARN_C, DISK_WARN_PERCENT, MEM_WARN_PERCENT

            if m["cpu_temp_c"] is not None and m["cpu_temp_c"] >= CPU_TEMP_WARN_C:
                log.warning("ALERT: CPU temperature high: %.1fC", m["cpu_temp_c"])

            if m["disk_percent"] >= DISK_WARN_PERCENT:
                log.warning("ALERT: Disk usage high: %.1f%%", m["disk_percent"])

            if m["mem_percent"] >= MEM_WARN_PERCENT:
                log.warning("ALERT: Memory usage high: %.1f%%", m["mem_percent"])

            log.info(
                "metrics | cpu=%.1f%% mem=%.1f%% disk=%.1f%% temp=%s",
                m["cpu_percent"], m["mem_percent"], m["disk_percent"],
                f"{m['cpu_temp_c']:.1f}C" if m["cpu_temp_c"] is not None else "n/a"
            )

        except Exception as e:
            log.exception("Collector error: %s", e)

        await asyncio.sleep(COLLECT_INTERVAL_SEC)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/system")
def system_info():
    hostname = socket.gethostname()
    os_name = get_os_pretty_name() or platform.platform()
    kernel = platform.release()
    py_version = platform.python_version()
    uptime = get_uptime_seconds()

    return {
        "hostname": hostname,
        "os": os_name,
        "kernel": kernel,
        "python": py_version,
        "uptime_sec": uptime,
    }


@app.get("/api/ready")
def ready():
    ok = db_ok()
    last = latest_ts()
    return {
        "ready": bool(ok),
        "db_ok": bool(ok),
        "latest_ts": last
    }

@app.get("/api/collector/state")
def collector_state():
    return {"paused": bool(getattr(app.state, "collector_paused", False))}

@app.post("/api/collector/pause")
def collector_pause():
    app.state.collector_paused = True
    return {"paused": True}

@app.post("/api/collector/resume")
def collector_resume():
    app.state.collector_paused = False
    return {"paused": False}


@app.get("/api/status")
def status(stale_after_sec: int = 30):
    last = latest_ts()
    now = int(time.time())

    if last is None:
        return {
            "ok": False,
            "stale": True,
            "message": "no metrics collected yet",
            "latest_ts": None,
            "age_sec": None,
        }

    age = now - last
    stale = age > stale_after_sec

    return {
        "ok": True,
        "stale": stale,
        "latest_ts": last,
        "age_sec": age,
        "stale_after_sec": stale_after_sec,
    }


@app.get("/api/metrics/current")
def current_metrics():
    # simplest approach: return the most recent point from last 30 minutes
    hist = fetch_history(minutes=30)
    if not hist:
        return {"status": "no_data_yet"}
    return hist[-1]

@app.get("/api/metrics/history")
def metrics_history(minutes: int = 30):
    minutes = max(1, min(minutes, 24 * 60))  # clamp 1 min to 24h
    return {"minutes": minutes, "data": fetch_history(minutes=minutes)}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    with open("web/index.html", "r", encoding="utf-8") as f:
        return f.read()
