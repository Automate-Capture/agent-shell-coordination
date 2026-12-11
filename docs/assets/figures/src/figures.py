"""Figures for the README. Run: python3 figures.py (writes into the parent folder)."""

from pathlib import Path

from figkit import Fig

OUT = Path(__file__).resolve().parent.parent


def conflict() -> Fig:
    f = Fig(
        860, 356,
        "Two agents each want to run a shell command: agent_a edits config.yaml with sed and "
        "agent_b reads it with cat. CommandDependencyAnalyzer works out which files each "
        "command reads or writes, and ConflictDetector reports a read_write conflict with the "
        "safe order agent_a first, then agent_b. CommandExecutor uses the same analysis to "
        "take file locks before it runs a command.",
    )
    f.tag(24, 22, "Two commands that touch the same file")
    f.box(24, 40, 256, 54, "sed -i 's/old/new/' config.yaml", "agent_a", mono=True, id="a")
    f.box(24, 120, 256, 54, "cat config.yaml", "agent_b", mono=True, id="b")
    f.box(334, 76, 262, 64, "CommandDependencyAnalyzer", "reads and writes of each command", id="an")
    f.box(646, 40, 190, 64, "ConflictDetector", "check_conflict(a, b)", kind="accent", id="cd")
    f.box(646, 148, 190, 56, "read_write conflict", "agent_a first, then agent_b", kind="soft", id="res")
    f.link("a", "an", a_at=0.5, b_at=0.3)
    f.link("b", "an", a_at=0.5, b_at=0.7)
    f.link("an", "cd")
    f.link("cd", "res")
    f.text(334, 164, "agent_a writes config.yaml", "note")
    f.text(334, 180, "agent_b reads config.yaml", "note")
    f.group(24, 226, 812, 90, "when a command is actually run")
    f.box(40, 254, 180, 44, "FileLockManager", mono=False, id="fl")
    f.text(240, 270, "CommandExecutor takes read locks on the files a command reads and write locks", "note")
    f.text(240, 286, "on the files it writes, in sorted order, then runs it and releases the locks.", "note")
    f.text(24, 344, "The analysis is by pattern, not by running anything.", "say")
    return f


if __name__ == "__main__":
    for name, fn in [("conflict", conflict)]:
        print(fn().save(OUT / name))
