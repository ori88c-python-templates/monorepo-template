"""``REQUEST_TIMEOUT_SECONDS`` bounds a hung GitHub socket."""

import pytest
from pydantic import ValidationError

from shared_config import GithubConnectionConfig


def test_timeout_defaults_to_ten_seconds() -> None:
    """An omitted timeout still fails a stalled request instead of hanging the run."""
    assert GithubConnectionConfig().REQUEST_TIMEOUT_SECONDS == 10


def test_timeout_below_one_second_is_rejected() -> None:
    """Zero would mean no wait; the SDK needs a positive bound."""
    with pytest.raises(ValidationError):
        GithubConnectionConfig(REQUEST_TIMEOUT_SECONDS=0)
