# Quick Start

This page runs the real classes in the `mat` package: analyse a command, check two commands for a conflict, run a command under file locks, and list registered agents. Install first (see [Installation](installation.md)).

```python
import os
import tempfile

from mat import AgentRegistry
from mat.analysis.command_analyzer import CommandDependencyAnalyzer
from mat.coordination.conflict_detector import ConflictDetector
from mat.core.file_lock_manager import FileLockManager
from mat.execution.command_executor import CommandExecutor

analyzer = CommandDependencyAnalyzer()

# 1. What does a command touch?
deps = analyzer.analyze("sed -i 's/old/new/' config.yaml")
print(sorted(deps.files_written))

# 2. Would two commands collide?
detector = ConflictDetector(analyzer)
c = detector.check_conflict("rm data.csv", "cat data.csv", cmd1_id="a", cmd2_id="b")
print(c.conflict_type, c.safe_order)

# 3. Run a command under file locks
os.chdir(tempfile.mkdtemp())
executor = CommandExecutor(FileLockManager(), analyzer, env_registry={})
result = executor.enqueue("agent_a", "cmd-1", "echo hello > out.txt")
print(result.exit_code, result.locks_held)

# 4. Who has been seen recently?
registry = AgentRegistry()
registry.register("agent_a", "token-1")
print(registry.list_active())
```

Printed when run once against this repository (the lock path differs on every run):

```
['config.yaml', 's/old/new/', 'sed']
delete_any ['b', 'a']
0 {'/tmp/tmp1zjd40eq/out.txt': 'write'}
['agent_a']
```

## Things to know

- The analyzer is approximate. For the `sed -i` command above it also lists `sed` and the expression among the written files. For a command it has no rule for (such as `echo`), every argument is treated as a file to read-lock.
- `ConflictDetector` compares two commands at a time. `CommandExecutor` does not call it; the executor only takes locks.
- Commands run with `subprocess.run(shell=True)` in the calling process, with no sandbox.
- `AgentCoordinator` is a stub: `execute` raises `NotImplementedError`, `set_env` stores nothing and `list_agents` returns an empty list. Use `CommandExecutor` and `AgentRegistry` directly.
- `mat-coordinate --help` prints usage; `serve` prints a placeholder line and starts nothing.
