# Contributing

Contributions are welcome when they make review outcomes clearer, more reproducible, or easier for maintainers to adopt.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
pytest
```

## Contribution guidelines

- Keep checks deterministic.
- Prefer small, reviewable pull requests.
- Add tests for new checks and report fields.
- Update docs when behavior changes.
- Avoid hidden network calls or external service dependencies in the core package.

## Commit style

Use concise, descriptive commit messages. Examples:

- `add release note risk check`
- `document github action usage`
- `cover blocked test evidence`
