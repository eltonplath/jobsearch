"""Domain models for job search results."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class JobPosting:
    source: str
    job_id: str
    title: str
    company: str
    location: str
    url: str
    listed_at: str | None = None
    searched_title: str | None = None
    searched_company: str | None = None

    @property
    def unique_key(self) -> str:
        identifier = self.job_id.strip() if self.job_id.strip() else self.url.strip()
        return f"{self.source}:{identifier}"
