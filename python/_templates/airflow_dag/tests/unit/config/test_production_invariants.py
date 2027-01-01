"""Settings that are individually valid but unsafe in production are rejected."""

from collections.abc import Callable
from pathlib import Path
from typing import Final, Protocol

import pytest

from app.config import Environment, LoggerConfig, LogLevel
from tests.load_task_config import (
    fetch_settings_env,
    load_aggregate_task_config,
    load_create_buckets_task_config,
    load_fetch_task_config,
)


class _TaskLogging(Protocol):
    """The environment and logger every task config carries."""

    ENV: Environment
    logger: LoggerConfig


_LOADERS: Final = (
    load_fetch_task_config,
    load_aggregate_task_config,
    load_create_buckets_task_config,
)


@pytest.mark.parametrize("load_config", _LOADERS)
def test_debug_logging_is_rejected_in_prod(
    tmp_path: Path,
    load_config: Callable[[Path], _TaskLogging],
) -> None:
    """``LOGGER__MIN_LOG_LEVEL=debug`` with ``ENV=prod`` fails for every task config."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        fetch_settings_env("ENV=prod", "LOGGER__MIN_LOG_LEVEL=debug"),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="not allowed when ENV=prod"):
        load_config(env_file)


@pytest.mark.parametrize("load_config", _LOADERS)
@pytest.mark.parametrize("env", [Environment.LOCAL, Environment.DEV, Environment.STAGING])
def test_debug_logging_is_allowed_outside_prod(
    tmp_path: Path,
    load_config: Callable[[Path], _TaskLogging],
    env: Environment,
) -> None:
    """Every non-production environment may log at ``debug``."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        fetch_settings_env(f"ENV={env.value}", "LOGGER__MIN_LOG_LEVEL=debug"),
        encoding="utf-8",
    )

    config = load_config(env_file)

    assert config.ENV is env
    assert config.logger.MIN_LOG_LEVEL is LogLevel.DEBUG
