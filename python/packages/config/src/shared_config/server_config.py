"""Bind address for one app process."""

from pathlib import Path

from pydantic import BaseModel, Field

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_model


class ServerConfig(BaseModel):
    """Bind address of one application's HTTP server.

    ``PORT`` has no default: a missing ``SERVER__PORT`` fails at startup instead of
    colliding on 8080. Each HTTP app keeps that value in its own env file.

    Attributes:
        HOST: Interface to bind to. Defaults to ``0.0.0.0`` so the process is
            reachable from outside its container.
        PORT: TCP port to listen on. Required. Constrained to the valid port range.
    """

    # S104: binding to all interfaces is required, not accidental. A container's service has to
    # be reachable from outside its network namespace; exposure is controlled at the network layer.
    HOST: str = Field(default="0.0.0.0", min_length=1)  # noqa: S104
    PORT: int = Field(ge=1, le=65535)


def create_server_config(
    app_name: str,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> ServerConfig:
    """Load ``SERVER__*`` for ``app_name``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name, such as ``billing_api``. Selects the app
            ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated bind settings for that app.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If ``PORT`` is missing or a value is invalid.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_model(ServerConfig, env_prefix="SERVER__", env_file=env_file, app_name=app_name)
