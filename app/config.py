import os
from dotenv import load_dotenv

load_dotenv()

COLLECT_INTERVAL_SEC = int(os.getenv("COLLECT_INTERVAL_SEC", "5"))
DB_PATH = os.getenv("DB_PATH", "./sysmon.db")
LOG_PATH = os.getenv("LOG_PATH", "./logs/sysmon.log")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

CPU_TEMP_WARN_C = float(os.getenv("CPU_TEMP_WARN_C", "75"))
DISK_WARN_PERCENT = float(os.getenv("DISK_WARN_PERCENT", "90"))
MEM_WARN_PERCENT = float(os.getenv("MEM_WARN_PERCENT", "90"))
