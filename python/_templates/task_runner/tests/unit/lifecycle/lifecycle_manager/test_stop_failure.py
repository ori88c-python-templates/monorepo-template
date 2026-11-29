"""A failed close is logged and does not skip the rest of shutdown."""

from io import BytesIO
from pathlib import Path
from typing import cast
from unittest.mock import AsyncMock

from app.lifecycle import LifecycleManager
from app.services import CsvReportWriter
from app.state import AppClients, AppServices, AppState
from github_client import GithubAdapter, GithubClient
from shared_log_manager.testing import ManagerFactory, read_records
from tests.load_app_config import load_app_config

_STOP_FAILED = "lifecycle.resource.stop_failed"


class _FlushRecordingStream(BytesIO):
    """Buffer that records whether shutdown flushed it."""

    def __init__(self) -> None:
        """Start empty, with flush not yet observed."""
        super().__init__()
        self.flushed = False

    def flush(self) -> None:
        """Record that shutdown reached the log flush, then flush the buffer."""
        self.flushed = True
        super().flush()


async def test_failed_github_stop_is_logged_and_shutdown_continues(
    tmp_path: Path,
    make_manager: ManagerFactory,
) -> None:
    """GitHub ``stop`` raising is logged, and the log manager is still flushed.

    Teardown itself does not raise. The failure record names the resource and
    carries the traceback.

    Args:
        tmp_path: Directory the report setting points at, so config validation passes
            without reading a developer's ``.env``.
        make_manager: Builds the state's manager on the recording stream.
    """
    sink = _FlushRecordingStream()
    env_file = tmp_path / "settings.env"
    env_file.write_text(
        f"GITHUB_REPORT__GITHUB_REPORT__OUTPUT_DIR_PATH={tmp_path.as_posix()}\n",
        encoding="utf-8",
    )
    github = AsyncMock(spec=GithubClient)
    github.stop.side_effect = RuntimeError("boom")
    state = AppState(
        clients=AppClients(github=cast(GithubClient, github)),
        services=AppServices(
            github_adapter=cast(GithubAdapter, AsyncMock(spec=GithubAdapter)),
            csv_report_writer=cast(CsvReportWriter, AsyncMock(spec=CsvReportWriter)),
        ),
        log_manager=make_manager(stream=sink),
    )
    lifecycle = LifecycleManager(load_app_config(env_file), stream=sink)

    await lifecycle._teardown_by_reverse_topological_order(state)  # pyright: ignore[reportPrivateUsage]

    stop_failed_records = [record for record in read_records(sink) if record["msg"] == _STOP_FAILED]
    assert len(stop_failed_records) == 1
    (stop_failed_record,) = stop_failed_records
    assert stop_failed_record["resource"] == "github"
    assert "RuntimeError: boom" in stop_failed_record["exception"]
    assert sink.flushed
