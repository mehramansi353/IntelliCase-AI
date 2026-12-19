import logging
from logging.handlers import RotatingFileHandler

from config.settings import settings


def get_logger(name: str) -> logging.Logger:

    settings.LOG_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    logger = logging.getLogger(name)

    logger.setLevel(settings.LOG_LEVEL)
    logger.propagate = False

    # Prevent duplicate log handlers
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )

    # Console logging
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # File logging with rotation
    file_handler = RotatingFileHandler(
        settings.LOG_DIRECTORY / "intellicase.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger