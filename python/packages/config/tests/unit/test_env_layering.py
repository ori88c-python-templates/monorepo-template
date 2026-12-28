"""Root file, app file, and process environment keep a fixed priority."""

from pathlib import Path

import pytest
from pydantic import BaseModel

from shared_config import (
    create_logger_config,
    create_postgres_config,
    create_server_config,
    load_app_resource,
    load_feature_flag_config,
    load_redis_config,
)


class _Widget(BaseModel):
    """Stand-in for a model that does not belong in this package."""

    LIMIT: int = 1


def _checkout_app_env(root: Path, app_name: str, text: str) -> None:
    """Write ``python/apps/<app_name>/.env`` under a checkout root."""
    app_dir = root / "python" / "apps" / app_name
    app_dir.mkdir(parents=True)
    (app_dir / ".env").write_text(text, encoding="utf-8")


def test_app_file_overrides_the_root_file(checkout_root: Path) -> None:
    """A shared key in the app file wins over the same key in the root file."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "REDIS__HOST=from-app\n")
    assert load_redis_config(app_name="billing_api").HOST == "from-app"


def test_process_environment_overrides_both_files(
    checkout_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An exported value wins over the app file and the root file."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "REDIS__HOST=from-app\n")
    monkeypatch.setenv("REDIS__HOST", "from-process")
    assert load_redis_config(app_name="billing_api").HOST == "from-process"


def test_missing_app_file_falls_back_to_the_root_file(checkout_root: Path) -> None:
    """An app with no .env still reads the shared root file."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    assert load_redis_config(app_name="billing_api").HOST == "from-root"


def test_app_file_is_enough_when_the_root_file_is_absent(checkout_root: Path) -> None:
    """Discovery still reads the app file when the root .env is missing."""
    _checkout_app_env(checkout_root, "billing_api", "REDIS__HOST=from-app\n")
    assert load_redis_config(app_name="billing_api").HOST == "from-app"


def test_app_file_keeps_a_root_key_it_does_not_override(checkout_root: Path) -> None:
    """An app file that omits a shared key still inherits that key from the root file."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "SERVER__PORT=8081\n")
    assert load_redis_config(app_name="billing_api").HOST == "from-root"


def test_omitted_app_name_ignores_the_app_file(checkout_root: Path) -> None:
    """Alembic and other non-app callers do not pick up an app override."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "REDIS__HOST=from-app\n")
    assert load_redis_config().HOST == "from-root"


