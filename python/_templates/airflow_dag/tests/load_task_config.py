"""Build task configs the way production does, minus the working directory's ``.env``."""

from pathlib import Path
from typing import Final

from app.config import APP_NAME
from app.config.github_issues import (
    AggregateTaskConfig,
    CreateBucketsTaskConfig,
    FetchTaskConfig,
)
from app.config.github_issues import load_aggregate_task_config as _load_aggregate_task_config
from app.config.github_issues import (
    load_create_buckets_task_config as _load_create_buckets_task_config,
)
from app.config.github_issues import load_fetch_task_config as _load_fetch_task_config

_FETCH_REQUIRED_ENV: Final = (
    "OBJECT_STORAGE__ACCESS_KEY_ID=test-access-key\n"
    "OBJECT_STORAGE__SECRET_ACCESS_KEY=test-secret-key\n"
)


def fetch_settings_env(*lines: str) -> str:
    """Return dotenv text that satisfies the fetch task's required settings.

    Args:
        *lines: Extra lines, each already ending in a newline when the caller wants one.
            A line without a trailing newline is still terminated.

    Returns:
        The required object-storage keys, followed by ``lines``.
    """
    extra = "".join(line if line.endswith("\n") else f"{line}\n" for line in lines)
    return _FETCH_REQUIRED_ENV + extra


def load_fetch_task_config(env_file: Path | None = None) -> FetchTaskConfig:
    """Load fetch configuration from the process environment and ``env_file`` only.

    A developer's own ``.env`` must neither change what a test sees nor fail it. The
    process environment still applies, exactly as in production. The env file has to
    supply the object-storage keys. The DagRun id is not configuration.

    Args:
        env_file: Dotenv file to read, or ``None`` to read none at all.

    Returns:
        The validated fetch configuration.
    """
    return _load_fetch_task_config(APP_NAME, env_file=env_file)


def load_aggregate_task_config(env_file: Path | None = None) -> AggregateTaskConfig:
    """Load aggregate configuration from the process environment and ``env_file`` only.

    Args:
        env_file: Dotenv file to read, or ``None`` to read none at all.

    Returns:
        The validated aggregate configuration.
    """
    return _load_aggregate_task_config(APP_NAME, env_file=env_file)


def load_create_buckets_task_config(env_file: Path | None = None) -> CreateBucketsTaskConfig:
    """Load create-buckets configuration from the process environment and ``env_file`` only.

    Args:
        env_file: Dotenv file to read, or ``None`` to read none at all.

    Returns:
        The validated create-buckets configuration.
    """
    return _load_create_buckets_task_config(APP_NAME, env_file=env_file)
