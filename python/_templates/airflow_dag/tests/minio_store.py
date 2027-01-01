"""The running MinIO a factory or DAG test talks to."""

from typing import NamedTuple


class MinioStore(NamedTuple):
    """One running MinIO and the bucket names the tasks use.

    Attributes:
        endpoint: S3 API URL, including the scheme.
        access_key: Access key the container was started with.
        secret_key: Secret key the container was started with.
        raw_bucket: Bucket the fetch task uploads to.
        processed_bucket: Bucket the aggregate task uploads to.
    """

    endpoint: str
    access_key: str
    secret_key: str
    raw_bucket: str
    processed_bucket: str
