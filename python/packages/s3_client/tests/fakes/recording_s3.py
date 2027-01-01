"""Boto3 double and config factory for the S3 client tests."""

from pathlib import Path
from typing import Final, NamedTuple

from botocore.exceptions import ClientError
from pydantic import SecretStr

from shared_config import ObjectStorageConfig


class Download(NamedTuple):
    """One recorded download.

    Attributes:
        bucket: Source bucket.
        key: Object key.
        filename: Local path the client was asked to write.
    """

    bucket: str
    key: str
    filename: str


class Upload(NamedTuple):
    """One recorded upload.

    Attributes:
        filename: Local path the client was asked to read.
        bucket: Destination bucket.
        key: Object key.
    """

    filename: str
    bucket: str
    key: str


class RecordingS3:
    """Boto3 double that records head, create, upload, and download calls."""

    def __init__(self, error: ClientError | None = None) -> None:
        """Start with no calls.

        Args:
            error: When set, ``create_bucket`` raises it.
        """
        self.error: Final = error
        self.headed: Final[list[dict[str, object]]] = []
        self.created: Final[list[dict[str, object]]] = []
        self.uploads: Final[list[Upload]] = []
        self.downloads: Final[list[Download]] = []
        self.closed = False

    def head_bucket(self, **kwargs: object) -> None:
        """Record the head call.

        Args:
            **kwargs: The boto3 keyword arguments.
        """
        self.headed.append(kwargs)

    def create_bucket(self, **kwargs: object) -> None:
        """Record the create call, then maybe fail.

        Args:
            **kwargs: The boto3 keyword arguments.
        """
        self.created.append(kwargs)
        if self.error is not None:
            raise self.error

    def upload_file(self, filename: str, bucket: str, key: str) -> None:
        """Record the upload call.

        Args:
            filename: Local path.
            bucket: Destination bucket.
            key: Object key.
        """
        self.uploads.append(Upload(filename, bucket, key))

    def download_file(self, bucket: str, key: str, filename: str) -> None:
        """Record the download and write a marker byte.

        Args:
            bucket: Source bucket.
            key: Object key.
            filename: Local path.
        """
        self.downloads.append(Download(bucket, key, filename))
        Path(filename).write_bytes(b"csv")

    def close(self) -> None:
        """Record that shutdown closed this object."""
        self.closed = True


def storage_config(**overrides: object) -> ObjectStorageConfig:
    """Build a storage config with the required keys.

    Args:
        **overrides: Fields that replace the defaults.

    Returns:
        A valid config unless an override makes it invalid.
    """
    values: dict[str, object] = {
        "ACCESS_KEY_ID": SecretStr("key"),
        "SECRET_ACCESS_KEY": SecretStr("secret"),
    }
    values.update(overrides)
    return ObjectStorageConfig.model_validate(values)


def client_error(code: str) -> ClientError:
    """Build a ``ClientError`` with ``code``.

    Args:
        code: The S3 error code.

    Returns:
        An error the client can inspect.
    """
    return ClientError(
        {
            "Error": {"Code": code, "Message": code},
            "ResponseMetadata": {
                "RequestId": "req",
                "HostId": "host",
                "HTTPStatusCode": 409,
                "HTTPHeaders": {},
                "RetryAttempts": 0,
            },
        },
        "CreateBucket",
    )
