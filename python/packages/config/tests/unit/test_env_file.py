"""Repo-root discovery. The process working directory is not the env file location."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from shared_config import load_redis_config, repo_root
from shared_config.loading import repo_root as loading_repo_root


def test_repo_root_is_the_checkout_that_contains_this_package() -> None:
    """Walking from the installed sources finds this repository."""
    root = repo_root()
    assert (root / "README.md").is_file()
    assert (root / "python" / "pyproject.toml").is_file()


def test_repo_root_ignores_the_working_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Changing cwd does not move the root."""
    found = repo_root()
    monkeypatch.chdir(tmp_path)
    assert repo_root() == found


def test_monorepo_root_override_wins(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MONOREPO_ROOT is the explicit location when the package is not in the source tree."""
    root = tmp_path / "elsewhere"
    root.mkdir()
    monkeypatch.setenv("MONOREPO_ROOT", str(root))
    assert repo_root() == root.resolve()


def test_missing_markers_raise(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Discovery fails with a named error when neither override nor markers exist."""
    monkeypatch.setattr(
        "shared_config.loading.__file__",
        str(tmp_path / "orphan" / "loading.py"),
    )
    with pytest.raises(FileNotFoundError, match="MONOREPO_ROOT"):
        loading_repo_root()


def test_loader_reads_the_root_file_not_the_cwd_file(
    checkout_root: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A .env next to the process is ignored. Discovery uses the repo root."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / ".env").write_text("REDIS__HOST=from-cwd\n", encoding="utf-8")
    monkeypatch.chdir(elsewhere)
    assert load_redis_config().HOST == "from-root"


def test_explicit_none_ignores_the_root_file(checkout_root: Path) -> None:
    """env_file=None skips the root file. HOST is required, so the load fails."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    with pytest.raises(ValidationError):
        load_redis_config(env_file=None)


def test_explicit_none_ignores_the_app_file(checkout_root: Path) -> None:
    """env_file=None skips the app file even when app_name is set."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    app_dir = checkout_root / "python" / "apps" / "billing_api"
    app_dir.mkdir(parents=True)
    (app_dir / ".env").write_text("REDIS__HOST=from-app\n", encoding="utf-8")
    with pytest.raises(ValidationError):
        load_redis_config(app_name="billing_api", env_file=None)


def test_explicit_none_still_reads_the_process_environment(
    checkout_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """env_file=None still takes HOST from the process environment."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    monkeypatch.setenv("REDIS__HOST", "from-process")
    assert load_redis_config(env_file=None).HOST == "from-process"


def test_empty_process_value_overrides_the_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An explicit empty process value wins over a non-empty file value."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        "REDIS__HOST=127.0.0.1\nREDIS__PASSWORD=from-file\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("REDIS__PASSWORD", "")
    loaded = load_redis_config(env_file=env_file)
    assert loaded.PASSWORD is not None
    assert loaded.PASSWORD.get_secret_value() == ""


def test_missing_explicit_env_file_is_an_error(tmp_path: Path) -> None:
    """A caller-supplied path that is not a file is a mistake, not an empty environment."""
    missing = tmp_path / "missing.env"
    with pytest.raises(FileNotFoundError):
        load_redis_config(env_file=missing)


def test_quoted_value_and_export_prefix(tmp_path: Path) -> None:
    """Quotes and an export prefix do not become part of the host name."""
    env_file = tmp_path / ".env"
    env_file.write_text('export REDIS__HOST="redis.internal"\n', encoding="utf-8")
    assert load_redis_config(env_file=env_file).HOST == "redis.internal"
