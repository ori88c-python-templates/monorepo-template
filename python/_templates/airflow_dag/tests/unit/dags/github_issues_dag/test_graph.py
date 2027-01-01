"""The GitHub-issues DAG graph, without running any task."""

import structlog

from app.config.github_issues import (
    AGGREGATE_AIRFLOW_TASK_ID,
    CREATE_BUCKETS_AIRFLOW_TASK_ID,
    FETCH_AIRFLOW_TASK_ID,
    GITHUB_ISSUES_DAG_ID,
)


def test_tasks_run_create_buckets_then_fetcher_then_aggregator() -> None:
    """Task ids and edges are the graph. Nothing is executed."""
    try:
        from airflow.sdk import DAG  # noqa: PLC0415

        from app.dags.github_issues_dag import github_issues_dag  # noqa: PLC0415

        assert isinstance(github_issues_dag, DAG)
        assert github_issues_dag.dag_id == GITHUB_ISSUES_DAG_ID
        assert set(github_issues_dag.task_dict) == {
            CREATE_BUCKETS_AIRFLOW_TASK_ID,
            FETCH_AIRFLOW_TASK_ID,
            AGGREGATE_AIRFLOW_TASK_ID,
        }
        fetcher = github_issues_dag.get_task(FETCH_AIRFLOW_TASK_ID)
        aggregator = github_issues_dag.get_task(AGGREGATE_AIRFLOW_TASK_ID)
        assert fetcher.upstream_task_ids == {CREATE_BUCKETS_AIRFLOW_TASK_ID}
        assert aggregator.upstream_task_ids == {FETCH_AIRFLOW_TASK_ID}
        assert github_issues_dag.schedule is None
    finally:
        structlog.reset_defaults()
