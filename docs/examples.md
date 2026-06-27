# Examples

The `examples/basic` fixture shows a complete account-export review.

Run it with:

```bash
review-orchestrator review \
  --requirements examples/basic/requirements.md \
  --prototype examples/basic/prototype.md \
  --tests examples/basic/test-evidence.md \
  --release-notes examples/basic/release-notes.md \
  --project-name account-export
```

## Suggested repository layout

```text
docs/
  requirements/
    account-export.md
  releases/
    account-export.md
evidence/
  prototypes/
    account-export.md
  tests/
    account-export.md
```

## Pull request use

For pull requests, keep evidence close to the change:

- Link the requirements or PRD.
- Link prototype evidence if user-facing behavior changed.
- Link test evidence or paste the relevant command output.
- Include release notes for visible or operational changes.

The review report should become part of the PR record.
