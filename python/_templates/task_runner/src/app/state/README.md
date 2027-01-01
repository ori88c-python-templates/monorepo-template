# state

Typed application state for one run. The composition root fills it once. `TaskRunner` receives
`AppServices`, `GithubSearchConfig`, and a child logger.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Why a package of its own](#why-a-package-of-its-own)
- [Adding a client or service](#adding-a-client-or-service)

## Belongs here

- `AppClients`, `AppServices`, and `AppState`. Frozen and slotted.
- `AppClients` lists `GithubClient`.
- `AppServices` lists `GithubAdapter` and `CsvReportWriter`.
- `AppState` holds clients, services, and the `LogManager`.

Callers outside this package import from [`__init__.py`](__init__.py):
`from app.state import AppServices`. Modules inside it still import siblings by module path.

## Does not belong here

- The task runner. State does not contain it and does not import it. The composition root
  builds the runner from `state.services` plus `GithubSearchConfig` after startup.
- Constructing clients or services. `lifecycle/` is the composition root.
- Business logic.

## Why a package of its own

Code that consumes the state needs its type. If `AppServices` lived in `lifecycle/`, the runner
would import the composition root to name its constructor argument. That is an upward import.
The services type lives here, below the runner.

## Adding a client or service

Add a field to `AppClients` or `AppServices`. Client field order is startup order, and shutdown
is the reverse. The teardown callback closes them in that reverse order through
`_close_resource`. Service fields are not started.
