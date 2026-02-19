"""Manual trigger for immediate job search execution."""

from __future__ import annotations

from collections.abc import Callable

from linkedin_job_search_agent.log_management import get_component_logger
from linkedin_job_search_agent.models import JobPosting


class ManualSearchTrigger:
    """Invokes a search cycle on demand."""

    def __init__(self, trigger_target: Callable[[], list[JobPosting]]):
        self.trigger_target = trigger_target
        self.logger = get_component_logger("manual_search_trigger")

    def trigger(self) -> list[JobPosting]:
        self.logger.info("Manual trigger received, executing search cycle.")
        return self.trigger_target()
