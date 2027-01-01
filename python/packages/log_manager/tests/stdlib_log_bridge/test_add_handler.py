"""Adding a handler leaves the root's other handlers and level in place."""

import logging
from collections.abc import Iterator
from io import BytesIO

import pytest

from shared_log_manager import LogManager, add_stdlib_log_handler
from shared_log_manager.testing import read_records


@pytest.fixture
def added_handler(log_manager: LogManager) -> Iterator[logging.Handler]:
    """Append the structured handler, then put the root back.

    Args:
        log_manager: Buffer-backed manager the handler writes through.

    Yields:
        A pre-existing root handler that must survive the call.
    """
    root = logging.getLogger()
    previous_handlers = list(root.handlers)
    previous_level = root.level
    existing = logging.NullHandler()
    root.addHandler(existing)
    root.setLevel(logging.INFO)
    try:
        add_stdlib_log_handler(log_manager.get_child_logger("stdlib"))
        yield existing
    finally:
        root.handlers = previous_handlers
        root.setLevel(previous_level)


def test_existing_root_handler_and_level_survive(added_handler: logging.Handler) -> None:
    """Airflow's handler stays, and the root level is not forced to WARNING."""
    root = logging.getLogger()
    assert added_handler in root.handlers
    assert root.level == logging.INFO


@pytest.mark.usefixtures("added_handler")
def test_sdk_warning_still_reaches_the_structured_stream(sink: BytesIO) -> None:
    """The appended handler still forwards WARNING records as JSON."""
    logging.getLogger("tests.sdk.client").warning("retrying after %s", "timeout")

    (line,) = read_records(sink)
    assert line["context"] == "stdlib"
    assert line["stdlib_logger"] == "tests.sdk.client"
    assert line["level"] == "warning"
    assert line["msg"] == "retrying after timeout"


@pytest.mark.usefixtures("added_handler")
def test_sdk_info_is_dropped_while_the_root_stays_info(sink: BytesIO) -> None:
    """The handler sits at WARNING, so SDK INFO never reaches the stream."""
    logging.getLogger("tests.sdk.client").info("sending request")

    assert read_records(sink) == []
