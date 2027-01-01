# unit

In-process tests only. Conventions are in [.cursor/rules/tests.mdc](../../.cursor/rules/tests.mdc).

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)

## Belongs here

Layout mirrors `src/app/`: one directory per package, then one directory per component
under test, then one file per feature.

```
config/          task loaders, bucket names, and the issues temp directory
services/        issue CSV writer, bucket ensurer, raw uploader,
                 issue workspace, daily stats, processed uploader, raw downloader
lifecycle/       lifecycle_manager (via the fetch factory), close_resource,
                 github_issues fetch and aggregate contexts, asyncio handler, SIGTERM
task_runner/     github_issues fetch, create-buckets, and aggregate runners
dags/            github_issues graph
```

Records written to a `sink` are read back with [`../log_records.py`](../log_records.py).
Configuration comes from [`../load_task_config.py`](../load_task_config.py). GitHub responses
come from [`../fake_github_issues.py`](../fake_github_issues.py). Client start, stop, and
listing tests live in the shared packages, not here.

## Does not belong here

A unit test never opens a socket, never talks to a real store, and never starts Docker.
