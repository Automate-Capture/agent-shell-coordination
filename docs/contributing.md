# Contributing

## Development Setup

```bash
git clone https://github.com/Automate-Capture/agent-shell-coordination.git
cd agent-shell-coordination
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest
```

The tests are in `mat/tests/` (`testpaths` in `pyproject.toml`). The full run takes about a minute.

## Code Style

- Follow PEP 8 conventions
- Add type hints to all function signatures
- Write docstrings (Google style) for public functions
- Include unit tests for new functionality

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make your changes with tests
4. Run the test suite: `pytest`
5. Commit with a descriptive message
6. Push and open a Pull Request

## Reporting Issues

Please include:

- Description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS
