import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from .config import LOG_PATH

def setup_logging() -> None:
    log_file = Path(LOG_PATH)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(
        LOG_PATH, maxBytes=2_000_000, backupCount=3
    )
    file_handler.setFormatter(fmt)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(fmt)

    # Avoid duplicate handlers if reloaded
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
