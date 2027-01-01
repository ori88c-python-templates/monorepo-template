"""Read JSON log lines from a test buffer."""

from io import BytesIO
from typing import Any

from shared_log_manager.testing import read_records


def read_messages(sink: BytesIO) -> list[str]:
    """Return the ``msg`` of every record in ``sink``.

    Args:
        sink: Buffer a ``LogManager`` wrote to.

    Returns:
        Event names, in the order they were written.
    """
    records: list[dict[str, Any]] = read_records(sink)
    return [str(record["msg"]) for record in records]
