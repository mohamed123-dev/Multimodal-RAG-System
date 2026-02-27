"""
Centralized logging configuration.
Structured JSON logs for production, coloured console logs for development.
"""

import logging
import sys
from pathlib import Path

from app.core.config import get_settings

settings = get_settings()

LOG_DIR = Path("./logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)


def setup_logging() -> None:
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    fmt_console = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    fmt_file = "%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s"

    handlers: list[logging.Handler] = [
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_DIR / "app.log", encoding="utf-8"),
    ]

    handlers[0].setFormatter(logging.Formatter(fmt_console))
    handlers[1].setFormatter(logging.Formatter(fmt_file))

    logging.basicConfig(
        level=log_level,
        handlers=handlers,
        force=True,
    )

    # Silence noisy third-party loggers
    for noisy in ("httpx", "httpcore", "urllib3", "multipart"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
