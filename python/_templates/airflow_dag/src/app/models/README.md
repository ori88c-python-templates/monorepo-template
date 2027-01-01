# models

Shared models: the domain objects and payload schemas that DAG modules, task
runners, and services pass between each other.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Conventions](#conventions)

## Belongs here

- Domain models that more than one component uses. The demo's
  [`StoredObject`](object_storage/stored_object.py) is a `TypedDict`: the bucket and key
  the fetch task returns and the aggregate task reads. Airflow stores that value as JSON.
- Payloads exchanged with external APIs, queues, and SDKs, once parsed — use a Pydantic model
  when the payload needs validation, defaults, or aliases.
- Enums and value objects those models are built from.

`GithubIssueInfo` lives in `github_client`. The adapter produces it and the CSV writer
consumes it.

## Does not belong here

- Configuration models. Those live in `config/`. Field names, loaders, and env keys are
  in [`.cursor/rules/config.mdc`](../../../.cursor/rules/config.mdc).
- Storage schemas. Keep them separate from the domain models, so a column rename is not
  automatically a change to every service.
- Anything that performs I/O. Models are data plus validation, nothing else.

## Conventions

- One concept per file, named after the concept in `snake_case`.
- Grouped into a subdirectory per domain, named after that domain, rather than left flat. Nesting
  does not shorten the filename: `object_storage/stored_object.py`. Each domain package re-exports its
  models from `__init__.py`. Callers in another package write `from app.models import StoredObject`.
  Modules inside this package import siblings by module path.
- Field names are `snake_case`. The `ALL_CAPS` convention is specific to config models, where the
  names double as environment variable names.
- Prefer a `NamedTuple` (or a frozen dataclass) for an immutable record that does not validate.
  Prefer Pydantic when inbound data needs constraints. Put validation in the model rather than
  in the caller, and prefer Pydantic's built-in constraints over hand-written checks.
