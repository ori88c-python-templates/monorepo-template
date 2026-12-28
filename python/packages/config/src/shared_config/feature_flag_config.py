"""Cache TTL for feature-flag reads. The flag table lives in a database package."""

from pathlib import Path

from pydantic import BaseModel, Field

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_model


class FeatureFlagConfig(BaseModel):
    """Settings for feature-flag reads and the Redis cache in front of them.

    The FastAPI app that uses flags owns ``FEATURE_FLAG__CACHE_TTL_SECONDS``. An
    app that has no flags does not call :func:`load_feature_flag_config`.

    Attributes:
        CACHE_TTL_SECONDS: How long a flag stays in Redis after a database load
            or a write. Defaults to three hundred (five minutes). Values below
            one are rejected because Redis ``SET EX`` takes an integer number of
            seconds, and zero would mean "no expiry".
    """

    CACHE_TTL_SECONDS: int = Field(default=300, ge=1)


def load_feature_flag_config(
    *,
    app_name: str | None = None,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> FeatureFlagConfig:
    """Load ``FEATURE_FLAG__CACHE_TTL_SECONDS``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name when the FastAPI process should read its own
            env file. Omit it to read only the root file.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and, when ``app_name`` is set, the app ``.env``. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated TTL settings. Unset means five minutes.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If the TTL is below one second.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_model(
        FeatureFlagConfig,
        env_prefix="FEATURE_FLAG__",
        env_file=env_file,
        app_name=app_name,
    )
