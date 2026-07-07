"""
Logging configuration.

Sets up a logger that writes to both stdout and a rotating log file
at backend/logs/trading.log.
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from app.config.settings import LOG_LEVEL, LOGS_DIR, LOG_FILE


def setup_logging() -> None:
    """Configure application-wide logging."""
    log_level = getattr(logging, LOG_LEVEL, logging.INFO)

    # Ensure logs directory exists
    os.makedirs(LOGS_DIR, exist_ok=True)
    log_filepath = LOGS_DIR / LOG_FILE

    # Format: Timestamp | Level | Message
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # File handler (10 MB rotation, keep 3 backups)
    file_handler = RotatingFileHandler(
        log_filepath,
        maxBytes=10 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.handlers = []
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    logging.getLogger(__name__).info("Logging initialized → %s", log_filepath)
