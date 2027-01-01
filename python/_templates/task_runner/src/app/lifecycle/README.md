# lifecycle

The composition root. This is the only place that constructs dependencies and wires them to each
other, and the only place that knows the order resources must start and stop in.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Why a composition root](#why-a-composition-root)
- [The run context](#the-run-context)
- [Ordering](#ordering)
- [SIGTERM](#sigterm)

## Belongs here

- `LifecycleManager`, which builds `AppState`, starts clients, yields `TaskRunner`, and tears
  the run down. Callers import `from app.lifecycle import LifecycleManager`.
- `create_task_runner`, the async context `main` enters. The runner is built only after every
  client has started. `AppState` stays inside this method.
- `cancel_on_sigterm`, which turns SIGTERM into cancellation of the running task for the
  lifetime of the context.
- `_close_resource`, which logs a failed `stop` and lets shutdown continue.
- `install_process_logging`, called from `main`. It installs `sys.excepthook` and
  `install_stdlib_log_bridge`.

## Does not belong here

- Business logic. The runner decides order; services do the work.
- Reading configuration from the environment. `main` builds `AppConfig` and passes it in.
  `LifecycleManager` never builds one.

## Why a composition root

Every component declares its dependencies in its `__init__` and receives them. Something has to
actually construct that graph, and concentrating it in one place is what keeps it out of everywhere
else. Nothing else in `src/app/` calls a constructor for a client, a service, `TaskRunner`, or a
logger. Tests are the other place that builds those objects, and they pass them in.

`LifecycleManager` is a class rather than a set of functions because every construction step wants
the same two things, the configuration and a logger. It builds a `TaskRunnerProcessIdentity`, then
a `LogManager` and child logger in `__init__`. `LogManager` requires the stream. When `stream` is
omitted, this manager passes `sys.stdout.buffer`.

`main.py` builds exactly one `LifecycleManager`, calls `install_process_logging()`, then enters
`create_task_runner()`. The asyncio hook is scoped to that block.

## The run context

`main` awaits the run inside the context:

```python
async with lifecycle.create_task_runner() as task_runner:
    await task_runner.run()
```

On entry, `create_task_runner` builds `AppState` (no I/O), scopes the asyncio exception handler
and the SIGTERM handler to the block, opens every client, and only then builds the runner. The
state itself never leaves this package. The runner receives `AppServices` and
`GithubSearchConfig`. On exit the teardown callback closes the clients, then the log manager is
flushed, then both handlers are restored. Teardown runs however the block ends: a normal exit, an
exception from the run, a failure partway through startup, Ctrl+C, or SIGTERM.

## Ordering

Startup runs in topological order: a resource is opened only after everything it depends on is.
Shutdown runs the exact reverse. Declare fields on `AppClients` in that same order.

Startup sits inside the same `try` as the run, so a client that fails to start still triggers
teardown of the ones that did. Every client's `stop()` must therefore be safe when its `start()`
never ran or failed.

Each close is independent. A `stop()` that raises is logged as `lifecycle.resource.stop_failed`
and shutdown continues with the next resource. Close each client with `_close_resource`. The log
manager is flushed last, after every close, and outside `_close_resource`. Everything else logs
through it, so draining it earlier would discard the failure record.

## SIGTERM

Python's default SIGTERM disposition kills the process without running `finally` blocks.
Kubernetes sends SIGTERM to evict a Pod, and `docker stop` sends it too, so without handling
every client would be left open.

`cancel_on_sigterm` applies the pattern `asyncio.run` already uses for Ctrl+C. The first SIGTERM
cancels the task, so `CancelledError` unwinds through teardown like any other exception, and the
task then raises `SystemExit(143)` (`128 + SIGTERM`). The handler puts the previous disposition
back as it fires, so a second SIGTERM kills a teardown that hangs, just as a second Ctrl+C does.
