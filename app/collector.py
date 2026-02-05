import psutil
import time
from typing import Dict, Any

def _cpu_temp_c() -> float | None:
    """
    Returns CPU temperature in Celsius if available (common on Raspberry Pi),
    otherwise None.
    """
    try:
        temps = psutil.sensors_temperatures()
        if not temps:
            return None

        # On many Pi systems this key exists:
        for key in ("cpu_thermal", "coretemp", "soc_thermal"):
            if key in temps and temps[key]:
                return float(temps[key][0].current)

        # Fallback: grab first available sensor
        first_key = next(iter(temps))
        if temps[first_key]:
            return float(temps[first_key][0].current)

    except Exception:
        return None

    return None

def get_metrics(prev_net: Dict[str, int] | None = None) -> Dict[str, Any]:
    """
    Collect a snapshot of system metrics.
    If prev_net is provided, we also compute per-second network rates.
    """
    ts = int(time.time())

    cpu_percent = psutil.cpu_percent(interval=0.1)
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    net = psutil.net_io_counters()
    net_in = int(net.bytes_recv)
    net_out = int(net.bytes_sent)

    net_in_per_sec = None
    net_out_per_sec = None
    if prev_net and "ts" in prev_net:
        dt = max(ts - prev_net["ts"], 1)
        net_in_per_sec = (net_in - prev_net["in"]) / dt
        net_out_per_sec = (net_out - prev_net["out"]) / dt

    temp_c = _cpu_temp_c()

    return {
        "ts": ts,
        "cpu_percent": float(cpu_percent),
        "mem_percent": float(vm.percent),
        "disk_percent": float(disk.percent),
        "cpu_temp_c": temp_c,
        "net_bytes_in": net_in,
        "net_bytes_out": net_out,
        "net_in_per_sec": net_in_per_sec,
        "net_out_per_sec": net_out_per_sec,
    }
