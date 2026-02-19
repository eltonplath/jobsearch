"""Connector abstractions for pluggable job sources."""

from __future__ import annotations

from abc import ABC, abstractmethod

from linkedin_job_search_agent.models import JobPosting


class JobConnector(ABC):
    @abstractmethod
    def search_jobs(self, company: str, title: str, limit: int = 25) -> list[JobPosting]:
        """Search jobs for a company/title pair and return normalized results."""
