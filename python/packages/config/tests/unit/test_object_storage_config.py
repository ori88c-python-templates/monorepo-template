"""Object-storage credentials are required, and an app file can override the root."""

from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from shared_config import ObjectStorageConfig, load_object_storage_config


def test_both_keys_are_required() -> None:
    """A model with no credentials does not construct."""
    with pytest.raises(ValidationError):
        ObjectStorageConfig()  # pyright: ignore[reportCallIssue]


def test_empty_region_is_rejected() -> None:
    """The SDK region must name a region; a blank value is not ``us-east-1``."""
    with pytest.raises(ValidationError):
        ObjectStorageConfig(
            ACCESS_KEY_ID=SecretStr("key"),
            SECRET_ACCESS_KEY=SecretStr("secret"),
            REGION="",
        )


def test_keys_stay_secret_and_bucket_names_are_ignored() -> None:
    """Connection fields load; bucket names belong to the app model."""
    config = ObjectStorageConfig(
        ACCESS_KEY_ID=SecretStr("key"),
        SECRET_ACCESS_KEY=SecretStr("secret"),
    )

    assert "secret" not in repr(config)
    assert not hasattr(config, "RAW_BUCKET")


def test_loader_reads_connection_keys(tmp_path: Path) -> None:
    """The loader reads ``OBJECT_STORAGE__*`` connection fields from the chosen file."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\n".join(
            [
                "OBJECT_STORAGE__ENDPOINT_URL=http://127.0.0.1:9000",
                "OBJECT_STORAGE__ACCESS_KEY_ID=minioadmin",
                "OBJECT_STORAGE__SECRET_ACCESS_KEY=minioadmin",
                "OBJECT_STORAGE__USE_PATH_STYLE=true",
                "OBJECT_STORAGE__REGION=eu-west-1",
                "OBJECT_STORAGE__RAW_BUCKET=github-raw",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    loaded = load_object_storage_config("github_issues", env_file=env_file)
    assert str(loaded.ENDPOINT_URL).rstrip("/") == "http://127.0.0.1:9000"
    assert loaded.ACCESS_KEY_ID.get_secret_value() == "minioadmin"
    assert loaded.REGION == "eu-west-1"
    assert loaded.USE_PATH_STYLE is True


def test_missing_secret_is_rejected(tmp_path: Path) -> None:
    """A file that names only the access key does not construct."""
    env_file = tmp_path / ".env"
    env_file.write_text("OBJECT_STORAGE__ACCESS_KEY_ID=minioadmin\n", encoding="utf-8")
    with pytest.raises(ValidationError):
        load_object_storage_config("github_issues", env_file=env_file)


def test_app_file_overrides_the_root_endpoint(checkout_root: Path) -> None:
    """An app file may point one process at a different object store."""
    (checkout_root / ".env").write_text(
        "\n".join(
            [
                "OBJECT_STORAGE__ENDPOINT_URL=http://127.0.0.1:9000",
                "OBJECT_STORAGE__ACCESS_KEY_ID=from-root",
                "OBJECT_STORAGE__SECRET_ACCESS_KEY=from-root",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    app_dir = checkout_root / "python" / "apps" / "github_issues"
    app_dir.mkdir(parents=True)
    (app_dir / ".env").write_text(
        "OBJECT_STORAGE__ENDPOINT_URL=http://127.0.0.1:9002\n",
        encoding="utf-8",
    )
    loaded = load_object_storage_config("github_issues")
    assert str(loaded.ENDPOINT_URL).rstrip("/") == "http://127.0.0.1:9002"
    assert loaded.ACCESS_KEY_ID.get_secret_value() == "from-root"
