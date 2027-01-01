"""The application's root configuration model."""

from pathlib import Path

from pydantic import BaseModel

from app.config.app_consts import APP_NAME
from app.config.github_report_config import GithubReportConfig, load_github_report_config
from shared_config import (
    Environment,
    GithubConnectionConfig,
    GithubSearchConfig,
    LoggerConfig,
    create_logger_config,
    load_environment,
    load_github_connection_config,
    load_github_search_config,
    validate_logger_for_environment,
)
from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles


class AppConfig(BaseModel):
    """One process's settings, composed from shared loaders.

    This is not a ``BaseSettings`` root. Shared loaders merge the root env file,
    this app's env file, and the process environment.

    Attributes:
        ENV: The deployment environment.
        logger: Structured logging settings.
        github_connection: GitHub token and timeout.
        github_search: Organization and repository limit.
        github_report: Directory the CSV is written into.
    """

    ENV: Environment
    logger: LoggerConfig
    github_connection: GithubConnectionConfig
    github_search: GithubSearchConfig
    github_report: GithubReportConfig


def load_app_config(
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> AppConfig:
    """Load this app's settings from the layered env files and the process environment.

    Discovery reads the root ``.env`` and this app's ``.env`` from disk.

    Args:
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and this app's ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated settings. The production logging rule has already run.

    Raises:
        ValueError: If ``ENV`` is ``prod`` and logging is debug.
        ValidationError: If a required value is missing or invalid.
        FileNotFoundError: If repo-root discovery fails.
    """
    config = AppConfig(
        ENV=load_environment(app_name=APP_NAME, env_file=env_file),
        logger=create_logger_config(APP_NAME, env_file=env_file),
        github_connection=load_github_connection_config(APP_NAME, env_file=env_file),
        github_search=load_github_search_config(APP_NAME, env_file=env_file),
        github_report=load_github_report_config(APP_NAME, env_file=env_file),
    )
    validate_logger_for_environment(config.ENV, config.logger, app_name=APP_NAME)
    return config
