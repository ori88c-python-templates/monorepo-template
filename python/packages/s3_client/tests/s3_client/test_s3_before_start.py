"""A bucket call before ``start`` is refused."""

import pytest
from recording_s3 import RecordingS3, storage_config

from s3_client import S3Client
from shared_log_manager import LogManager


def test_bucket_call_before_start_raises(log_manager: LogManager) -> None:
    """``create_bucket`` cannot run until ``start`` has built or kept a client."""
    recording = RecordingS3()
    client = S3Client(storage_config(), log_manager.get_child_logger("S3Client"), s3=recording)

    with pytest.raises(RuntimeError, match="start"):
        client.create_bucket("github-raw")
