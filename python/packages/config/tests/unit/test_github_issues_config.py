"""A repository URL must name exactly one GitHub repository."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from shared_config import GithubIssuesConfig, load_github_issues_config


def test_default_repository_is_pallets_flask() -> None:
    """The demo repository is pallets/flask when nothing is set."""
    config = GithubIssuesConfig()

    assert config.OWNER == "pallets"
    assert config.REPO == "flask"


def test_trailing_slash_still_names_the_repository() -> None:
    """A copied URL with a trailing slash is the same repository."""
    config = GithubIssuesConfig.model_validate(
        {"REPO_URL": "https://github.com/apache/airflow/"},
    )

    assert config.OWNER == "apache"
    assert config.REPO == "airflow"


@pytest.mark.parametrize(
    "url",
    [
        "https://gitlab.com/apache/airflow",
        "https://github.com/apache",
        "https://github.com/apache/airflow/issues",
    ],
)
def test_a_url_that_is_not_one_github_repository_is_rejected(url: str) -> None:
    """The host must be github.com and the path must be owner/name."""
    with pytest.raises(ValidationError):
        GithubIssuesConfig.model_validate({"REPO_URL": url})


def test_default_max_pages_is_ten() -> None:
    """The demo requests at most ten issue pages unless the environment says otherwise."""
    assert GithubIssuesConfig().MAX_PAGES == 10


@pytest.mark.parametrize("max_pages", [0, 11])
def test_max_pages_outside_one_to_ten_is_rejected(max_pages: int) -> None:
    """A typo must not walk a large repository."""
    with pytest.raises(ValidationError):
        GithubIssuesConfig(MAX_PAGES=max_pages)


def test_loader_reads_the_github_issue_keys(tmp_path: Path) -> None:
    """The loader reads ``GITHUB__REPO_URL`` from the chosen file."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GITHUB__REPO_URL=https://github.com/apache/airflow\n"
        "GITHUB__MAX_ISSUES=12\n"
        "GITHUB__MAX_PAGES=3\n",
        encoding="utf-8",
    )
    loaded = load_github_issues_config("github_issues", env_file=env_file)
    assert loaded.OWNER == "apache"
    assert loaded.REPO == "airflow"
    assert loaded.MAX_ISSUES == 12
    assert loaded.MAX_PAGES == 3
