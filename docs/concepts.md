# Concepts

Review Orchestrator Core treats a release review as four evidence stages.

## Requirements

Requirements explain the intended behavior and define acceptance criteria. A review cannot be durable if the expected behavior is unclear or still undecided.

## Prototype evidence

Prototype evidence records how the behavior appears to users. It can be a link, screenshot notes, or an implementation walkthrough. The current checks look for basic user-state coverage.

## Test evidence

Test evidence records what was verified and whether it passed. It can include automated test output, manual verification notes, or CI references.

## Release notes

Release notes explain what changes for users and maintainers. They should include risk and rollback information so reviewers can make a release decision with context.

## Recommendation model

The recommendation is conservative:

- `go`: no findings.
- `conditional_go`: warnings exist but no blockers.
- `no_go`: one or more blockers exist.

The readiness score starts at 100, subtracts 10 for each warning, and subtracts 30 for each blocker.
