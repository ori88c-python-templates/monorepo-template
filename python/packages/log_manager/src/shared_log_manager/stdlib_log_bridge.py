"""Bridge the root stdlib logger into a structured ``LogManager`` child.

Third-party SDKs log through stdlib ``logging``. Without a handler on the root, their
warnings and errors fall through to ``logging.lastResort`` and print to stderr as plain
text that no log pipeline can parse.

A task runner calls :func:`install_stdlib_log_bridge`. A FastAPI or FastMCP app does
not: those processes attach handlers to named loggers and set ``propagate = False``.
An Airflow task calls :func:`add_stdlib_log_handler`, which leaves Airflow's handlers
and the root level in place.
"""

import logging

from structlog.typing import FilteringBoundLogger

from shared_log_manager.stdlib_log_handler import StdlibLogHandler


def install_stdlib_log_bridge(logger: FilteringBoundLogger) -> None:
    """Attach the structured handler to the root stdlib logger at ``WARNING``.

    ``WARNING`` is stdlib's own default threshold, set explicitly so the choice is
    visible: SDK ``INFO`` and ``DEBUG`` chatter (per-request lines, retries, credential
    lookups) stays out of the log stream. A library that needs more is raised on its own
    named logger, not by lowering the root.

    Args:
        logger: Child logger named ``stdlib``. Closed over by the handler.
    """
    root = logging.getLogger()
    root.addHandler(StdlibLogHandler(logger))
    root.setLevel(logging.WARNING)


def add_stdlib_log_handler(logger: FilteringBoundLogger) -> None:
    """Append a structured handler and leave the root's other handlers and level alone.

    The handler's own level is ``WARNING``, so SDK ``INFO`` does not reach this stream
    even when the root logger is more verbose. Existing handlers stay. That is what
    keeps Airflow's socket handler, which the task UI reads, in place.

    Args:
        logger: Child logger named ``stdlib``. Closed over by the handler.
    """
    handler = StdlibLogHandler(logger)
    handler.setLevel(logging.WARNING)
    logging.getLogger().addHandler(handler)
