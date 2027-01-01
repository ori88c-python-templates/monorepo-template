"""The boto3 operations :class:`~s3_client.s3_client.S3Client` uses."""

from typing import Protocol


class S3Api(Protocol):
    """The boto3 operations this client uses.

    A protocol rather than the generated client type: ``boto3.client`` has no usable
    return type, and tests inject a double that is not that class.
    """

    def head_bucket(self, **kwargs: object) -> object:
        """Check that a bucket exists.

        Args:
            **kwargs: Boto3 arguments. This client passes ``Bucket``.
        """
        ...

    def create_bucket(self, **kwargs: object) -> object:
        """Create a bucket.

        Args:
            **kwargs: Boto3 arguments. ``us-east-1`` omits ``CreateBucketConfiguration``.
        """
        ...

    def upload_file(self, filename: str, bucket: str, key: str) -> object:
        """Upload a local file.

        Args:
            filename: Local path.
            bucket: Destination bucket.
            key: Object key.
        """
        ...

    def download_file(self, bucket: str, key: str, filename: str) -> object:
        """Download an object onto a local path.

        Args:
            bucket: Source bucket.
            key: Object key.
            filename: Local path.
        """
        ...

    def close(self) -> None:
        """Release the client."""
        ...
