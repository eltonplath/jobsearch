"""Top-level application wiring for the job search agent."""

from __future__ import annotations

from linkedin_job_search_agent.config import AgentConfig
from linkedin_job_search_agent.connectors.linkedin_connector import LinkedInConnector
from linkedin_job_search_agent.log_management import configure_logging, get_component_logger
from linkedin_job_search_agent.models import JobPosting
from linkedin_job_search_agent.services.linkedin_job_search import LinkedInJobSearchService
from linkedin_job_search_agent.services.results_publisher import LoggingResultsPublisher
from linkedin_job_search_agent.services.search_scheduler import SearchScheduler
from linkedin_job_search_agent.triggers.manual_search_trigger import ManualSearchTrigger


class JobSearchAgentApp:
    """Composes all application modules and exposes run modes."""

    def __init__(self, config: AgentConfig):
        self.config = config
        configure_logging(config.log_file_path)
        self.logger = get_component_logger("job_search_agent_app")

        linkedin_connector = LinkedInConnector(
            location=config.location,
            timeout_seconds=config.linkedin_timeout_seconds,
        )
        self.linkedin_job_search = LinkedInJobSearchService(
            connector=linkedin_connector,
            companies=config.companies,
            position_titles=config.position_titles,
            limit_per_query=config.limit_per_query,
        )
        self.results_publisher = LoggingResultsPublisher()
        self.manual_trigger = ManualSearchTrigger(self.run_search_cycle)

    def run_search_cycle(self) -> list[JobPosting]:
        self.logger.info("Search cycle started.")
        jobs = self.linkedin_job_search.search()
        self.results_publisher.publish(jobs)
        self.logger.info("Search cycle finished.")
        return jobs

    def run_manual(self) -> list[JobPosting]:
        return self.manual_trigger.trigger()

    def run_scheduled(self, interval_minutes: int | None = None) -> None:
        minutes = interval_minutes or self.config.search_interval_minutes
        scheduler = SearchScheduler(interval_seconds=minutes * 60, task=self.run_search_cycle)
        try:
            scheduler.run()
        except KeyboardInterrupt:
            self.logger.info("Keyboard interrupt received. Stopping scheduler.")
            scheduler.stop()
