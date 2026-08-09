# Contributing

Thank you for helping improve this project.

## Development setup

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
pytest
ruff check .
```

Keep model checkpoints, media, generated JSONL, and transcripts outside the repository. Do not add credentials or machine-specific paths.

## Pull requests

Use a focused branch and a conventional commit subject, for example `feat: add review manifest validation`. Explain behavior changes, tests, and compatibility impact. A pull request should pass CI and include documentation for new user-facing behavior.
