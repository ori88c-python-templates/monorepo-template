"""``stop`` before ``start`` keeps an injected client in place."""

from recording_s3 import RecordingS3, storage_config

from s3_client import S3Client
from shared_log_manager import LogManager


def test_stop_before_start_leaves_the_injected_client(log_manager: LogManager) -> None:
    """``stop`` before ``start`` does not drop the double, so ``start`` still uses it."""
    recording = RecordingS3()
    client = S3Client(storage_config(), log_manager.get_child_logger("S3Client"), s3=recording)

    client.stop()
    assert recording.closed is False

    client.start()
    try:
        client.create_bucket("github-raw")
    finally:
        client.stop()

    assert recording.created == [{"Bucket": "github-raw"}]
    assert recording.closed is True
