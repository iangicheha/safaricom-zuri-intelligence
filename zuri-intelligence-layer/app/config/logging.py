import logging
from logging.config import dictConfig

from app.config.settings import settings


def setup_logging() -> None:
    """
    Configure structured, JSON-friendly logging suitable for production.

    Uvicorn / FastAPI logs will flow through this configuration.
    """

    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s %(levelname)s [%(name)s] %(message)s",
                },
                "access": {
                    "format": "%(asctime)s %(levelname)s [%(name)s] %(client_addr)s - \"%(request_line)s\" %(status_code)s",
                },
            },
            "handlers": {
                "default": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                },
                "access": {
                    "class": "logging.StreamHandler",
                    "formatter": "access",
                },
            },
            "loggers": {
                "uvicorn": {"handlers": ["default"], "level": settings.log_level},
                "uvicorn.access": {
                    "handlers": ["access"],
                    "level": settings.log_level,
                    "propagate": False,
                },
                "app": {"handlers": ["default"], "level": settings.log_level},
            },
        }
    )

    logging.getLogger(__name__).info(
        "Logging configured", extra={"environment": settings.environment}
    )

