"""Rotating file logger and thread-safe GUI status queue handler."""

from __future__ import annotations

import logging
import queue
from logging.handlers import RotatingFileHandler

from src.utils.config import get_config


class GuiQueueHandler(logging.Handler):
    """Thread-safe logging handler that pushes formatted messages into a Queue for the GUI."""

    def __init__(self, log_queue: queue.Queue[str]) -> None:
        super().__init__()
        self.log_queue = log_queue

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            self.log_queue.put_nowait(msg)
        except Exception:
            self.handleError(record)


_LOG_QUEUE: queue.Queue[str] = queue.Queue()
_CONFIGURED = False


def get_gui_log_queue() -> queue.Queue[str]:
    """Return the shared thread-safe queue receiving log records for the GUI status bar."""
    return _LOG_QUEUE


def get_logger(name: str = "resume_ats_matcher") -> logging.Logger:
    """Return a configured logger writing to ~/.resume_ats_matcher/app.log and GUI queue."""
    global _CONFIGURED
    cfg = get_config()
    level = getattr(logging, cfg.log_level, logging.INFO)

    root_logger = logging.getLogger("resume_ats_matcher")
    root_logger.setLevel(level)

    if not _CONFIGURED:
        file_handler = RotatingFileHandler(
            cfg.log_file,
            maxBytes=1_048_576,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
        )
        root_logger.addHandler(file_handler)

        gui_handler = GuiQueueHandler(_LOG_QUEUE)
        gui_handler.setLevel(logging.INFO)
        gui_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        root_logger.addHandler(gui_handler)
        root_logger.propagate = False
        _CONFIGURED = True

    if name == "resume_ats_matcher":
        return root_logger
    return root_logger.getChild(name)
