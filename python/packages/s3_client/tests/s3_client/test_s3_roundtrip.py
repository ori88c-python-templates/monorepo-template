"""Create a bucket on MinIO, write an object, and read it back."""

from pathlib import Path
from typing import Final

import pytest
from minio_store import MinioStore
from pydantic import SecretStr

from s3_client import S3Client
from shared_config import ObjectStorageConfig
from shared_log_manager import LogManager

pytestmark = pytest.mark.integration

_BUCKET: Final = "github-raw"
_KEY: Final = "issues/probe.bin"
_BODY: Final = b"csv-bytes"


def test_create_upload_and_download_roundtrip(
    tmp_path: Path,
    log_manager: LogManager,
    minio_store: MinioStore,
) -> None:
    """The bucket can be created twice, and the downloaded bytes match the upload."""
    config = ObjectStorageConfig.model_validate(
        {
            "ENDPOINT_URL": minio_store.endpoint,
            "ACCESS_KEY_ID": SecretStr(minio_store.access_key),
            "SECRET_ACCESS_KEY": SecretStr(minio_store.secret_key),
            "USE_PATH_STYLE": True,
        }
    )
    source = tmp_path / "object.bin"
    source.write_bytes(_BODY)
    destination = tmp_path / "back.bin"
    client = S3Client(config, log_manager.get_child_logger("S3Client"))
    client.start()
    try:
        client.create_bucket(_BUCKET)
        client.create_bucket(_BUCKET)
        client.upload_file(source, _BUCKET, _KEY)
        client.download_file(_BUCKET, _KEY, destination)
    finally:
        client.stop()

    assert destination.read_bytes() == _BODY
