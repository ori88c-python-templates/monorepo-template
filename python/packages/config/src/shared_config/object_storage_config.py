"""Connection settings for an S3-compatible object store."""

from pathlib import Path
from typing import Final

from pydantic import BaseModel, Field, HttpUrl, SecretStr

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_app_resource

_AWS_US_EAST_1: Final = "us-east-1"
_RESOURCE: Final = "OBJECT_STORAGE"


class ObjectStorageConfig(BaseModel):
    """Endpoint, credentials, region, and addressing style for S3 or MinIO.

    Bucket names belong to the app that owns those buckets. An unset endpoint
    means AWS. MinIO sets the endpoint and turns path-style addressing on.

    Attributes:
        ENDPOINT_URL: S3 API endpoint, including the scheme. ``None`` uses the AWS
            endpoint for ``REGION``.
        ACCESS_KEY_ID: Access key. Required, and never logged.
        SECRET_ACCESS_KEY: Secret key. Required, and never logged.
        REGION: SDK region. ``us-east-1`` is the AWS default and the region MinIO
            accepts without a location constraint.
        USE_PATH_STYLE: Address buckets as ``endpoint/bucket/key``. MinIO needs this.
            AWS virtual-hosted addressing leaves it false.
    """

    ENDPOINT_URL: HttpUrl | None = None
    ACCESS_KEY_ID: SecretStr
    SECRET_ACCESS_KEY: SecretStr
    REGION: str = Field(default=_AWS_US_EAST_1, min_length=1)
    USE_PATH_STYLE: bool = False


def load_object_storage_config(
    app_name: str,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> ObjectStorageConfig:
    """Load ``OBJECT_STORAGE__*`` connection fields for ``app_name``.

    Discovery reads the chosen env files from disk. Bucket-name keys under the
    same prefix are ignored here because this model does not name them.

    Args:
        app_name: App directory name, such as ``github_issues``. Selects the app
            ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated connection settings.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If a required field is missing or a value is invalid.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_app_resource(ObjectStorageConfig, app_name, _RESOURCE, env_file=env_file)
