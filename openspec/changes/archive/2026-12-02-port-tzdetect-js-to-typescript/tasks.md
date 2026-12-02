# Tasks

## 1. Tooling setup

- [x] 1.1 Add `tsconfig.json` from design D3; verify `tsc -p . --showConfig` prints the expected options
- [x] 1.2 Add the `build.exclude` entry for `ts/` to `pyproject.toml` (design D1)
- [x] 1.3 Add the `just minify` recipe (design D5); verify it rebuilds `tzdetect.min.js` from the current `tzdetect.js`, the file ends with exactly one LF, and `node --check` accepts it

## 2. Port the script

- [x] 2.1 Write `static/tz_detect/ts/tzdetect.ts` as a classic script (design D2) with the fixes from design D4, keeping the existing comments, plus a header comment saying `tzdetect.js` is generated from it; verify `tsc -p . --noEmit` reports no errors
- [x] 2.2 Show that strict checking works: temporarily pass the number `offset` to `URLSearchParams` again and verify `tsc` reports an error, then restore it
- [x] 2.3 Add the `just tsc` recipe that runs `tsc -p .` and then `just minify` (design D5); verify it regenerates `tzdetect.js` and `tzdetect.min.js`, both end with exactly one LF, and `node --check` accepts both
- [x] 2.4 Review the diff of the generated `tzdetect.js` against the previous hand-written version; verify the logic is unchanged apart from design D4 (same `dataset` keys, cookie check, POST body and headers, `response.ok` check, cancelable `tzdetect:set` with `detail.timezone`/`detail.offset`, `data-reload` check, `canReload` storage keys and 5-second window)
- [x] 2.5 Run the example (`uv run python -m example.manage runserver`) in headless Chrome with a fresh session, with `DEBUG = True` and `DEBUG = False`; verify the script is loaded, the POST stores the timezone, `tzdetect:set` fires, the page reloads once with `TZ_DETECT_RELOAD = True`, and the next page renders no detection script

## 3. Integration

- [x] 3.1 Run `just test` and `just typecheck`, and verify that `uv build` artifacts (wheel and sdist) do not contain `ts/` or `tsconfig.json`
- [x] 3.2 Run `openspec validate port-tzdetect-js-to-typescript --strict`; verify it passes

## Workflow follow-up

- Archive the change after implementation and review.
