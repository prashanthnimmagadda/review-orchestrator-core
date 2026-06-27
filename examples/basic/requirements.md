# Account Export

Users need a reliable way to export their account data for support, audit, and retention workflows.
The first release covers profile data, workspace membership, and notification preferences. Deleted
records are excluded from the export and should not appear in generated files.

## Acceptance Criteria

- [x] A user can request an account export from account settings.
- [x] The export includes profile data, workspace membership, and notification preferences.
- [x] The export excludes deleted records.
- [x] The user receives a clear error if export generation fails.
- [x] The export action is recorded in the audit log.
