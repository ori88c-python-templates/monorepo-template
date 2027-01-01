"""Fetch loader reads unprefixed keys from an explicit env file."""

from pathlib import Path

from app.config import Environment, LogLevel
from tests.load_task_config import fetch_settings_env, load_fetch_task_config


def test_nested_logger_key_reaches_the_fetch_model(tmp_path: Path) -> None:
    """``LOGGER__MIN_LOG_LEVEL`` lands on ``FetchTaskConfig.logger``."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        fetch_settings_env("LOGGER__MIN_LOG_LEVEL=error"),
        encoding="utf-8",
    )

    config = load_fetch_task_config(env_file)

    assert config.logger.MIN_LOG_LEVEL is LogLevel.ERROR


def test_foreign_prefix_is_ignored(tmp_path: Path) -> None:
    """A key this task does not load is dropped, not a startup error."""
    env_file = tmp_path / ".env"
    env_file.write_text(fetch_settings_env("REDIS__HOST=127.0.0.1"), encoding="utf-8")

    config = load_fetch_task_config(env_file)

    assert config.ENV is Environment.DEV


def test_github_settings_reach_the_fetch_config(tmp_path: Path) -> None:
    """``GITHUB__MAX_ISSUES`` lands on the nested GitHub model."""
    env_file = tmp_path / ".env"
    env_file.write_text(fetch_settings_env("GITHUB__MAX_ISSUES=7"), encoding="utf-8")

    config = load_fetch_task_config(env_file)

    assert config.github_issue_listing.MAX_ISSUES == 7
