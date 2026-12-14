# API Reference

Everything below is in the Python package `mat`. The names are taken from the source; see the docstrings for details.

```python
from mat import AgentRegistry, LockToken, Conflict, CommandDependencies, ExecutionResult
from mat.analysis.command_analyzer import CommandDependencyAnalyzer
from mat.coordination.conflict_detector import ConflictDetector
from mat.core.file_lock_manager import FileLockManager
from mat.execution.command_executor import CommandExecutor
from mat.exceptions import LockTimeoutError, CommandTimeoutError
```

## `CommandDependencyAnalyzer` (`mat/analysis/command_analyzer.py`)

`CommandDependencyAnalyzer()` has one public method, `analyze(command: str) -> CommandDependencies`. `CommandDependencies` is a dataclass of five sets of strings: `files_read`, `files_written`, `files_deleted`, `env_vars_read`, `env_vars_written`.

```python
deps = CommandDependencyAnalyzer().analyze("cat config.yaml")
print(deps.files_read, deps.files_written)   # {'config.yaml'} set()
```

The rules are pattern-based and approximate: `sed -i 's/old/new/' config.yaml` also lists `sed` and the expression among the written files.

## `ConflictDetector` (`mat/coordination/conflict_detector.py`)

`ConflictDetector(command_analyzer)`; `check_conflict(cmd1, cmd2, cmd1_id="cmd1", cmd2_id="cmd2") -> Conflict | None`. An empty or `None` command raises `ValueError`. A `Conflict` has `cmd1_id`, `cmd2_id`, `conflict_type` (`write_write`, `read_write`, `delete_any`, `env_conflict`), `description` and `safe_order`.

```python
detector = ConflictDetector(CommandDependencyAnalyzer())
c = detector.check_conflict("sed -i 's/old/new/' config.yaml", "cat config.yaml",
                            cmd1_id="agent_a", cmd2_id="agent_b")
print(c.conflict_type, c.safe_order)   # read_write ['agent_a', 'agent_b']
```

## `FileLockManager` (`mat/core/file_lock_manager.py`)

`FileLockManager()` starts a background thread that releases locks held too long. Read locks are shared and write locks exclusive.

| Method | Description |
| :--- | :--- |
| `acquire_read(agent_id, file_path, timeout_seconds=10)` | Returns a `LockToken`; raises `LockTimeoutError`. |
| `acquire_write(agent_id, file_path, timeout_seconds=10)` | Returns a `LockToken`; raises `LockTimeoutError`. |
| `acquire_multiple(agent_id, read_paths, write_paths, timeout_seconds=10)` | All locks in sorted path order, or none. Returns a list of tokens. |
| `release_read(token)`, `release_write(token)`, `release_multiple(tokens)` | Release locks. |
| `list_locks()` | Dictionary of the locks currently held. |

## `CommandExecutor` (`mat/execution/command_executor.py`)

`CommandExecutor(file_lock_manager, command_analyzer, env_registry)`; `enqueue(agent_id, cmd_id, command, timeout_seconds=60, lock_timeout_seconds=10) -> ExecutionResult`. It raises `CommandTimeoutError` when the command exceeds the timeout. `ExecutionResult` has `exit_code`, `stdout`, `stderr`, `duration_seconds` and `locks_held` (a dictionary of path to lock type). Commands run with `shell=True` in the calling process, without a sandbox.

## `AgentRegistry` (`mat/core/agent_registry.py`)

`register(agent_id, session_token) -> bool`, `heartbeat(agent_id) -> bool`, `list_active(timeout_seconds=30) -> list[str]`, `deregister(agent_id) -> bool`. The session token is stored but not checked.

## `AgentCoordinator` (`mat/coordinator.py`)

A stub. The constructor validates `agent_id`; `execute` raises `NotImplementedError`; `set_env` stores nothing; `get_env` returns `""`; `list_agents` returns `[]`.

## Command line

`mat-coordinate --help`, `--version`, `test` and `serve`. `serve` prints a placeholder message and starts no server.
