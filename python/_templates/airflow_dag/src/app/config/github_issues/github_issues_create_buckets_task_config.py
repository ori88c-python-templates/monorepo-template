"""Configuration for the create-buckets task of the GitHub-issues DAG."""

from pathlib import Path

from pydantic import BaseModel

from app.config.app_consts import APP_NAME
from app.config.object_storage_buckets_config import (
    ObjectStorageBucketsConfig,
    load_object_storage_buckets_config,
)
from shared_config import (
    Environment,
    LoggerConfig,
    ObjectStorageConfig,
    create_logger_config,
    load_environment,
    load_object_storage_config,
    validate_logger_for_environment,
)
from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles


class CreateBucketsTaskConfig(BaseModel):
    """Settings the create-buckets task reads from the layered env files.

    Attributes:
        ENV: The deployment environment.
        logger: Structured logging settings.
        object_storage: S3 or MinIO connection settings.
        buckets: Raw and processed bucket names.
    """

    ENV: Environment
    logger: LoggerConfig
    object_storage: ObjectStorageConfig
    buckets: ObjectStorageBucketsConfig


def load_create_buckets_task_config(
    app_name: str = APP_NAME,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> CreateBucketsTaskConfig:
    """Load the create-buckets task settings from the layered env files.

    Args:
        app_name: App directory name. Selects the app ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only.

    Returns:
        Validated settings. The production logging rule has already run.

    Raises:
        ValueError: If ``ENV`` is ``prod`` and logging is debug.
    """
    config = CreateBucketsTaskConfig(
        ENV=load_environment(app_name=app_name, env_file=env_file),
        logger=create_logger_config(app_name, env_file=env_file),
        object_storage=load_object_storage_config(app_name, env_file=env_file),
        buckets=load_object_storage_buckets_config(app_name, env_file=env_file),
    )
    validate_logger_for_environment(config.ENV, config.logger, app_name=app_name)
    return config
