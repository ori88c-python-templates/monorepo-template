"""Translate GitHub search results and issue listings into records."""

from datetime import UTC, datetime
from typing import Final

from githubkit.exception import RequestFailed
from githubkit.utils import Unset
from structlog.typing import FilteringBoundLogger

from github_client.github_adapter_errors import GithubOrganizationNotFoundError
from github_client.github_client import GithubClient
from github_client.github_issue_info import GithubIssueInfo
from github_client.github_repo_info import GithubRepoInfo
from shared_config import GithubIssuesConfig, GithubSearchConfig

_ORGANIZATION_NOT_FOUND_STATUS: Final = 422


class GithubAdapter:
    """Fetch search results or repository issues through one GitHub client.

    Knows the GitHub-specific shape (search items, the 422-for-unknown-org convention,
    pull requests mixed into the issue listing) so the caller never has to.
    """

    def __init__(
        self,
        github_client: GithubClient,
        logger: FilteringBoundLogger,
    ) -> None:
        """Store the client and the injected logger.

        Args:
            github_client: Already-started client that talks to GitHub.
            logger: Child logger named after this class.
        """
        self._github_client: Final = github_client
        self._logger: Final = logger

    async def get_popular_repos(self, config: GithubSearchConfig) -> list[GithubRepoInfo]:
        """Return the configured organization's most-starred public repositories.

        Args:
            config: Which organization and how many repositories to fetch.

        Returns:
            One record per repository, already in descending star order. Empty when
            the organization has no public repositories.

        Raises:
            GithubOrganizationNotFoundError: If GitHub does not know the organization
                or it is not visible.
            RequestFailed: If GitHub rejects the request for any other reason.
        """
        org = config.ORG_NAME
        try:
            items = await self._github_client.search_repositories_by_stars(
                org,
                config.REPOS_LIMIT,
            )
        except RequestFailed as exc:
            if exc.response.status_code == _ORGANIZATION_NOT_FOUND_STATUS:
                raise GithubOrganizationNotFoundError(org) from exc
            raise

        repos = [
            GithubRepoInfo(
                name=item.name,
                stars=item.stargazers_count,
                forks=item.forks_count,
                language=item.language,
            )
            for item in items
        ]
        self._logger.info(
            "github_adapter.popular_repos.fetched",
            org=org,
            count=len(repos),
        )
        return repos

    async def get_issues(self, config: GithubIssuesConfig) -> list[GithubIssueInfo]:
        """Return up to ``MAX_ISSUES`` issues, newest creation time first.

        Pull requests are skipped and do not count toward the limit. Pagination stops
        once that many issues have been kept, or once ``MAX_PAGES`` pages have been
        read. A short listing is returned as it is.

        Args:
            config: Which repository and how many issues to keep.

        Returns:
            One record per kept issue, newest first. Empty when the listing ends
            before ``MAX_ISSUES`` issues remain after pull requests are skipped.

        Raises:
            githubkit.exception.RequestFailed: If GitHub rejects a page.
        """
        owner = config.OWNER
        repo = config.REPO
        issues: list[GithubIssueInfo] = []
        listed_issues = self._github_client.iter_issues(
            owner,
            repo,
            max_pages=config.MAX_PAGES,
        )
        async for item in listed_issues:
            if _is_pull_request(item.pull_request):
                continue
            issues.append(
                GithubIssueInfo(
                    issue_number=item.number,
                    created_at=_as_utc(item.created_at),
                    state=item.state,
                    comments=item.comments,
                    labels=tuple(_label_name(label) for label in item.labels),
                )
            )
            if len(issues) >= config.MAX_ISSUES:
                break

        self._logger.info(
            "github_adapter.issues.fetched",
            owner=owner,
            repo=repo,
            count=len(issues),
        )
        return issues


def _is_pull_request(pull_request: object) -> bool:
    """Return whether an issue-listing entry is a pull request.

    Args:
        pull_request: The SDK's ``pull_request`` field. Absent entries are ``Unset``
            or ``None``. A pull request carries an object.

    Returns:
        True when the entry should be skipped.
    """
    return pull_request is not None and not isinstance(pull_request, Unset)


def _as_utc(created_at: datetime) -> datetime:
    """Return ``created_at`` as an aware UTC timestamp.

    Args:
        created_at: The timestamp GitHub returned. Naive values are treated as UTC.

    Returns:
        The same moment with ``tzinfo`` set to UTC.
    """
    if created_at.tzinfo is None:
        return created_at.replace(tzinfo=UTC)
    return created_at.astimezone(UTC)


def _label_name(label: object) -> str:
    """Return the display name of one label.

    Args:
        label: A label name, or an SDK label object with a ``name`` attribute.

    Returns:
        The label name.
    """
    if isinstance(label, str):
        return label
    name = getattr(label, "name", None)
    if isinstance(name, str):
        return name
    return str(label)
