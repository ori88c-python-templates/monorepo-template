"""Mark end-to-end tests. Logging fixtures come from ``shared_log_manager``."""

import os
from pathlib import Path
from typing import Final

import pytest

_TESTS_ROOT: Final = Path(__file__).resolve().parent
_OWNED_PREFIXES: Final = (
    "LOGGER__",
    "GITHUB__",
    "GITHUB_REPORT__",
    "MONOREPO_ROOT",
)


def owned_env_key(key: str) -> bool:
    """Return whether ``key`` is a config variable this suite owns."""
    upper = key.upper()
    if upper == "ENV":
        return True
    return upper.startswith(_OWNED_PREFIXES)


@pytest.fixture(autouse=True)
def _clear_owned_env(
    monkeypatch: pytest.MonkeyPatch,
    request: pytest.FixtureRequest,
) -> None:
    """Drop config variables so a developer shell cannot change assertions.

    End-to-end reads the live token from the parent environment, then scrubs
    the child. Clearing here would hide ``GITHUB__TOKEN`` before that read.
    """
    if request.node.get_closest_marker("e2e") is not None:
        return
    environ_keys = list(os.environ)
    for key in environ_keys:
        if owned_env_key(key):
            monkeypatch.delenv(key, raising=False)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark every test under ``e2e/`` with that tree's name.

    Args:
        items: The collected session. Tests outside that tree are left unmarked.
    """
    for item in items:
        if not item.path.is_relative_to(_TESTS_ROOT):
            continue
        tree = item.path.relative_to(_TESTS_ROOT).parts[0]
        if tree == "e2e":
            item.add_marker(tree)
