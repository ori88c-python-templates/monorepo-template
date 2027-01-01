"""``head_bucket`` asks the injected boto3 client whether the bucket exists."""

from recording_s3 import RecordingS3, storage_config

from s3_client import S3Client
from shared_log_manager import LogManager


def test_head_bucket_uses_the_injected_client(log_manager: LogManager) -> None:
    """The started client forwards the bucket name to ``head_bucket``."""
    recording = RecordingS3()
    client = S3Client(storage_config(), log_manager.get_child_logger("S3Client"), s3=recording)
    client.start()
    try:
        client.head_bucket("github-raw")
    finally:
        client.stop()

    assert recording.headed == [{"Bucket": "github-raw"}]
