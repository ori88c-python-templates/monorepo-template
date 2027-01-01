"""S3-compatible object-storage client.

Apps that do not talk to S3 or MinIO do not depend on this package. ``boto3``
stays here so it is not pulled into every app.
"""

from s3_client.s3_api import S3Api
from s3_client.s3_client import S3Client

__all__ = [
    "S3Api",
    "S3Client",
]
