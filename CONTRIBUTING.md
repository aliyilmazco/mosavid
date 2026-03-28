# Contributing to mosavid

Thanks for your interest in contributing! This guide will help you get started.

## Development Setup

```bash
# Fork and clone the repo
git clone https://github.com/<your-username>/mosavid.git
cd mosavid

# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

## Running Tests

```bash
pytest
pytest --cov -v  # with coverage
```

## Linting

We use [Ruff](https://docs.astral.sh/ruff/) for linting and formatting.

```bash
ruff check .       # lint
ruff format .      # format
```

Pre-commit hooks will run these automatically before each commit.

## Code Style

- Ruff defaults (no custom config beyond what's in `pyproject.toml`)
- Add type hints for all new code
- Keep functions focused and docstrings clear

## Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b my-feature`)
3. Make your changes with tests
4. Ensure `ruff check .` and `pytest` pass
5. Commit with a clear message
6. Open a PR against `main`

## Reporting Issues

- Use the [bug report template](https://github.com/aliyilmazco/mosavid/issues/new?template=bug_report.md) for bugs
- Use the [feature request template](https://github.com/aliyilmazco/mosavid/issues/new?template=feature_request.md) for ideas
- Search existing issues before opening a new one
- Include Python version, OS, and steps to reproduce for bugs
