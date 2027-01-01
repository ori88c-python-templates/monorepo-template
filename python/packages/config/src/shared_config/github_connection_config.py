"""GitHub connection settings shared by every GitHub operation."""

from pathlib import Path
from typing import Final

from pydantic import BaseModel, Field, SecretStr

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_app_resource

_RESOURCE: Final = "GITHUB"


class GithubConnectionConfig(BaseModel):
    """How to authenticate to GitHub and how long to wait for a response.

    Search and issue listing take their own models. This one is only the
    connection: the token and the request timeout.

    Attributes:
        TOKEN: Optional personal access token. Never logged.
        REQUEST_TIMEOUT_SECONDS: httpx2 timeout for every GitHub request. ``githubkit``
            defaults to no timeout at all, which would let a stalled connection hang the
            run forever.
    """

    TOKEN: SecretStr | None = None
    REQUEST_TIMEOUT_SECONDS: int = Field(default=10, ge=1)


def load_github_connection_config(
    app_name: str,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> GithubConnectionConfig:
    """Load ``GITHUB__TOKEN`` and ``GITHUB__REQUEST_TIMEOUT_SECONDS`` for ``app_name``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name, such as ``github_report``. Selects the app
            ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated connection settings. Unset fields keep the defaults.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If a value is invalid.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_app_resource(GithubConnectionConfig, app_name, _RESOURCE, env_file=env_file)
