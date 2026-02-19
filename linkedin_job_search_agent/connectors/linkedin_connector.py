"""LinkedIn public jobs connector."""

from __future__ import annotations

import html
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from linkedin_job_search_agent.connectors.base import JobConnector
from linkedin_job_search_agent.log_management import get_component_logger
from linkedin_job_search_agent.models import JobPosting


class LinkedInConnector(JobConnector):
    """Scrapes LinkedIn guest jobs endpoint for job cards."""

    BASE_SEARCH_URL = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    PAGE_SIZE = 25
    USER_AGENT = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )

    def __init__(self, location: str = "United States", timeout_seconds: int = 20):
        self.location = location
        self.timeout_seconds = timeout_seconds
        self.logger = get_component_logger("linkedin_connector")

    def search_jobs(self, company: str, title: str, limit: int = 25) -> list[JobPosting]:
        keyword_query = f"{title} {company}".strip()
        collected: dict[str, JobPosting] = {}
        page_index = 0

        while len(collected) < limit:
            start = page_index * self.PAGE_SIZE
            payload = self._fetch_jobs_page(keyword_query=keyword_query, start=start)
            if not payload:
                break

            parsed_jobs = self._parse_job_cards(
                html_payload=payload,
                searched_company=company,
                searched_title=title,
            )
            if not parsed_jobs:
                break

            for job in parsed_jobs:
                collected[job.unique_key] = job

            if len(parsed_jobs) < self.PAGE_SIZE:
                break

            page_index += 1

        return list(collected.values())[:limit]

    def _fetch_jobs_page(self, keyword_query: str, start: int) -> str:
        query = urlencode(
            {
                "keywords": keyword_query,
                "location": self.location,
                "start": start,
            }
        )
        url = f"{self.BASE_SEARCH_URL}?{query}"
        request = Request(
            url=url,
            headers={
                "User-Agent": self.USER_AGENT,
                "Accept": "text/html,application/xhtml+xml",
            },
        )

        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                body = response.read().decode("utf-8", errors="ignore")
                return body
        except HTTPError as exc:
            self.logger.warning(
                "LinkedIn request failed with HTTP %s for query '%s' (start=%s).",
                exc.code,
                keyword_query,
                start,
            )
        except URLError as exc:
            self.logger.warning(
                "LinkedIn request failed for query '%s' (start=%s): %s",
                keyword_query,
                start,
                exc.reason,
            )
        except TimeoutError:
            self.logger.warning(
                "LinkedIn request timed out for query '%s' (start=%s).",
                keyword_query,
                start,
            )

        return ""

    @classmethod
    def _parse_job_cards(
        cls,
        html_payload: str,
        searched_company: str,
        searched_title: str,
    ) -> list[JobPosting]:
        cards = re.findall(r"<li\b[^>]*>.*?</li>", html_payload, flags=re.DOTALL)
        postings: list[JobPosting] = []

        for card in cards:
            title = cls._extract_and_clean(
                card,
                r'class="base-search-card__title[^"]*"[^>]*>(.*?)</h3>',
            )
            company = cls._extract_and_clean(
                card,
                r'class="base-search-card__subtitle[^"]*"[^>]*>.*?<a[^>]*>(.*?)</a>',
            )
            if not company:
                company = cls._extract_and_clean(
                    card,
                    r'class="base-search-card__subtitle[^"]*"[^>]*>(.*?)</h4>',
                )

            location = cls._extract_and_clean(
                card,
                r'class="job-search-card__location[^"]*"[^>]*>(.*?)</span>',
            )
            link = cls._extract_and_clean(
                card,
                r'class="base-card__full-link[^"]*"[^>]*href="([^"]+)"',
            )
            if not link:
                link = cls._extract_and_clean(card, r'href="([^"]*linkedin\.com/jobs/view/[^"]+)"')

            listed_at = cls._extract_and_clean(card, r'<time[^>]*datetime="([^"]+)"')
            if not listed_at:
                listed_at = cls._extract_and_clean(card, r"<time[^>]*>(.*?)</time>")

            if not title or not company or not link:
                continue

            job_id = cls._extract_job_id(link)
            postings.append(
                JobPosting(
                    source="linkedin",
                    job_id=job_id,
                    title=title,
                    company=company,
                    location=location or "Unknown",
                    url=link,
                    listed_at=listed_at or None,
                    searched_title=searched_title,
                    searched_company=searched_company,
                )
            )

        return postings

    @staticmethod
    def _extract_job_id(url: str) -> str:
        match = re.search(r"/jobs/view/(\d+)", url)
        if match:
            return match.group(1)

        return ""

    @classmethod
    def _extract_and_clean(cls, source: str, pattern: str) -> str:
        match = re.search(pattern, source, flags=re.DOTALL | re.IGNORECASE)
        if not match:
            return ""

        raw = match.group(1)
        no_tags = re.sub(r"<[^>]+>", " ", raw)
        unescaped = html.unescape(no_tags)
        normalized = re.sub(r"\s+", " ", unescaped).strip()
        return normalized
