"""The fetch runner clears, fetches, writes, then uploads."""

from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from typing import Final
from unittest.mock import AsyncMock, Mock

from app.models import StoredObject
from app.services import IssueCsvWriter, RawObjectUploader
from app.state.github_issues import FetchTaskServices
from app.task_runner.github_issues import FetchTaskRunner
from github_client import GithubAdapter, GithubIssueInfo
from shared_config import GithubIssuesConfig
from shared_log_manager import LogManager
from shared_log_manager.testing import read_records

_STORED: Final[StoredObject] = {"bucket": "github-raw", "key": "issues/apache-airflow/run.csv"}
_ISSUE: Final = GithubIssueInfo(1, datetime(2026, 12, 3, tzinfo=UTC), "open", 0, ())
_CSV: Final = Path("issues.csv")


async def test_run_clears_then_fetches_then_writes_then_uploads(
    log_manager: LogManager,
    sink: BytesIO,
) -> None:
    """Each service is used once, in that order, and the upload result is returned."""
    writer = Mock(spec=IssueCsvWriter)
    adapter = AsyncMock(spec=GithubAdapter)
    uploader = Mock(spec=RawObjectUploader)
    order: list[str] = []

    def clear() -> None:
        """Record that the runner cleared the temp directory."""
        order.append("clear")

    def write(issues: list[GithubIssueInfo]) -> Path:
        """Record the write and return the CSV path the uploader expects.

        Args:
            issues: Issues the runner asked the writer to persist.

        Returns:
            The stand-in CSV path.
        """
        order.append("write")
        assert issues == [_ISSUE]
        return _CSV

    def upload(path: Path) -> StoredObject:
        """Record the upload and return the stored object.

        Args:
            path: CSV path the runner asked the uploader to send.

        Returns:
            The bucket and key the runner should return.
        """
        order.append("upload")
        assert path == _CSV
        return _STORED

    github_issue_listing = GithubIssuesConfig()
    received_listings: list[GithubIssuesConfig] = []

    async def fetch(config: GithubIssuesConfig) -> list[GithubIssueInfo]:
        """Record the listing config and return one issue.

        Args:
            config: Issues settings the runner passed to the adapter.

        Returns:
            A single stand-in issue.
        """
        received_listings.append(config)
        order.append("fetch")
        return [_ISSUE]

    writer.clear.side_effect = clear
    adapter.get_issues.side_effect = fetch
    writer.write.side_effect = write
    uploader.upload.side_effect = upload
    runner = FetchTaskRunner(
        FetchTaskServices(
            github_adapter=adapter,
            issue_csv_writer=writer,
            raw_object_uploader=uploader,
        ),
        github_issue_listing,
        log_manager.get_child_logger("FetchTaskRunner"),
    )

    stored = await runner.run()

    assert order == ["clear", "fetch", "write", "upload"]
    assert received_listings == [github_issue_listing]
    assert stored == _STORED
    assert read_records(sink) == []
