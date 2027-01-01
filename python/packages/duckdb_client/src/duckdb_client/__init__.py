"""In-memory DuckDB client.

Apps that do not run DuckDB SQL do not depend on this package. ``duckdb``
stays here so it is not pulled into every app.
"""

from duckdb_client.duckdb_client import DuckDbClient

__all__ = [
    "DuckDbClient",
]
