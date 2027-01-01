"""Keep a developer shell from leaking into config assertions."""

import os
from pathlib import Path

import pytest

_OWNED_PREFIXES: tuple[str, ...] = (
    "REDIS__",
    "POSTGRES__",
    "PROMETHEUS__",
    "FEATURE_FLAG__",
    "SERVER__",
    "LOGGER__",
    "MCP__",
    "GITHUB__",
    "GITHUB_REPORT__",
    "OBJECT_STORAGE__",
    "MONOREPO_ROOT",
)


def _owned(key: str) -> bool:
    """Return whether ``key`` is a config variable this suite owns."""
    upper = key.upper()
    if upper == "ENV":
        return True
    return upper.startswith(_OWNED_PREFIXES)


@pytest.fixture(autouse=True)
def _clear_owned_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Drop config variables so a developer shell cannot change assertions."""
    environ_keys = list(os.environ)
    for key in environ_keys:
        if _owned(key):
            monkeypatch.delenv(key, raising=False)


@pytest.fixture
def checkout_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a temp checkout root and point ``MONOREPO_ROOT`` at it."""
    root = tmp_path / "repo"
    (root / "python").mkdir(parents=True)
    (root / "python" / "pyproject.toml").write_text("", encoding="utf-8")
    (root / "README.md").write_text("readme\n", encoding="utf-8")
    monkeypatch.setenv("MONOREPO_ROOT", str(root))
    return root


@pytest.fixture
def image_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a temp image root and point ``MONOREPO_ROOT`` at it."""
    root = tmp_path / "image"
    root.mkdir()
    monkeypatch.setenv("MONOREPO_ROOT", str(root))
    return root
