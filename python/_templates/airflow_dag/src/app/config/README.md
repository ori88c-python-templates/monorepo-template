# config

Each task has its own config model and loader. There is no process-wide `AppConfig`.
The models are plain Pydantic models, not a `BaseSettings` root.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)

## Belongs here

- `APP_NAME` (`github_issues`). Loaders use it to find this app's `.env`. It is also
  the GitHub user agent. It is not a log field.
- Per-task configs and loaders under [`github_issues/`](github_issues/):
  `load_create_buckets_task_config`, `load_fetch_task_config`, and
  `load_aggregate_task_config`. Each factory calls its own loader. Aggregate does
  not load `GITHUB__REPO_URL`.
- DAG and task id constants in `github_issues/github_issues_ids.py`:
  `GITHUB_ISSUES_DAG_ID`, `CREATE_BUCKETS_AIRFLOW_TASK_ID`,
  `FETCH_AIRFLOW_TASK_ID`, and `AGGREGATE_AIRFLOW_TASK_ID`. The DAG module and
  each factory import those strings.
- App-owned models: `ObjectStorageBucketsConfig` and `GithubIssuesTempConfig`.
  `load_object_storage_buckets_config` and `load_github_issues_temp_config` load
  them through `load_app_resource`.

Field names, env keys, and the production logging check are in
[`.cursor/rules/config.mdc`](../../../.cursor/rules/config.mdc).

## Does not belong here

- GitHub connection and issues models, `ObjectStorageConfig`, logger, and
  environment. Those are `shared_config`.
- Bucket connection settings. `ObjectStorageConfig` is `shared_config`. This
  package owns the bucket names only.
