"""Structured JSON logging utilities for centralized log aggregation (Loki/ELK)."""

from datetime import datetime, timezone
import json
import logging
import sys
from typing import Any

from app.config import Settings


class JsonLogFormatter(logging.Formatter):
    """Formats log records as single-line JSON documents."""

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "service": self.settings.app_name,
            "version": self.settings.app_version,
            "track": self.settings.deployment_track,
            "environment": self.settings.environment,
            "message": record.getMessage(),
        }
        for field in (
            "request_id",
            "method",
            "path",
            "status_code",
            "latency_ms",
            "order_id",
            "client_ip",
        ):
            value = getattr(record, field, None)
            if value is not None:
                payload[field] = value

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)


def configure_logging(settings: Settings) -> logging.Logger:
    """Configure service logger to emit structured JSON to stdout."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonLogFormatter(settings))

    logger = logging.getLogger(f"orderflow.{settings.deployment_track}")
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))
    logger.propagate = False
    return logger
