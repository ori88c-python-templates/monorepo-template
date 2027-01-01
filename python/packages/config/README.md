# shared-config

Reusable configuration building blocks. HTTP, MCP, and task-runner apps build `AppConfig` from these models and loaders. An Airflow task loader builds that task's config from the same pieces. This package does not define `AppConfig` or a task config.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Env names](#env-names)
- [Exports](#exports)

## Belongs here

- One model per shared resource: environment, Redis, Postgres, server bind, logger, Prometheus, MCP, feature-flag TTL, GitHub, and object storage.
- Loaders that discover env files by absolute path. The process environment wins over every file. An app file wins over the root file. Pass `env_file=None` to ignore files. Pass a path to read that file only.
- `create_*` loaders for settings that differ per app: server, logger, and MCP. `app_name` selects the app `.env` (`python/apps/<app_name>/.env` in a checkout, `apps/<app_name>/.env` in an image).
- `load_*` loaders for settings that usually live in the root file. Pass optional `app_name` so an app process can apply its own overrides. Alembic omits `app_name`. GitHub and object-storage loaders require `app_name`.
- `load_app_resource(model, app_name, resource)` for an app-owned model. It reads `<RESOURCE>__*`. The model stays in the app. Named GitHub and object-storage loaders wrap this helper; apps call those loaders, not `load_app_resource`, for those models.
- `GithubConnectionConfig`, `GithubSearchConfig`, `GithubIssuesConfig`, and their loaders. Each loader takes required `app_name`. The models live here; the client package does not own them.
- `ObjectStorageConfig` and `load_object_storage_config(app_name)` for S3 connection settings. Bucket names stay in the app.
- Production checks that span models: `validate_logger_for_environment` and `validate_postgres_for_environment`.
- `LIVEZ_ENDPOINT` (`/livez`), `READYZ_ENDPOINT` (`/readyz`), and `METRICS_ENDPOINT` (`/metrics`). These are constants, not env fields. A `.env` typo must not rename a path kubelet or Prometheus already calls.

## Does not belong here

- `AppConfig` and Airflow task configs. The app composes the pieces and calls the validators it needs. An MCP app, a task runner, and an Airflow DAG app have no database and do not call the Postgres functions. Only FastAPI calls `validate_postgres_for_environment`.
- Clients, middleware, or logging. Connection URLs are properties on the models so a dump cannot include a password.

## Env names

Precedence, highest first: process environment, app `.env`, root `.env`, code defaults. A checkout discovers `python/apps/<app>/.env`. An image discovers `apps/<app>/.env`.

- Root file: `ENV`, `REDIS__*`, the Postgres server (`HOST`, `PORT`, `USER`, `PASSWORD`, `SSL_MODE`, timeouts), `PROMETHEUS__SHOULD_GZIP`, logger defaults `LOGGER__*`, and optional `OBJECT_STORAGE__*` connection keys.
- HTTP app file: `SERVER__*`. `PORT` has no default.
- FastAPI app file: `FEATURE_FLAG__CACHE_TTL_SECONDS` and `POSTGRES__FEATURE_FLAGS__DATABASE`. The root file keeps the database name as the Alembic and Compose fallback.
- FastMCP app file: `MCP__*`.
- Task-runner app file: `GITHUB__*` and `GITHUB_REPORT__*`.
- Airflow app file: `GITHUB__*` including `TOKEN` and `REQUEST_TIMEOUT_SECONDS`, `OBJECT_STORAGE__RAW_BUCKET` and `OBJECT_STORAGE__PROCESSED_BUCKET`, and `GITHUB_ISSUES__TEMP_DIR`. The root file may hold shared `OBJECT_STORAGE__*` connection keys.
- An app-owned model uses `load_app_resource`: `<RESOURCE>__*`.
- Postgres database names stay an inventory keyed by logical database: `create_postgres_config("fruits")` reads `POSTGRES__FRUITS__DATABASE`. A bare `POSTGRES__DATABASE` is rejected. The same key shares a database. A missing key fails.

## Exports

Import from `shared_config`:

- `Environment`, `load_environment`
- `RedisConfig`, `load_redis_config`
- `PostgresConfig`, `create_postgres_config`
- `ServerConfig`, `create_server_config`
- `LoggerConfig`, `LogLevel`, `create_logger_config`
- `PrometheusConfig`, `load_prometheus_config`
- `McpConfig`, `create_mcp_config`
- `GithubConnectionConfig`, `load_github_connection_config`
- `GithubSearchConfig`, `load_github_search_config`
- `GithubIssuesConfig`, `load_github_issues_config`
- `ObjectStorageConfig`, `load_object_storage_config`
- `FeatureFlagConfig`, `load_feature_flag_config`
- `load_app_resource`
- `validate_app_name`
- `validate_logger_for_environment`, `validate_postgres_for_environment`
- `LIVEZ_ENDPOINT`, `READYZ_ENDPOINT`, `METRICS_ENDPOINT`
- `repo_root`
