"""Deployment environment. One value for every process in this monorepo."""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_model


class Environment(StrEnum):
    """The deployment environment the process is running in.

    ``LOCAL`` is a developer machine, as distinct from ``DEV``, which is a shared
    deployed environment.
    """

    LOCAL = "local"
    DEV = "dev"
    STAGING = "staging"
    PROD = "prod"

    def include_probes_in_schema(self) -> bool:
        """Whether Kubernetes probe routes are part of the generated schema.

        Local and shared-dev include them so a developer-facing schema lists the
        probes. Staging and production omit them: kubelet is the only caller, and
        the paths are not product API. FastAPI reads this for OpenAPI. FastMCP
        reads it for the same route flag. ``GET /metrics`` is never included.

        Returns:
            True when this environment is ``local`` or ``dev``.
        """
        return self in (Environment.LOCAL, Environment.DEV)


class _EnvironmentFile(BaseModel):
    """The single ``ENV`` variable.

    This is not a nested ``ENVIRONMENT__ENV`` block. Both polyrepos use ``ENV``.
    """

    ENV: Environment = Environment.DEV


def load_environment(
    *,
    app_name: str | None = None,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> Environment:
    """Load ``ENV``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name when an app process may override ``ENV``.
            Omit it for a caller that should read only the root file.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and, when ``app_name`` is set, the app ``.env``. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        The deployment environment. Unset means ``dev``.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If ``ENV`` is not one of the four names.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    loaded = load_model(_EnvironmentFile, env_prefix="", env_file=env_file, app_name=app_name)
    return loaded.ENV
