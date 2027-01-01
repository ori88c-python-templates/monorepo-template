"""The running MinIO a roundtrip test talks to."""

from typing import NamedTuple


class MinioStore(NamedTuple):
    """One running MinIO and the credentials the client uses.

    Attributes:
        endpoint: S3 API URL, including the scheme.
        access_key: Access key the container was started with.
        secret_key: Secret key the container was started with.
    """

    endpoint: str
    access_key: str
    secret_key: str
