"""Configuration for structured logging of one app process."""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_model


class LogLevel(StrEnum):
    """Log levels accepted by structlog.

    These are exactly structlog's canonical level names, i.e. the values of
    ``structlog._log_levels.LEVEL_TO_NAME``. structlog's ``NAME_TO_LEVEL`` map also
    accepts ``warn``, ``exception`` and ``notset``, but those are aliases rather than
    distinct levels and are deliberately not offered here.

    The enum is declared without importing structlog so that the config package stays
    free of runtime dependencies on the logging implementation.
    """

    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class LoggerConfig(BaseModel):
    """Logging configuration for one app.

    ``LogManager`` applies ``MIN_LOG_LEVEL`` only. Whether uvicorn access lines
    are installed is a composition-root decision in that app. The root env file may
    set ``LOGGER__*`` defaults. An app env file overrides those defaults so one
    local process can run at debug while another stays at info.

    Attributes:
        MIN_LOG_LEVEL: Lowest severity that will be emitted. Records below this level
            are discarded before any processor runs.
        ENABLE_UVICORN_ACCESS_LOGS: When true (uvicorn's default), ``uvicorn.access``
            is bridged into a ``context="uvicorn.access"`` child as JSON. When
            false, ``uvicorn.run(..., access_log=False)`` and no access lines
            are emitted.
    """

    MIN_LOG_LEVEL: LogLevel = LogLevel.INFO
    ENABLE_UVICORN_ACCESS_LOGS: bool = True


def create_logger_config(
    app_name: str,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> LoggerConfig:
    """Load ``LOGGER__*`` for ``app_name``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name, such as ``billing_api``. Selects the app
            ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated logger settings. Unset fields keep the defaults (``info``, access
        logs on).

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If a value is not a known level or a boolean.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_model(LoggerConfig, env_prefix="LOGGER__", env_file=env_file, app_name=app_name)
