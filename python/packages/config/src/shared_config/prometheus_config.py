"""Configuration for the Prometheus scrape endpoint."""

from pathlib import Path

from pydantic import BaseModel

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_model


class PrometheusConfig(BaseModel):
    """Settings for ``GET /metrics``.

    The scrape path is not a field on this model. ``METRICS_ENDPOINT``,
    ``LIVEZ_ENDPOINT``, and ``READYZ_ENDPOINT`` live in ``infrastructure_paths``
    so a ``.env`` typo cannot rename them. Schema inclusion is not here either:
    the scrape path is never marked ``include_in_schema``. The gzip flag is
    unprefixed because every app in one deployment uses the same choice.

    Attributes:
        SHOULD_GZIP: Whether to gzip when the client sends ``Accept-Encoding``.
            Defaults to ``False``: the library prefers CPU over extra bandwidth.
    """

    SHOULD_GZIP: bool = False


def load_prometheus_config(
    *,
    app_name: str | None = None,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> PrometheusConfig:
    """Load ``PROMETHEUS__SHOULD_GZIP``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name when an app process may override the shared
            gzip flag. Omit it for a caller that should read only the root file.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and, when ``app_name`` is set, the app ``.env``. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated scrape settings. Unset means gzip stays off.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If the value is not a boolean.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_model(
        PrometheusConfig,
        env_prefix="PROMETHEUS__",
        env_file=env_file,
        app_name=app_name,
    )
