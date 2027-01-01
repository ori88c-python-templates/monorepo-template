# services

Business services: the application's service layer.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Dependency injection](#dependency-injection)

## Belongs here

- One service class per use case, in a subdirectory named after that use case:
  `services/report/csv_report_writer.py`. The basename still names the concept, so grep
  and tracebacks stay readable.
- Service-layer exceptions in a sibling `*_errors.py` in that same directory, not in the
  service module.
- The work of each step of the run: validation that spans models, coordinating clients,
  deciding what to persist. The order of the steps across services belongs to the task
  runner, not here.

Public types are re-exported from [`__init__.py`](__init__.py), so callers import
`from app.services import CsvReportWriter` rather than the nested path. Modules inside
this package still import siblings by module path.

`CsvReportWriter` stays in this app. `GithubAdapter` comes from `github_client`. The
adapter is listed on `AppServices` and is not a service this package owns.

## Does not belong here

- Raw resource access that is not already wrapped in a client. `CsvReportWriter` writes a
  file. It does not open a GitHub connection. `GithubAdapter` calls the injected
  `GithubClient`.
- The GitHub client and adapter. Those live in `github_client`.

## Dependency injection

A service declares every dependency in its `__init__`: the path or clients it needs and a
child logger named after itself. The composition root constructs those once and stores the
service on `AppServices`. A service never constructs a client, reaches for a global, or
builds its own logger. Per-call inputs (the ranked repository list) are method arguments,
not constructor dependencies, so one instance serves the whole run.
