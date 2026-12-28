"""Env-example port assignment for one HTTP app."""

import pytest

from helpers.env_example import set_app_env_port
from helpers.errors import ScaffoldError


def test_assigned_port_replaces_the_blueprint_port() -> None:
    """Install writes the port add_app chose, not the blueprint proof port."""
    original = "# bind\nSERVER__PORT=8081\n# SERVER__HOST=0.0.0.0\n"

    updated = set_app_env_port(original, 8083)

    assert updated == "# bind\nSERVER__PORT=8083\n# SERVER__HOST=0.0.0.0\n"


def test_missing_port_line_is_reported() -> None:
    """An HTTP env example without SERVER__PORT cannot receive the assigned port."""
    with pytest.raises(ScaffoldError, match="no SERVER__PORT"):
        set_app_env_port("ENV=local\n", 8081)
