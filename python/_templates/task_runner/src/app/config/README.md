# config

`AppConfig` composes shared loaders. It is not a `BaseSettings` root. This app has
no server port.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)

## Belongs here

- `APP_NAME` (`github_report`).
- `AppConfig` and `load_app_config()`, which call the shared loaders and the
  production logging check.
- `GithubReportConfig` and `load_github_report_config()`. The CSV directory is
  app-owned and loads through `load_app_resource`.

Field names, env keys, and the path rules are in
[`.cursor/rules/config.mdc`](../../../.cursor/rules/config.mdc).

## Does not belong here

- GitHub connection and search models, logger, and environment. Those are
  `shared_config`.
