"""Configuration objects and loaders for the job search agent."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any


DEFAULT_COMPANIES = [
    "JPMorgan Chase",
    "Goldman Sachs",
    "Morgan Stanley",
    "Bank of America",
    "Citigroup",
    "Wells Fargo",
    "American Express",
    "BlackRock",
    "Capital One",
    "Fidelity Investments",
]

DEFAULT_POSITION_TITLES = [
    "Enterprise Architect",
    "Solution Architect",
]


@dataclass(frozen=True)
class AgentConfig:
    """Runtime configuration for job discovery cycles."""

    companies: list[str] = field(default_factory=lambda: list(DEFAULT_COMPANIES))
    position_titles: list[str] = field(default_factory=lambda: list(DEFAULT_POSITION_TITLES))
    location: str = "United States"
    search_interval_minutes: int = 60
    limit_per_query: int = 25
    log_file_path: str = "logs/job_search_agent.log"
    linkedin_timeout_seconds: int = 20

    @classmethod
    def default(cls) -> "AgentConfig":
        return cls()

    @classmethod
    def from_json_file(cls, file_path: str | Path) -> "AgentConfig":
        """Load config from a JSON file, falling back to defaults when missing."""
        path = Path(file_path)
        if not path.exists():
            return cls.default()

        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls.from_dict(payload)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "AgentConfig":
        return cls(
            companies=_coerce_str_list(payload.get("companies"), DEFAULT_COMPANIES),
            position_titles=_coerce_str_list(
                payload.get("position_titles"),
                DEFAULT_POSITION_TITLES,
            ),
            location=str(payload.get("location", "United States")).strip() or "United States",
            search_interval_minutes=max(
                1,
                int(payload.get("search_interval_minutes", 60)),
            ),
            limit_per_query=max(1, int(payload.get("limit_per_query", 25))),
            log_file_path=str(payload.get("log_file_path", "logs/job_search_agent.log")),
            linkedin_timeout_seconds=max(
                5,
                int(payload.get("linkedin_timeout_seconds", 20)),
            ),
        )

    def with_interval_minutes(self, interval_minutes: int) -> "AgentConfig":
        return replace(self, search_interval_minutes=max(1, interval_minutes))


def _coerce_str_list(value: Any, fallback: list[str]) -> list[str]:
    if not isinstance(value, list):
        return list(fallback)

    cleaned = [str(item).strip() for item in value if str(item).strip()]
    return cleaned or list(fallback)
