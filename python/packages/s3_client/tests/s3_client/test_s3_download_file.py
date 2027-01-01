"""``download_file`` writes the object through the injected boto3 client."""

from pathlib import Path

from recording_s3 import Download, RecordingS3, storage_config

from s3_client import S3Client
from shared_log_manager import LogManager


def test_download_file_uses_the_injected_client(
    tmp_path: Path,
    log_manager: LogManager,
) -> None:
    """The bytes land on the requested path and the injected client is the one called."""
    recording = RecordingS3()
    client = S3Client(
        storage_config(),
        log_manager.get_child_logger("S3Client"),
        s3=recording,
    )
    destination = tmp_path / "raw.csv"
    client.start()
    try:
        client.download_file("github-raw", "issues/a.csv", destination)
    finally:
        client.stop()

    assert destination.read_bytes() == b"csv"
    assert recording.downloads == [Download("github-raw", "issues/a.csv", str(destination))]
