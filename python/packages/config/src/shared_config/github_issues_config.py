"""Settings for listing issues of one GitHub repository."""

from pathlib import Path
from typing import Final, Self

from pydantic import BaseModel, Field, HttpUrl, model_validator

from shared_config.loading import DISCOVER_ENV_FILES, DiscoverEnvFiles, load_app_resource

_GITHUB_HOST: Final = "github.com"
_REPO_PATH_SEGMENTS: Final = 2
_RESOURCE: Final = "GITHUB"


class GithubIssuesConfig(BaseModel):
    """Which repository to read, and how many issues to keep.

    Connection settings live on
    :class:`~shared_config.github_connection_config.GithubConnectionConfig`.
    Scratch space for a CSV stays in the app that writes the file.

    Attributes:
        REPO_URL: Browser URL of the repository, e.g. ``https://github.com/pallets/flask``.
            A URL rather than ``owner/name`` because that is what a human copies from the
            address bar. ``OWNER`` and ``REPO`` are derived from it.
        MAX_ISSUES: How many issues to keep after pull requests are skipped. Pagination
            stops once this many issues are in hand.
        MAX_PAGES: How many GitHub issue pages to request. Each page holds up to 100
            mixed issues and pull requests. The fetch stops at this many pages even
            when fewer than ``MAX_ISSUES`` real issues have been kept. The range is
            1-10 so a typo cannot walk a large repository.
    """

    REPO_URL: HttpUrl = HttpUrl("https://github.com/pallets/flask")
    MAX_ISSUES: int = Field(default=180, ge=1, le=1000)
    MAX_PAGES: int = Field(default=10, ge=1, le=10)

    @model_validator(mode="after")
    def _require_repository_url(self) -> Self:
        """Reject URLs that do not point at exactly one GitHub repository.

        Returns:
            The validated model.

        Raises:
            ValueError: If the host is not ``github.com``, or the path is not
                ``owner/name``.
        """
        if self.REPO_URL.host != _GITHUB_HOST:
            raise ValueError(f"GITHUB__REPO_URL must point at {_GITHUB_HOST}.")
        if len(self._path_segments()) != _REPO_PATH_SEGMENTS:
            raise ValueError(
                "GITHUB__REPO_URL must name an owner and a repository, "
                f"e.g. https://{_GITHUB_HOST}/pallets/flask."
            )
        return self

    @property
    def OWNER(self) -> str:
        """The repository owner's login, as the GitHub API expects it.

        Returns:
            The first path segment of ``REPO_URL``.
        """
        return self._path_segments()[0]

    @property
    def REPO(self) -> str:
        """The repository name, as the GitHub API expects it.

        Returns:
            The second path segment of ``REPO_URL``.
        """
        return self._path_segments()[1]

    def _path_segments(self) -> list[str]:
        """Split the URL path into its non-empty segments.

        A trailing slash (``https://github.com/pallets/flask/``) is a common copy-paste
        artefact and yields the same two segments.

        Returns:
            The path segments, in order.
        """
        path = self.REPO_URL.path or ""
        return [segment for segment in path.split("/") if segment]


def load_github_issues_config(
    app_name: str,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> GithubIssuesConfig:
    """Load ``GITHUB__REPO_URL``, ``GITHUB__MAX_ISSUES``, and ``GITHUB__MAX_PAGES``.

    Discovery reads the chosen env files from disk.

    Args:
        app_name: App directory name, such as ``github_issues``. Selects the app
            ``.env`` during discovery.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        Validated issue-listing settings. Unset fields keep the demo defaults.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If a value is invalid.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    return load_app_resource(GithubIssuesConfig, app_name, _RESOURCE, env_file=env_file)
