"""Centralized logging setup and component logger creation."""

from __future__ import annotations

import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)s | [%(name)s] | %(message)s"


def configure_logging(log_file_path: str) -> None:
    """Configure root logging once for all components."""
    file_path = Path(log_file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Keep logging deterministic when CLI/main is executed multiple times.
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    formatter = logging.Formatter(LOG_FORMAT)

    file_handler = logging.FileHandler(file_path, mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(stream_handler)


def get_component_logger(component_name: str) -> logging.Logger:
    """Return a logger whose name will appear as the component prefix."""
    return logging.getLogger(component_name)
