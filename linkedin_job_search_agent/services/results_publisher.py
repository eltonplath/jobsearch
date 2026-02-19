"""Result publishing components."""

from __future__ import annotations

from abc import ABC, abstractmethod

from linkedin_job_search_agent.log_management import get_component_logger
from linkedin_job_search_agent.models import JobPosting


class ResultsPublisher(ABC):
    @abstractmethod
    def publish(self, jobs: list[JobPosting]) -> None:
        """Publish job results to a destination."""


class LoggingResultsPublisher(ResultsPublisher):
    """Publishes results to the central application logs."""

    def __init__(self):
        self.logger = get_component_logger("results_publisher")

    def publish(self, jobs: list[JobPosting]) -> None:
        if not jobs:
            self.logger.info("No jobs found in this cycle.")
            return

        self.logger.info("Publishing %s job results.", len(jobs))
        for job in jobs:
            self.logger.info(
                "source=%s | company=%s | title=%s | location=%s | listed_at=%s | url=%s",
                job.source,
                job.company,
                job.title,
                job.location,
                job.listed_at or "unknown",
                job.url,
            )
