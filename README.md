# Review Orchestrator Core

Review Orchestrator Core is a small, deterministic toolkit for product and release review. It helps teams check requirements, prototype evidence, test evidence, and release notes before a change is approved for shipping.

The project is designed for builders who want a repeatable review trail without adopting a heavy platform.

## What it checks

- Requirements include acceptance criteria.
- Requirements avoid unresolved placeholders and obvious conflict markers.
- Prototype evidence covers user states such as empty, loading, error, permission, and accessibility states.
- Test evidence states a clear pass/fail outcome.
- Release notes include risk and rollback information.

The output is a JSON report and a Markdown report with one of three recommendations:

- `go`
- `conditional_go`
- `no_go`

## Install

```bash
python -m pip install .
```

For local development:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
```

## Quickstart

```bash
review-orchestrator review \
  --requirements examples/basic/requirements.md \
  --prototype examples/basic/prototype.md \
  --tests examples/basic/test-evidence.md \
  --release-notes examples/basic/release-notes.md \
  --project-name account-export \
  --output-json dist/account-export.json \
  --output-md dist/account-export.md
```

The command exits with:

- `0` for `go` or `conditional_go`
- `1` for `no_go`
- `2` for invalid input

Use `--format json` to print JSON to stdout.

## GitHub Action

```yaml
name: Review Orchestrator

on:
  pull_request:

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: prashanthnimmagadda/review-orchestrator-core@v0
        with:
          requirements: examples/basic/requirements.md
          prototype: examples/basic/prototype.md
          tests: examples/basic/test-evidence.md
          release-notes: examples/basic/release-notes.md
          project-name: account-export
```

## Project status

`v0.1.0` is intentionally narrow. The goal is a dependable core that maintainers can understand, run locally, and extend.

Planned areas:

- richer project fixtures
- repository-specific policy files
- changelog and release-note checks
- CODEOWNERS and approval coverage checks
- generated PR summary comments

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
