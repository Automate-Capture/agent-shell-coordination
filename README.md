# AgentShell Coordination

AgentShell Coordination is a Python library for working out whether shell commands from different AI agents would collide on the same files or environment variables, and for taking file locks around a command while it runs.

> **Status:** an experimental implementation from the Research Radar pipeline, installed from source. The high-level `AgentCoordinator` class is a stub whose `execute` raises `NotImplementedError`, the `serve` command prints a placeholder message, and nothing in the code implements the vector clocks or operational transformation that the paper and the docs site describe. The repository has 308 pytest test functions and no recorded benchmarks. Published code alone does not establish independent reproduction or production readiness.
>
> **Not the same as [agent-shell](https://github.com/Automate-Capture/agent-shell).** That repository (package `collab`) logs what happens in a shared session as events and replays them into state. This one (package `mat`) looks at the commands themselves: what files they touch, whether two of them conflict, and locking.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Docs](https://img.shields.io/badge/docs-mkdocs-informational.svg)](https://automate-capture.github.io/agent-shell-coordination/)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/figures/conflict-dark.svg">
    <img src="docs/assets/figures/conflict-light.svg" alt="Two agents each want to run a shell command: agent_a edits config.yaml with sed and agent_b reads it with cat. CommandDependencyAnalyzer works out which files each command reads or writes, and ConflictDetector reports a read_write conflict with the safe order agent_a first, then agent_b. CommandExecutor uses the same analysis to take file locks before it runs a command." width="820">
  </picture>
</p>

If two agents share a working directory, one running `sed -i` on a file while the other runs `cat` on it can give the second a half-edited or stale file. This library reads each command string with a set of pattern rules and extracts the files it reads, writes and deletes and the environment variables it sets (`CommandDependencyAnalyzer`). `ConflictDetector` compares two commands and returns a `Conflict` that names the kind (write-write, read-write, delete, environment) and which should run first. `FileLockManager` hands out shared read locks and exclusive write locks on file paths, and `CommandExecutor` uses the analysis to take the locks, run the command in a subprocess and release them.

## Install

```bash
git clone https://github.com/Automate-Capture/agent-shell-coordination.git
cd agent-shell-coordination
pip install -e ".[dev]"
```

Python 3.10 or later, no dependencies. The repository is `agent-shell-coordination`; the Python package is **`mat`** (for "multi-agent terminal"; `setup.py` calls the distribution `multi-agent-terminal`).

## Try it

```python
from mat.analysis.command_analyzer import CommandDependencyAnalyzer
from mat.coordination.conflict_detector import ConflictDetector

analyzer = CommandDependencyAnalyzer()
detector = ConflictDetector(analyzer)

deps = analyzer.analyze("cat config.yaml")
print(deps.files_read, deps.files_written)

conflict = detector.check_conflict(
    "sed -i 's/old/new/' config.yaml", "cat config.yaml",
    cmd1_id="agent_a", cmd2_id="agent_b",
)
print(conflict.conflict_type, conflict.safe_order)
print(detector.check_conflict("cat config.yaml", "cat notes.txt"))   # no conflict
```

Printed when run once against this repository:

```
{'config.yaml'} set()
read_write ['agent_a', 'agent_b']
None
```

## How it works

| Piece | File | What it does |
|---|---|---|
| `CommandDependencyAnalyzer` | `mat/analysis/command_analyzer.py` | Splits a command into tokens (aware of quotes and pipes) and applies rules for `python`, `mypy`, `mv`, `rm`, `grep`, `cat`, `sed`, `export` and shell redirects. Returns `CommandDependencies` with `files_read`, `files_written`, `files_deleted`, `env_vars_read`, `env_vars_written`. |
| `ConflictDetector` | `mat/coordination/conflict_detector.py` | `check_conflict(cmd1, cmd2, cmd1_id, cmd2_id)` returns a `Conflict` or `None`. Types: `write_write`, `read_write`, `delete_any`, `env_conflict`. `safe_order` lists the command ids in the order that avoids the problem (the writer before the reader, the deleter last). |
| `FileLockManager` | `mat/core/file_lock_manager.py` | Read locks are shared, write locks exclusive. `acquire_multiple(agent_id, read_paths, write_paths, timeout_seconds=10)` takes all the locks in sorted path order, or none (it raises `LockTimeoutError`). A background thread releases locks held too long. |
| `CommandExecutor` | `mat/execution/command_executor.py` | `enqueue(agent_id, cmd_id, command, timeout_seconds=60, lock_timeout_seconds=10)` analyses the command, takes the locks, runs it with `subprocess.run(shell=True)` using the process environment plus a shared dict, releases the locks and returns an `ExecutionResult` (`exit_code`, `stdout`, `stderr`, `duration_seconds`, `locks_held`). Raises `CommandTimeoutError` on timeout. |
| `AgentRegistry` | `mat/core/agent_registry.py` | `register(agent_id, session_token)`, `heartbeat(agent_id)`, `list_active(timeout_seconds=30)`, `deregister(agent_id)`: who has been seen recently. The token is stored but not checked. |

Limits to know about, from reading the code and running it:

- The analyzer is approximate. For `sed -i 's/old/new/' config.yaml` it also lists `sed` and the expression among the files; for a command it has no rule for (such as `echo`), every argument is treated as a file to read-lock, so `echo $HOME` takes a lock on a path named `$HOME` in the current directory.
- `ConflictDetector` compares two commands at a time and is not called by `CommandExecutor`; the executor only takes locks.
- Commands run with `shell=True` in the calling process, with no sandbox.
- `AgentCoordinator`, the class `mat` exports as its high-level entry point, only validates arguments: `execute` raises `NotImplementedError`, `set_env` and `get_env` store nothing, `list_agents` returns an empty list. Use `CommandExecutor` and `AgentRegistry` directly.
- The command line is a stub: `python -m mat.cli --help` prints usage, `serve` prints a placeholder line and starts nothing. `pip install -e .` installs a `mat-coordinate` script for the same entry point (`mat.cli:main`).

## Reference

```python
from mat import AgentRegistry, LockToken, Conflict, CommandDependencies, ExecutionResult
from mat.analysis.command_analyzer import CommandDependencyAnalyzer
from mat.core.file_lock_manager import FileLockManager
from mat.execution.command_executor import CommandExecutor

locks = FileLockManager()
executor = CommandExecutor(locks, CommandDependencyAnalyzer(), env_registry={})
```

`FileLockManager` also has `acquire_read(...)`, `acquire_write(...)`, `release_read(token)`, `release_write(token)`, `release_multiple(tokens)` and `list_locks()`. Exceptions are in `mat/exceptions.py` (`LockTimeoutError`, `CommandTimeoutError`).

### Tests

`mat/tests/` holds the pytest tests, including integration tests between the modules (`pip install -e ".[dev]"`, then `pytest`; the full run takes about a minute).

## Paper

The repository includes a short paper by the project author, [`paper/AgentShell-Young2026.pdf`](paper/AgentShell-Young2026.pdf) (source `paper/main.tex`, titled "Turn your terminal into a collaborative workspace for AI agents"), and the same title appears in [agent-shell](https://github.com/Automate-Capture/agent-shell). It is the project's own write-up, not an earlier published method. The April 2026 text described vector clocks and the Jupiter operational-transformation protocol as implemented; they are not in the code. The December 2026 revision of the paper presents them as an unimplemented design and opens with a correction note. No benchmark results are recorded in the repository. The [documentation site](https://automate-capture.github.io/agent-shell-coordination/) covers the same code.

## Contributing and licence

See [CONTRIBUTING.md](CONTRIBUTING.md). MIT licence: [LICENSE](LICENSE).
