"""Configuration for the fetch task of the GitHub-issues DAG."""

from pathlib import Path

from pydantic import BaseModel

from app.config.app_consts import APP_NAME
from app.config.github_issues_temp_config import (
    GithubIssuesTempConfig,
    load_github_issues_temp_config,
)
from app.config.object_storage_buckets_config import (
    ObjectStorageBucketsConfig,
    load_object_storage_buckets_config,
)
from shared_config import (
    Environment,
    GithubConnectionConfig,
    GithubIssuesConfig,
    LoggerConfig,
    ObjectStorageConfig,
    create_logger_config,
    load_environment,
    load_github_connection_config,
    load_github_issues_config,
    load_object_storage_config,
    validate_logger_for_environment,
)
from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles


class FetchTaskConfig(BaseModel):
    """Settings the fetch task reads from the layered env files.

    Attributes:
        ENV: The deployment environment.
        logger: Structured logging settings.
        object_storage: S3 or MinIO connection settings.
        buckets: Raw bucket the CSV is uploaded to.
        github_connection: GitHub token and timeout.
        github_issue_listing: Which repository to read, and how many issues to keep.
        github_issues_temp: Directory for the temporary issues CSV.
    """

    ENV: Environment
    logger: LoggerConfig
    object_storage: ObjectStorageConfig
    buckets: ObjectStorageBucketsConfig
    github_connection: GithubConnectionConfig
    github_issue_listing: GithubIssuesConfig
    github_issues_temp: GithubIssuesTempConfig


def load_fetch_task_config(
    app_name: str = APP_NAME,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> FetchTaskConfig:
    """Load the fetch task settings from the layered env files.

    Args:
        app_name: App directory name. Selects the app ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only.

    Returns:
        Validated settings. The production logging rule has already run.

    Raises:
        ValueError: If ``ENV`` is ``prod`` and logging is debug.
    """
    config = FetchTaskConfig(
        ENV=load_environment(app_name=app_name, env_file=env_file),
        logger=create_logger_config(app_name, env_file=env_file),
        object_storage=load_object_storage_config(app_name, env_file=env_file),
        buckets=load_object_storage_buckets_config(app_name, env_file=env_file),
        github_connection=load_github_connection_config(app_name, env_file=env_file),
        github_issue_listing=load_github_issues_config(app_name, env_file=env_file),
        github_issues_temp=load_github_issues_temp_config(app_name, env_file=env_file),
    )
    validate_logger_for_environment(config.ENV, config.logger, app_name=app_name)
    return config
