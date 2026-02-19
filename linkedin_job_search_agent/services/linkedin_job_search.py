"""LinkedIn job search orchestration service."""

from __future__ import annotations

from linkedin_job_search_agent.connectors.base import JobConnector
from linkedin_job_search_agent.log_management import get_component_logger
from linkedin_job_search_agent.models import JobPosting


class LinkedInJobSearchService:
    """Runs predefined company/title LinkedIn searches through a connector."""

    def __init__(
        self,
        connector: JobConnector,
        companies: list[str],
        position_titles: list[str],
        limit_per_query: int = 25,
    ):
        self.connector = connector
        self.companies = companies
        self.position_titles = position_titles
        self.limit_per_query = limit_per_query
        self.logger = get_component_logger("linkedin_job_search")

    def search(self) -> list[JobPosting]:
        discovered: dict[str, JobPosting] = {}

        for company in self.companies:
            for title in self.position_titles:
                self.logger.info(
                    "Searching LinkedIn: company='%s' title='%s'",
                    company,
                    title,
                )
                jobs = self._safe_search(company=company, title=title)
                self.logger.info(
                    "Found %s jobs for company='%s' title='%s'",
                    len(jobs),
                    company,
                    title,
                )
                for job in jobs:
                    discovered[job.unique_key] = job

        merged_jobs = list(discovered.values())
        self.logger.info("Search cycle complete with %s unique jobs.", len(merged_jobs))
        return merged_jobs

    def _safe_search(self, company: str, title: str) -> list[JobPosting]:
        try:
            return self.connector.search_jobs(
                company=company,
                title=title,
                limit=self.limit_per_query,
            )
        except Exception:
            self.logger.exception(
                "Search failed for company='%s' title='%s'",
                company,
                title,
            )
            return []
