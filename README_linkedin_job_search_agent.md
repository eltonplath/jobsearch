# LinkedIn Job Search Agent (Python)

This module implements a clean, extensible job-search agent focused on:

- Financial services companies
- Enterprise Architect / Solution Architect roles
- LinkedIn now, with pluggable connector architecture for future job boards

## Components

- `linkedin_job_search_agent/connectors/linkedin_connector.py`
  - LinkedIn connector (guest jobs endpoint)
- `linkedin_job_search_agent/services/linkedin_job_search.py`
  - LinkedIn job search orchestration over predefined companies/titles
- `linkedin_job_search_agent/services/search_scheduler.py`
  - Interval-based recurring search scheduler
- `linkedin_job_search_agent/triggers/manual_search_trigger.py`
  - Manual trigger to run one search cycle immediately
- `linkedin_job_search_agent/services/results_publisher.py`
  - Result publisher (currently logs each result)
- `linkedin_job_search_agent/log_management.py`
  - Centralized log management (single log file + component prefix)

## Run

From repository root:

```bash
python -m linkedin_job_search_agent.cli manual --config job_search_config.json
```

Run continuously on schedule:

```bash
python -m linkedin_job_search_agent.cli schedule --config job_search_config.json
```

Override interval at runtime:

```bash
python -m linkedin_job_search_agent.cli schedule --config job_search_config.json --interval-minutes 30
```

## Logging

All components write to one central file:

- default: `logs/job_search_agent.log`

Every log line includes a component prefix in the format:

`[component_name]`

## Configuration

Edit `job_search_config.json`:

- `companies`: list of target companies
- `position_titles`: list of role titles
- `location`: LinkedIn location filter
- `search_interval_minutes`: scheduler interval
- `limit_per_query`: max results per company/title query
- `log_file_path`: central log file
- `linkedin_timeout_seconds`: HTTP timeout for LinkedIn calls
