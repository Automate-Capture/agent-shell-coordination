# Research Background

## Origin

The repository was generated from a short paper, "Turn your terminal into a collaborative workspace for AI agents" (`paper/main.tex`, `paper/AgentShell-Young2026.pdf`), by an automated pipeline. The sibling repository [agent-shell](https://github.com/Automate-Capture/agent-shell) was generated from a paper with the same title and file name; its code is a different package (`collab`) and its paper has a different text.

## The problem

When several AI agents run shell commands in the same working directory, their commands can interfere. One agent running `sed -i` on a file while another runs `cat` on it can give the second a half-edited file; one agent deleting a file another is reading is worse. The code in this repository addresses that narrow case: it reads each command string, estimates which files it reads, writes and deletes, reports conflicts between two commands, and takes file locks while a command runs.

## What the paper proposes and what the code does

The paper proposes a `TerminalStateManager` that keeps a shared terminal buffer consistent across agents using vector clocks, Lamport timestamps and the Jupiter operational-transformation protocol. None of that is in the code:

| Paper | Code in this repository |
| :--- | :--- |
| `TerminalStateManager`, shared terminal buffer | Not present. |
| Vector clocks, Lamport timestamps | Not present. |
| Jupiter operational transformation | Not present. |
| Coordinator that broadcasts and transforms operations | `AgentCoordinator` is a stub that raises `NotImplementedError` in `execute`. |
| Conflict detector that analyses command intent | `ConflictDetector`: compares the files and environment variables two commands touch, using pattern rules. |
| Replicated state, distributed consensus | Not present. The code runs in one process. |

No experiment or benchmark is recorded in the repository, so nothing in the paper about latency, overhead or consistency has been measured here.

## Related ideas

Operational transformation, CRDTs, Lamport timestamps and vector clocks are established techniques in distributed systems and collaborative editing. The repository does not implement or evaluate any of them.

## References

[1] Lamport, L. (1978). Time, Clocks, and the Ordering of Events in a Distributed System. *Communications of the ACM*, 21(7), 558-565.
