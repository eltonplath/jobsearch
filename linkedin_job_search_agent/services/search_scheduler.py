"""Recurring search scheduler."""

from __future__ import annotations

import time
from collections.abc import Callable
from threading import Event

from linkedin_job_search_agent.log_management import get_component_logger


class SearchScheduler:
    """Simple blocking scheduler that runs a search cycle repeatedly."""

    def __init__(self, interval_seconds: int, task: Callable[[], None]):
        self.interval_seconds = max(1, interval_seconds)
        self.task = task
        self.stop_event = Event()
        self.logger = get_component_logger("search_scheduler")

    def run(self) -> None:
        self.logger.info(
            "Scheduler started with interval=%s seconds.",
            self.interval_seconds,
        )
        while not self.stop_event.is_set():
            started_at = time.monotonic()
            try:
                self.task()
            except Exception:
                self.logger.exception("Scheduled search cycle failed.")

            elapsed = time.monotonic() - started_at
            delay = max(0.0, self.interval_seconds - elapsed)
            self.logger.info("Next scheduled run in %.1f seconds.", delay)
            self.stop_event.wait(delay)

        self.logger.info("Scheduler stopped.")

    def stop(self) -> None:
        self.stop_event.set()
