"""``upload_file`` writes the local path through the injected boto3 client."""

from pathlib import Path

from recording_s3 import RecordingS3, Upload, storage_config

from s3_client import S3Client
from shared_log_manager import LogManager


def test_upload_file_uses_the_injected_client(
    tmp_path: Path,
    log_manager: LogManager,
) -> None:
    """The injected client receives the local path, bucket, and object key."""
    recording = RecordingS3()
    client = S3Client(
        storage_config(),
        log_manager.get_child_logger("S3Client"),
        s3=recording,
    )
    source = tmp_path / "raw.csv"
    source.write_bytes(b"csv")
    client.start()
    try:
        client.upload_file(source, "github-raw", "issues/a.csv")
    finally:
        client.stop()

    assert recording.uploads == [Upload(str(source), "github-raw", "issues/a.csv")]
