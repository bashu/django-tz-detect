# Tasks

## 1. Activate a stored offset of zero

- [x] 1.1 In `tests/test_views.py`, add a test that a stored offset of `0` activates a timezone whose current UTC offset is +00:00 and marks the timezone active; confirm with `just test tests/test_views.py` that it fails against the current code
- [x] 1.2 In `src/tz_detect/middleware.py`, treat only a missing session value as "nothing stored"; verify with `just test tests/test_views.py` that the new test passes and the unusable-value tests still pass
- [x] 1.3 Add a line about the fix under 0.7.3 (WIP) in `CHANGES.rst` and verify it renders as a list item next to the `justfile` entry

## 2. Integration

- [x] 2.1 Validate the change with `openspec validate fix-zero-offset --strict` and confirm it reports no errors or warnings
- [x] 2.2 Run `just test` and `just typecheck` and confirm both pass

## Workflow follow-up

- Archive the change once the tasks are done, which updates `openspec/specs/timezone-activation/spec.md`.
