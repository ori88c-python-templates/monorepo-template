"""``execute`` refuses to run before ``start``, and binds ``?`` parameters."""

import duckdb
import pytest

from duckdb_client import DuckDbClient
from shared_log_manager import LogManager


def test_execute_before_start_raises(log_manager: LogManager) -> None:
    """A statement cannot run before ``start``."""
    client = DuckDbClient(log_manager.get_child_logger("DuckDbClient"))

    with pytest.raises(RuntimeError, match="start"):
        client.execute("SELECT 1")


def test_execute_binds_parameters_in_order(log_manager: LogManager) -> None:
    """Placeholders take the values the caller passed, in order."""
    connection = duckdb.connect(":memory:")
    client = DuckDbClient(
        log_manager.get_child_logger("DuckDbClient"),
        connection=connection,
    )
    client.start()
    try:
        client.execute("CREATE TABLE items (name VARCHAR)")
        client.execute("INSERT INTO items VALUES (?)", ("flask",))
        stored = connection.execute("SELECT name FROM items").fetchone()
    finally:
        client.stop()
        connection.close()

    assert stored == ("flask",)
