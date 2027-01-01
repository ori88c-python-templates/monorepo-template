"""Orchestrator for the GitHub-issues fetch task."""

from pathlib import Path
from typing import Final

from structlog.typing import FilteringBoundLogger

from app.models import StoredObject
from app.state.github_issues import FetchTaskServices
from github_client import GithubIssueInfo
from shared_config import GithubIssuesConfig


class FetchTaskRunner:
    """Decides what the fetch task runs, and in which order.

    Keep this class thin. The work of each step lives in a service, so every step is
    unit-tested on its own and this class is tested with ``AsyncMock`` services. Data
    transformation, retries, loops over records, or any I/O here means a service is
    missing.

    It receives this task's services and ``GithubIssuesConfig``, never its clients
    and never another task's services. Reaching a client from here would put
    business logic in the orchestrator.
    """

    def __init__(
        self,
        services: FetchTaskServices,
        github_issue_listing: GithubIssuesConfig,
        logger: FilteringBoundLogger,
    ) -> None:
        """Store the started services, the issues config, and the injected logger.

        Args:
            services: Built and started by the composition root before this runner exists.
            github_issue_listing: Which repository to read, and how many issues to keep.
            logger: Child logger named after this class.
        """
        self._services: Final = services
        self._github_issue_listing: Final = github_issue_listing
        self._logger: Final = logger

    async def run(self) -> StoredObject:
        """Clear leftovers, fetch issues, write the CSV, and upload it.

        Returns:
            The bucket and key of the uploaded CSV.
        """
        self._services.issue_csv_writer.clear()
        issues: list[GithubIssueInfo] = await self._services.github_adapter.get_issues(
            self._github_issue_listing
        )
        path: Path = self._services.issue_csv_writer.write(issues)
        return self._services.raw_object_uploader.upload(path)