def test_explicit_env_file_ignores_discovered_files(
    checkout_root: Path,
    tmp_path: Path,
) -> None:
    """A caller path replaces discovery of both the root file and the app file."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "REDIS__HOST=from-app\n")
    chosen = tmp_path / "chosen.env"
    chosen.write_text("REDIS__HOST=from-chosen\n", encoding="utf-8")
    loaded = load_redis_config(app_name="billing_api", env_file=chosen)
    assert loaded.HOST == "from-chosen"


def test_two_apps_bind_different_ports_from_their_own_files(checkout_root: Path) -> None:
    """Unprefixed SERVER__PORT stays per app because each process reads its own file."""
    (checkout_root / ".env").write_text("ENV=local\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "SERVER__PORT=8081\n")
    _checkout_app_env(checkout_root, "people_api", "SERVER__PORT=8082\n")
    assert create_server_config("billing_api").PORT == 8081
    assert create_server_config("people_api").PORT == 8082


def test_logger_root_default_yields_to_the_app_file(checkout_root: Path) -> None:
    """Root LOGGER__* is a default. The app file may raise or lower that level."""
    (checkout_root / ".env").write_text("LOGGER__MIN_LOG_LEVEL=warning\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "LOGGER__MIN_LOG_LEVEL=debug\n")
    assert create_logger_config("billing_api").MIN_LOG_LEVEL.value == "debug"
    assert create_logger_config("people_api").MIN_LOG_LEVEL.value == "warning"


def test_app_file_overrides_the_feature_flags_database_name(checkout_root: Path) -> None:
    """The FastAPI app file is the documented home of POSTGRES__FEATURE_FLAGS__DATABASE."""
    (checkout_root / ".env").write_text(
        "\n".join(
            [
                "POSTGRES__HOST=127.0.0.1",
                "POSTGRES__USER=app",
                "POSTGRES__PASSWORD=s3cret",
                "POSTGRES__FEATURE_FLAGS__DATABASE=from_root",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    _checkout_app_env(
        checkout_root,
        "billing_api",
        "POSTGRES__FEATURE_FLAGS__DATABASE=from_app\n",
    )
    loaded = create_postgres_config("feature_flags", app_name="billing_api")
    assert loaded.DATABASE == "from_app"


def test_postgres_without_app_name_reads_the_root_database_fallback(
    checkout_root: Path,
) -> None:
    """Alembic omits app_name, so the root inventory line remains the source."""
    (checkout_root / ".env").write_text(
        "\n".join(
            [
                "POSTGRES__HOST=127.0.0.1",
                "POSTGRES__USER=app",
                "POSTGRES__PASSWORD=s3cret",
                "POSTGRES__FEATURE_FLAGS__DATABASE=from_root",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    _checkout_app_env(
        checkout_root,
        "billing_api",
        "POSTGRES__FEATURE_FLAGS__DATABASE=from_app\n",
    )
    assert create_postgres_config("feature_flags").DATABASE == "from_root"


def test_postgres_keeps_the_root_database_when_the_app_file_omits_it(
    checkout_root: Path,
) -> None:
    """An app file that does not name the database still inherits the root fallback."""
    (checkout_root / ".env").write_text(
        "\n".join(
            [
                "POSTGRES__HOST=127.0.0.1",
                "POSTGRES__USER=app",
                "POSTGRES__PASSWORD=s3cret",
                "POSTGRES__FEATURE_FLAGS__DATABASE=from_root",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    _checkout_app_env(checkout_root, "billing_api", "SERVER__PORT=8081\n")
    loaded = create_postgres_config("feature_flags", app_name="billing_api")
    assert loaded.DATABASE == "from_root"


def test_feature_flag_loader_reads_the_app_file(checkout_root: Path) -> None:
    """FEATURE_FLAG__CACHE_TTL_SECONDS in the app file overrides a root value."""
    (checkout_root / ".env").write_text("FEATURE_FLAG__CACHE_TTL_SECONDS=30\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "FEATURE_FLAG__CACHE_TTL_SECONDS=12\n")
    loaded = load_feature_flag_config(app_name="billing_api")
    assert loaded.CACHE_TTL_SECONDS == 12


def test_app_resource_loader_reads_the_app_file(checkout_root: Path) -> None:
    """An app-owned model reads ``<RESOURCE>__*`` from the discovered app file."""
    (checkout_root / ".env").write_text("GITHUB__LIMIT=2\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "github_report", "GITHUB__LIMIT=9\n")
    loaded = load_app_resource(_Widget, "github_report", "GITHUB")
    assert loaded.LIMIT == 9


def test_image_layout_app_file_is_discovered(image_root: Path) -> None:
    """An image root keeps apps beside packages, not under python/apps."""
    (image_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    app_dir = image_root / "apps" / "billing_api"
    app_dir.mkdir(parents=True)
    (app_dir / ".env").write_text("REDIS__HOST=from-image\n", encoding="utf-8")
    assert load_redis_config(app_name="billing_api").HOST == "from-image"


def test_checkout_app_file_wins_over_an_image_layout_file(checkout_root: Path) -> None:
    """When both layouts exist, the checkout path is the one that counts."""
    (checkout_root / ".env").write_text("REDIS__HOST=from-root\n", encoding="utf-8")
    _checkout_app_env(checkout_root, "billing_api", "REDIS__HOST=from-checkout\n")
    image_dir = checkout_root / "apps" / "billing_api"
    image_dir.mkdir(parents=True)
    (image_dir / ".env").write_text("REDIS__HOST=from-image\n", encoding="utf-8")
    assert load_redis_config(app_name="billing_api").HOST == "from-checkout"
