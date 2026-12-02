# Proposal

## Why

A stored UTC offset of `0` is treated as "nothing stored": the middleware checks the session value for truthiness, and `0` is falsy. Visitors at UTC+0 (London or Lisbon in winter, Reykjavik, West Africa) whose browser sends no usable timezone name are never given their timezone, and because the timezone is never marked active, the detection script runs and posts again on every page. The `timezone-activation` spec already requires every stored integer offset to be activated; the baseline change left `0` out of scope as a known bug.

## What Changes

- Treat a stored offset of `0` like any other stored offset: activate the matching timezone and mark it active, so the detection script is no longer rendered.
- Only a missing session value counts as "nothing stored". Other stored values keep their current handling: a name that is not a known timezone, including an empty string left by an older version, is still dropped so the browser detects it again.
- Not breaking: no setting, template, script or stored-value format changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `timezone-activation`: "Activate the closest timezone for a stored offset" states explicitly that `0` is a stored offset and gains a scenario for it.

## Impact

- `src/tz_detect/middleware.py`: the "nothing stored" check.
- `tests/test_views.py`: a test for a stored offset of `0`.
- `CHANGES.rst`: an entry under 0.7.3.
