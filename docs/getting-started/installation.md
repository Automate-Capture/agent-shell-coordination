# Installation

The package is installed from source. It is not published on PyPI.

```bash
git clone https://github.com/Automate-Capture/agent-shell-coordination.git
cd agent-shell-coordination
pip install -e ".[dev]"
```

The repository is `agent-shell-coordination`; the distribution name in `pyproject.toml` is `agent-shell-coordination` and the Python package you import is **`mat`**.

## Requirements

- Python 3.10 or later.
- No runtime dependencies. The `dev` extra adds `pytest`, `pytest-cov` and `ruff`; the `docs` extra adds `mkdocs-material`.

## Check the install

```bash
python -c "import mat; print(mat.__version__)"
mat-coordinate --version
pytest
```

The first two print `0.1.0` and `multi-agent-terminal 0.1.0`. `pytest` runs the tests in `mat/tests/`.
