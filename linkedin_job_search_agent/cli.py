"""CLI entry point for manual and scheduled job searches."""

from __future__ import annotations

import argparse
from pathlib import Path

from linkedin_job_search_agent.app import JobSearchAgentApp
from linkedin_job_search_agent.config import AgentConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="linkedin-job-search-agent",
        description="Search LinkedIn for architecture roles at predefined companies.",
    )
    parser.add_argument(
        "--config",
        default="job_search_config.json",
        help="Path to a JSON config file. Defaults to job_search_config.json",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("manual", help="Trigger one immediate search cycle.")

    schedule_parser = subparsers.add_parser(
        "schedule",
        help="Run search cycle repeatedly on an interval.",
    )
    schedule_parser.add_argument(
        "--interval-minutes",
        type=int,
        default=None,
        help="Override interval from config for this run.",
    )
    return parser


def load_config(config_path: str) -> AgentConfig:
    path = Path(config_path)
    if path.exists():
        return AgentConfig.from_json_file(path)
    return AgentConfig.default()


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config = load_config(args.config)
    app = JobSearchAgentApp(config=config)

    if args.command == "manual":
        app.run_manual()
        return

    app.run_scheduled(interval_minutes=args.interval_minutes)


if __name__ == "__main__":
    main()
