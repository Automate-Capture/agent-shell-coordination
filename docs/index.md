# AgentShell Coordination

AgentShell Coordination is a Python library for working out whether shell commands from different AI agents would collide on the same files or environment variables, and for taking file locks around a command while it runs.

!!! note "Status"
    An experimental implementation, installed from source. The high-level `AgentCoordinator` class is a stub (`execute` raises `NotImplementedError`) and the `serve` command prints a placeholder message. The code does not implement vector clocks, Lamport timestamps, operational transformation, CRDTs or distributed consensus, and no benchmarks are recorded in the repository. The repository is separate from [agent-shell](https://github.com/Automate-Capture/agent-shell), which logs events from a shared session; this one (Python package `mat`) analyses the commands themselves.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/figures/conflict-dark.svg">
  <img src="assets/figures/conflict-light.svg" alt="Two agents each want to run a shell command: agent_a edits config.yaml with sed and agent_b reads it with cat. CommandDependencyAnalyzer works out which files each command reads or writes, and ConflictDetector reports a read_write conflict with the safe order agent_a first, then agent_b. CommandExecutor uses the same analysis to take file locks before it runs a command." width="820">
</picture>

## What it does

If two agents share a working directory, one running `sed -i` on a file while the other runs `cat` on it can give the second a half-edited or stale file. The library reads each command string with a set of pattern rules and extracts the files it reads, writes and deletes and the environment variables it sets.

- **`CommandDependencyAnalyzer`** extracts those dependencies from a command string.
- **`ConflictDetector`** compares two commands and returns a `Conflict` (write-write, read-write, delete, environment) with the order that avoids it, or `None`.
- **`FileLockManager`** hands out shared read locks and exclusive write locks on file paths.
- **`CommandExecutor`** analyses a command, takes the locks, runs it in a subprocess and releases the locks.
- **`AgentRegistry`** records which agents have been seen recently.

## Try it

```bash
git clone https://github.com/Automate-Capture/agent-shell-coordination.git
cd agent-shell-coordination
pip install -e ".[dev]"
```

Then follow the [Quick Start](getting-started/quick-start.md). The module layout is in [Architecture](architecture.md), the classes in the [API Reference](reference.md), and the relation to the paper in [Research](research.md).
