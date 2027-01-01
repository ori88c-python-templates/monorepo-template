"""The yielded runner is the fetch runner, and a run emits no runner log."""

from io import BytesIO

from app.task_runner.github_issues import FetchTaskRunner
from shared_log_manager.testing import read_records
from tests.log_records import read_messages
from tests.unit.lifecycle.lifecycle_manager.open_fetch_task_runner import OpenFetchTaskRunner


async def test_yielded_runner_is_the_fetch_runner_and_run_is_silent(
    open_fetch_task_runner: OpenFetchTaskRunner,
    sink: BytesIO,
) -> None:
    """The context yields ``FetchTaskRunner``, whose ``run`` writes no runner log.

    Client records in the same buffer show the child loggers share the manager's
    stream. The runner is given a child of that same manager.
    """
    async with open_fetch_task_runner() as task_runner:
        assert isinstance(task_runner, FetchTaskRunner)
        await task_runner.run()

    contexts = {record["context"] for record in read_records(sink)}
    assert {"LifecycleManager", "GithubClient"} <= contexts
    assert "FetchTaskRunner" not in contexts
    assert "task_runner.run.started" not in read_messages(sink)
