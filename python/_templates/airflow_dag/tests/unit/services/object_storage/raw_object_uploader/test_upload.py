"""The raw upload key is stable, and only a successful upload deletes the file."""

from pathlib import Path
from typing import Final, NamedTuple

import pytest

from app.services import RawObjectUploader
from shared_log_manager import LogManager


class _Upload(NamedTuple):
    """One recorded upload destination.

    The bucket and the key are both strings, so the record names which is which.

    Attributes:
        bucket: Destination bucket.
        key: Object key.
    """

    bucket: str
    key: str


class _S3:
    """Records uploads and can fail one."""

    def __init__(self, fail: bool = False) -> None:
        """Start with no uploads.

        Args:
            fail: When true, ``upload_file`` raises.
        """
        self.fail: Final = fail
        self.uploads: Final[list[_Upload]] = []

    def upload_file(self, _path: Path, bucket: str, key: str) -> None:
        """Record the destination, then maybe fail.

        Args:
            _path: Ignored.
            bucket: Destination bucket.
            key: Object key.
        """
        self.uploads.append(_Upload(bucket, key))
        if self.fail:
            raise RuntimeError("boom")


def _uploader(log_manager: LogManager, s3: _S3, run_id: str) -> RawObjectUploader:
    """Build an uploader for pallets/flask and ``run_id``.

    Args:
        log_manager: Source of the child logger.
        s3: Injected client.
        run_id: Airflow run id, sanitized into the key.

    Returns:
        The uploader under test.
    """
    return RawObjectUploader(
        s3,  # pyright: ignore[reportArgumentType]
        "github-raw",
        "pallets",
        "flask",
        run_id,
        log_manager.get_child_logger("RawObjectUploader"),
    )


def test_the_key_replaces_unsafe_run_id_characters(
    tmp_path: Path,
    log_manager: LogManager,
) -> None:
    """Colons and plus signs in the run id become hyphens. The directory stays."""
    csv_path = tmp_path / "issues.csv"
    csv_path.write_text("h\n", encoding="utf-8")
    s3 = _S3()
    uploader = _uploader(log_manager, s3, "manual__2026-12-03T10:00:00+00:00")

    stored = uploader.upload(csv_path)

    assert stored == {
        "bucket": "github-raw",
        "key": "issues/pallets-flask/manual__2026-12-03T10-00-00-00-00.csv",
    }
    assert csv_path.exists() is False
    assert tmp_path.is_dir()


def test_a_failed_upload_leaves_the_file(tmp_path: Path, log_manager: LogManager) -> None:
    """The CSV remains when the client raises."""
    csv_path = tmp_path / "issues.csv"
    csv_path.write_text("h\n", encoding="utf-8")
    uploader = _uploader(log_manager, _S3(fail=True), "run")

    with pytest.raises(RuntimeError, match="boom"):
        uploader.upload(csv_path)

    assert csv_path.read_text(encoding="utf-8") == "h\n"
