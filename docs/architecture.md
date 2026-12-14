# Architecture

The `mat` package is a set of small classes in one process. There is no network layer, no replicated state and no consensus protocol. The paper and an earlier version of this page describe a `TerminalStateManager` built on vector clocks and operational transformation; that class does not exist in the code (see [Research](research.md)).

## Module relationships

```mermaid
graph TD
    CE[CommandExecutor<br/>mat/execution/command_executor.py] --> CA[CommandDependencyAnalyzer<br/>mat/analysis/command_analyzer.py]
    CE --> FL[FileLockManager<br/>mat/core/file_lock_manager.py]
    CD[ConflictDetector<br/>mat/coordination/conflict_detector.py] --> CA
    AR[AgentRegistry<br/>mat/core/agent_registry.py]
    AC[AgentCoordinator<br/>mat/coordinator.py: stub]
```

`ConflictDetector` and `CommandExecutor` both use the analyzer. `CommandExecutor` does not call `ConflictDetector`; it only takes locks. `AgentRegistry` is independent of the others. `AgentCoordinator` is meant to tie them together but is not implemented.

## Modules

| Module | Role |
| :--- | :--- |
| `mat/analysis/command_analyzer.py` | `CommandDependencyAnalyzer.analyze(command)` splits a command into tokens (aware of quotes and pipes) and applies rules for `python`, `mypy`, `mv`, `rm`, `grep`, `cat`, `sed`, `export` and shell redirects. It returns `CommandDependencies` with `files_read`, `files_written`, `files_deleted`, `env_vars_read` and `env_vars_written`. The rules are approximate. |
| `mat/coordination/conflict_detector.py` | `ConflictDetector.check_conflict(cmd1, cmd2, cmd1_id, cmd2_id)` compares the dependencies of two commands and returns a `Conflict` (`write_write`, `read_write`, `delete_any` or `env_conflict`, with `safe_order`) or `None`. |
| `mat/core/file_lock_manager.py` | `FileLockManager` keeps shared read locks and exclusive write locks per file path. `acquire_multiple` takes all requested locks in sorted path order, or none (it raises `LockTimeoutError`). A background thread releases locks held too long. |
| `mat/execution/command_executor.py` | `CommandExecutor.enqueue(agent_id, cmd_id, command, ...)` analyses the command, takes the locks, runs it with `subprocess.run(shell=True)` and releases the locks. It returns an `ExecutionResult`. |
| `mat/core/agent_registry.py` | `AgentRegistry` records `register`, `heartbeat`, `list_active` and `deregister` calls: who has been seen recently. The session token is stored but not checked. |
| `mat/coordinator.py` | `AgentCoordinator`, exported by `mat` as the high-level entry point. A stub: `execute` raises `NotImplementedError`, `set_env` and `get_env` store nothing, `list_agents` returns an empty list. |
| `mat/cli.py` | `mat-coordinate`: `--help`, `--version`, `test` (runs the pytest suite in `mat/tests`) and `serve`, which prints a placeholder message and starts nothing. |

## Flow of one command through `CommandExecutor`

1. `enqueue` passes the command string to the analyzer.
2. The files the command reads and writes become the read and write paths of one `acquire_multiple` call.
3. The command runs in a subprocess, with the process environment plus the shared `env_registry` dictionary, and a timeout.
4. The locks are released and an `ExecutionResult` is returned.

Because the analyzer is approximate (for a command it has no rule for, every argument is treated as a file to read-lock), the locks match the files the command really uses only for the commands it has rules for.
