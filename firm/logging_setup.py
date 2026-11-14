"""Structured JSON logging with correlation IDs for trade lifecycle."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class CorrelationFormatter(logging.Formatter):
    """JSON formatter that includes correlation_id and trade context."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "correlation_id": getattr(record, "correlation_id", None),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_data, default=str)


def setup_firm_logging(log_dir: Path | None = None) -> None:
    """Configure structured JSON logging for firm modules."""
    log_dir = log_dir or Path.home() / ".tradingagents" / "firm" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # File handler with JSON formatting
    file_handler = logging.FileHandler(log_dir / "firm.log")
    file_handler.setFormatter(CorrelationFormatter())
    root_logger.addHandler(file_handler)

    # Console handler with simple formatting
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    root_logger.addHandler(console_handler)


def get_correlation_id() -> str:
    """Generate a new correlation ID for a trade lifecycle event."""
    return uuid.uuid4().hex[:8]


class CorrelationLogger:
    """Logger wrapper that injects correlation_id into all log records."""

    def __init__(self, name: str, correlation_id: str | None = None):
        self.logger = logging.getLogger(name)
        self.correlation_id = correlation_id or get_correlation_id()

    def _log(self, level: int, msg: str, **kwargs: Any) -> None:
        record = self.logger.makeRecord(
            self.logger.name, level, "", 0, msg, (), None
        )
        record.correlation_id = self.correlation_id
        for k, v in kwargs.items():
            setattr(record, k, v)
        self.logger.handle(record)

    def info(self, msg: str, **kwargs: Any) -> None:
        self._log(logging.INFO, msg, **kwargs)

    def warning(self, msg: str, **kwargs: Any) -> None:
        self._log(logging.WARNING, msg, **kwargs)

    def error(self, msg: str, **kwargs: Any) -> None:
        self._log(logging.ERROR, msg, **kwargs)

    def exception(self, msg: str, **kwargs: Any) -> None:
        self._log(logging.ERROR, msg, exc_info=True, **kwargs)
