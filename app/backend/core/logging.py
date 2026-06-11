"""Structured JSON logging to stdout + rotating file (PRD §12 Observability).

Usage: log = get_logger("ingestion"); log.info("converted", extra={"fields": {...}})
or the convenience: log_event(log, "converted", file=..., folder=...)."""
import json
import logging
import sys
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from core import paths


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": record.getMessage(),
        }
        fields = getattr(record, "fields", None)
        if fields:
            entry.update(fields)
        if record.exc_info:
            entry["exc"] = self.formatException(record.exc_info)
        return json.dumps(entry, default=str)


_configured = False


def _configure() -> None:
    global _configured
    if _configured:
        return
    from core.config import get_settings
    paths.ensure_dirs()
    root = logging.getLogger("meetingmind")
    root.setLevel(get_settings().log_level.upper())
    fmt = JsonFormatter()
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = RotatingFileHandler(paths.LOGS_DIR / "meetingmind.log",
                             maxBytes=5_000_000, backupCount=3)
    fh.setFormatter(fmt)
    root.addHandler(sh)
    root.addHandler(fh)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    _configure()
    return logging.getLogger(f"meetingmind.{name}")


def log_event(logger: logging.Logger, event: str, level: int = logging.INFO, **fields) -> None:
    logger.log(level, event, extra={"fields": fields})
