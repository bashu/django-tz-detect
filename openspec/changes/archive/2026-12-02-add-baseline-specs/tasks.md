# Tasks

The specs describe behavior that already ships, so the work here is closing test gaps: requirements with Python-testable scenarios that no test covers today. Add each test to the existing test module for that area, and keep it passing against the current code. A test that fails reveals a spec that does not match the code: stop and settle which one is wrong before going on.

## 1. detection-script

- [x] 1.1 In `tests/test_templatetags.py`, test that the tag renders nothing when the request's timezone is active; verify with `just test tests/test_templatetags.py`
- [x] 1.2 Test that the rendered script is one external `async` element with `data-endpoint`, `data-csrf-header` and `data-csrf-token` and no inline script body; verify with `just test tests/test_templatetags.py`
- [x] 1.3 Test that `DEBUG = True` loads `tzdetect.js` and `DEBUG = False` loads `tzdetect.min.js`, parametrized; verify with `just test tests/test_templatetags.py`
- [x] 1.4 Test that tag keyword arguments such as `nonce="abc"` land on the script element; verify with `just test tests/test_templatetags.py`
- [x] 1.5 Test that a custom `CSRF_HEADER_NAME` is rendered as the converted header name in `data-csrf-header`; verify with `just test tests/test_templatetags.py`

## 2. timezone-storage

- [x] 2.1 In `tests/test_views.py`, add a malformed name such as `../etc/passwd` with an offset to the stored-timezone cases and check the offset is stored; verify with `just test tests/test_views.py`

## 3. timezone-activation

- [x] 3.1 In `tests/test_views.py`, test that a stored integer offset activates a timezone whose current UTC offset matches it and marks the timezone active, without depending on the season; verify with `just test tests/test_views.py`
- [x] 3.2 Test that with nothing stored, a timezone left active on the thread is reset to the default; verify with `just test tests/test_views.py`

## 4. offset-matching

- [x] 4.1 In `tests/test_utils.py`, test that a lowercase code in `TZ_DETECT_COUNTRIES` is searched like the uppercase one; verify with `just test tests/test_utils.py`

## 5. Integration

- [x] 5.1 Validate the change with `openspec validate add-baseline-specs --strict` and confirm it reports no errors or warnings
- [x] 5.2 Run the whole suite with `just test` and confirm it passes

## Not covered by this change

- The browser script's own requirements (cookies disabled, POST body, `tzdetect:set` event, reload, loop guard, no session storage) have no automated tests: the project has no JavaScript test setup. Whether to add one is a separate decision.
- `TZ_SESSION_KEY` and the `tzdata`-only database are read once at import, so testing them needs reloading modules or a separate process; left untested.
- A stored offset of `0` is never activated (see proposal.md); fixing it is a separate change.

## Workflow follow-up

- Archive the change once the tasks are done, which turns the delta specs into `openspec/specs/`.
- Check the archived specs with `openspec list --specs` and `openspec validate --specs --strict`.
