"""Type of the fetch-task context factory used by the lifecycle manager tests.

Kept separate from ``conftest.py`` because fixtures are discovered by pytest while this
alias is imported by name, and importing from a conftest module is discouraged.
"""

from collections.abc import Callable
from contextlib import AbstractAsyncContextManager

from app.task_runner.github_issues import FetchTaskRunner

type OpenFetchTaskRunner = Callable[[], AbstractAsyncContextManager[FetchTaskRunner]]
