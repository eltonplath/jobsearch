"""Unit tests for LinkedIn connector parsing logic."""

from __future__ import annotations

import unittest

from linkedin_job_search_agent.connectors.linkedin_connector import LinkedInConnector


SAMPLE_HTML = """
<ul>
  <li>
    <div class="base-card">
      <a class="base-card__full-link" href="https://www.linkedin.com/jobs/view/4321000001/?trk=public_jobs_jserp-result_search-card"></a>
      <h3 class="base-search-card__title">Enterprise Architect</h3>
      <h4 class="base-search-card__subtitle">
        <a>JPMorgan Chase &amp; Co.</a>
      </h4>
      <span class="job-search-card__location">New York, NY</span>
      <time datetime="2026-02-01">2 weeks ago</time>
    </div>
  </li>
  <li>
    <div class="base-card">
      <a class="base-card__full-link" href="https://www.linkedin.com/jobs/view/4321000002/"></a>
      <h3 class="base-search-card__title">Solution Architect</h3>
      <h4 class="base-search-card__subtitle">
        <a>Goldman Sachs</a>
      </h4>
      <span class="job-search-card__location">Jersey City, NJ</span>
      <time datetime="2026-02-04">10 days ago</time>
    </div>
  </li>
</ul>
"""


class LinkedInConnectorParsingTests(unittest.TestCase):
    def test_parse_job_cards_extracts_expected_fields(self) -> None:
        jobs = LinkedInConnector._parse_job_cards(
            html_payload=SAMPLE_HTML,
            searched_company="JPMorgan Chase",
            searched_title="Enterprise Architect",
        )

        self.assertEqual(2, len(jobs))
        self.assertEqual("linkedin", jobs[0].source)
        self.assertEqual("4321000001", jobs[0].job_id)
        self.assertEqual("Enterprise Architect", jobs[0].title)
        self.assertEqual("JPMorgan Chase & Co.", jobs[0].company)
        self.assertEqual("New York, NY", jobs[0].location)

    def test_parse_job_cards_skips_incomplete_card(self) -> None:
        incomplete_html = """
        <li>
            <div class="base-card">
                <h3 class="base-search-card__title">Enterprise Architect</h3>
                <h4 class="base-search-card__subtitle"><a>Bank of America</a></h4>
            </div>
        </li>
        """
        jobs = LinkedInConnector._parse_job_cards(
            html_payload=incomplete_html,
            searched_company="Bank of America",
            searched_title="Enterprise Architect",
        )
        self.assertEqual([], jobs)


if __name__ == "__main__":
    unittest.main()
