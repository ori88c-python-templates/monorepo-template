"""``MAX_ISSUES`` is how many issues to keep after pull requests are skipped."""

import pytest
from pydantic import ValidationError

from shared_config import GithubIssuesConfig


def test_default_max_issues_is_one_hundred_eighty() -> None:
    """The demo keeps 180 issues unless the environment says otherwise."""
    assert GithubIssuesConfig().MAX_ISSUES == 180


@pytest.mark.parametrize("max_issues", [0, 1001])
def test_max_issues_outside_one_to_one_thousand_is_rejected(max_issues: int) -> None:
    """Zero is empty and 1001 is past the configured ceiling."""
    with pytest.raises(ValidationError):
        GithubIssuesConfig(MAX_ISSUES=max_issues)
