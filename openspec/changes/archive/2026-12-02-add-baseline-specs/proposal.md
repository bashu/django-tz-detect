# Proposal

## Why

The project has just adopted OpenSpec and has no specs yet, so the next behavioral change (re-detecting a changed timezone, #78) would have nothing to modify. Several behaviors, such as the reload loop guard, the GET-only reload and the country priority in offset matching, are recorded only in code and commit history.

## What Changes

- Describe the package's current behavior as baseline specs, one per capability.
- No change to code, templates, scripts or settings: every requirement states what the 0.7.2 release already does.
- Record the gaps in test coverage that the baseline reveals as follow-up tasks.
- Out of scope: a stored offset of `0` is currently treated as "nothing stored" by the middleware (`if tz:`), so the timezone is never activated and the script posts again on every page. That is a bug, not intended behavior, so it is not specified here; it needs its own change.

## Capabilities

### New Capabilities

- `detection-script`: The `{% tz_detect %}` tag and the browser script it loads: when the script is rendered, how it is configured, what it sends and the `tzdetect:set` event.
- `timezone-storage`: The endpoint that stores the detected timezone name, or the UTC offset as a fallback, in the session.
- `timezone-activation`: The middleware that activates the stored timezone on each request and drops unusable values.
- `offset-matching`: Choosing a named timezone for a bare UTC offset, with configurable country priority.
- `page-reload`: The opt-in reload of the first page once the timezone is stored, with its loop guard.

### Modified Capabilities

None.

## Impact

- New files under `openspec/` only.
- Follow-up tasks add Python tests for requirements that have none today; no runtime code changes.
