"""Bucket names this app owns. Connection settings live in ``shared_config``."""

import re
from pathlib import Path
from typing import Final, Self

from pydantic import BaseModel, model_validator

from app.config.app_consts import APP_NAME
from shared_config import load_app_resource
from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles

_BUCKET_NAME: Final = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_RESOURCE: Final = "OBJECT_STORAGE"


class ObjectStorageBucketsConfig(BaseModel):
    """Raw and processed bucket names for the GitHub-issues DAG.

    Attributes:
        RAW_BUCKET: Bucket the fetch task uploads the issues CSV to.
        PROCESSED_BUCKET: Bucket the aggregate task uploads its result to.
    """

    RAW_BUCKET: str = "github-raw"
    PROCESSED_BUCKET: str = "github-processed"

    @model_validator(mode="after")
    def _validate_bucket_names(self) -> Self:
        """Reject bucket names S3 and MinIO will not accept.

        Returns:
            The validated model.

        Raises:
            ValueError: If either bucket name is not a DNS-compatible S3 name.
        """
        self._validate_bucket("OBJECT_STORAGE__RAW_BUCKET", self.RAW_BUCKET)
        self._validate_bucket("OBJECT_STORAGE__PROCESSED_BUCKET", self.PROCESSED_BUCKET)
        return self

    @staticmethod
    def _validate_bucket(env_name: str, bucket: str) -> None:
        """Reject one bucket name.

        Args:
            env_name: Environment variable named in the error, so the failure points
                at the setting a person can change.
            bucket: The candidate name.

        Raises:
            ValueError: If ``bucket`` is not three to sixty-three characters of
                lowercase letters, digits, dots, and hyphens.
        """
        has_bucket_shape = _BUCKET_NAME.fullmatch(bucket) is not None
        has_consecutive_dots = ".." in bucket
        is_valid_bucket = has_bucket_shape and not has_consecutive_dots
        if not is_valid_bucket:
            raise ValueError(
                f"{env_name} must be a lowercase S3 bucket name, "
                "3-63 characters, without consecutive dots."
            )


def load_object_storage_buckets_config(
    app_name: str = APP_NAME,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> ObjectStorageBucketsConfig:
    """Load ``OBJECT_STORAGE__RAW_BUCKET`` and ``OBJECT_STORAGE__PROCESSED_BUCKET``.

    Args:
        app_name: App directory name. Selects the app ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only.

    Returns:
        Validated bucket names. Unset fields keep the demo defaults.
    """
    return load_app_resource(
        ObjectStorageBucketsConfig,
        app_name,
        _RESOURCE,
        env_file=env_file,
    )
