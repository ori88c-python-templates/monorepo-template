"""The aggregate loader does not read the GitHub repository URL."""

from pathlib import Path

from tests.load_task_config import fetch_settings_env, load_aggregate_task_config


def test_aggregate_does_not_load_the_repository_url(tmp_path: Path) -> None:
    """The aggregate task reads the temp directory and does not require ``GITHUB__REPO_URL``."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        fetch_settings_env("GITHUB_ISSUES__TEMP_DIR=scratch/github"),
        encoding="utf-8",
    )

    config = load_aggregate_task_config(env_file)

    assert not hasattr(config, "github_issue_listing")
    assert config.github_issues_temp.TEMP_PATH.name == "github"
