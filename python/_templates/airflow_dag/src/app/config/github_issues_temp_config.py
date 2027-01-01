"""Scratch directory for the issues CSV. Repository settings live in ``shared_config``."""

import tempfile
from pathlib import Path
from typing import Final

from pydantic import BaseModel, Field, field_validator

from app.config.app_consts import APP_NAME
from shared_config import load_app_resource
from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles

_TEMP_DIR_NAME: Final = "github-issues"
_DOT_SEGMENTS: Final = frozenset({".", ".."})
_RESOURCE: Final = "GITHUB_ISSUES"


def _default_temp_dir() -> str:
    """Return the process temp directory plus ``github-issues``.

    ``tempfile.gettempdir`` reads ``TEMP`` or ``TMP`` on Windows and ``TMPDIR`` or
    ``/tmp`` on Linux, at the moment the config is built.

    Returns:
        An absolute directory path.
    """
    return str(Path(tempfile.gettempdir()) / _TEMP_DIR_NAME)


class GithubIssuesTempConfig(BaseModel):
    """Directory for the temporary issues CSV.

    Attributes:
        TEMP_DIR: Directory for the temporary issues CSV. When
            ``GITHUB_ISSUES__TEMP_DIR`` is unset, this is the process temp directory
            plus ``github-issues``, chosen when the config is built. A relative value
            is resolved against the working directory at that same moment.
    """

    TEMP_DIR: str = Field(default_factory=_default_temp_dir)

    @field_validator("TEMP_DIR")
    @classmethod
    def _resolve_temp_dir(cls, value: str) -> str:
        """Return ``value`` as an absolute path after the shape checks.

        Args:
            value: The raw directory setting, or the runtime default.

        Returns:
            The absolute directory path.

        Raises:
            ValueError: If the value is blank, contains an empty segment, or contains
                ``.`` or ``..``.
        """
        cls._validate_temp_dir(value)
        path = Path(value.strip())
        is_relative = not path.is_absolute()
        if is_relative:
            path = Path.cwd() / path
        return str(path.resolve())

    @classmethod
    def _validate_temp_dir(cls, value: str) -> None:
        """Reject a temp directory whose shape S3 and the writer cannot use.

        Args:
            value: The raw directory setting, or the runtime default.

        Raises:
            ValueError: If the value is blank, contains an empty segment, or contains
                ``.`` or ``..``.
        """
        segments = _directory_segments(value)
        if not segments:
            raise ValueError("GITHUB_ISSUES__TEMP_DIR must name a directory.")
        has_empty_segment = any(segment == "" for segment in segments)
        if has_empty_segment:
            raise ValueError("GITHUB_ISSUES__TEMP_DIR must not contain empty segments.")
        has_dot_segment = any(segment in _DOT_SEGMENTS for segment in segments)
        if has_dot_segment:
            raise ValueError("GITHUB_ISSUES__TEMP_DIR must not contain '.' or '..'.")

    @property
    def TEMP_PATH(self) -> Path:
        """The absolute temp directory the CSV writer clears and writes into.

        Returns:
            ``TEMP_DIR`` as a path.
        """
        return Path(self.TEMP_DIR)


def load_github_issues_temp_config(
    app_name: str = APP_NAME,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> GithubIssuesTempConfig:
    """Load ``GITHUB_ISSUES__TEMP_DIR``.

    Args:
        app_name: App directory name. Selects the app ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only.

    Returns:
        Validated temp-directory settings. An unset value keeps the runtime default.
    """
    return load_app_resource(
        GithubIssuesTempConfig,
        app_name,
        _RESOURCE,
        env_file=env_file,
    )


def _directory_segments(value: str) -> list[str]:
    """Split a directory string into segments.

    A leading slash is the root marker, not a name. An internal ``//`` still yields
    an empty segment so the validator can reject it.

    Args:
        value: The raw directory setting.

    Returns:
        The directory segments, in order. Empty when the value is blank.
    """
    normalized = value.strip().replace("\\", "/")
    if not normalized:
        return []
    parts = normalized.rstrip("/").split("/")
    if normalized.startswith("/"):
        parts = parts[1:]
    return parts
