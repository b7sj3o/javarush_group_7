import logging.config
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"  # lvl20/logs


def setup_logging() -> None:
    LOG_DIR.mkdir(exist_ok=True)
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,  # інакше замовкнуть логери uvicorn
            "formatters": {
                "default": {
                    "format": "{asctime} | {levelname:<7} | {name} | {message}",
                    "style": "{",
                },
            },
            "handlers": {
                "console": {"class": "logging.StreamHandler", "formatter": "default"},
                "file": {
                    "class": "logging.FileHandler",
                    "formatter": "default",
                    "filename": LOG_DIR / "app.log",
                    "encoding": "utf-8",
                },
            },
            "root": {"level": "INFO", "handlers": ["console", "file"]},
        }
    )
