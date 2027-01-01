"""State for the GitHub-issues DAG, one module per task."""

from .github_issues_aggregate_task_state import (
    AggregateTaskClients,
    AggregateTaskServices,
    AggregateTaskState,
)
from .github_issues_create_buckets_task_state import (
    CreateBucketsTaskClients,
    CreateBucketsTaskServices,
    CreateBucketsTaskState,
)
from .github_issues_fetch_task_state import (
    FetchTaskClients,
    FetchTaskServices,
    FetchTaskState,
)

__all__ = [
    "AggregateTaskClients",
    "AggregateTaskServices",
    "AggregateTaskState",
    "CreateBucketsTaskClients",
    "CreateBucketsTaskServices",
    "CreateBucketsTaskState",
    "FetchTaskClients",
    "FetchTaskServices",
    "FetchTaskState",
]
