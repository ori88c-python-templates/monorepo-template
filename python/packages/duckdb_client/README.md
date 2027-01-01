# duckdb-client

In-memory DuckDB client. Distribution `duckdb-client`, import `duckdb_client`.

## Belongs here

- `DuckDbClient`: `start`, `stop`, and `execute`. The SQL belongs to the caller.

`duckdb` is a dependency of this package. Apps that do not run DuckDB SQL do not depend on it. It is not `shared_*`.

## Does not belong here

- Aggregation queries. Those stay in the app service that owns the report.
- A test double. There is no `duckdb_client.testing`.

## Testing

- `tests/duckdb_client/` covers start, execute, and stop.
- Request the `log_manager` fixture. Do not construct a `LogManager`.
