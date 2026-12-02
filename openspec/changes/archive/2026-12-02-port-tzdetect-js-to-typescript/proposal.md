# Proposal

## Why

`tzdetect.js` is a small, self-contained script, and django-clearable-widget and django-charsleft-widget have already moved their scripts to TypeScript the same way. Writing it in TypeScript lets the compiler catch mistakes the plain script hides today: a strict-mode spike on the current code flags `document.currentScript` that may be `null`, a possibly missing `data-endpoint` passed to `fetch()`, a possibly missing `data-csrf-header` used as a header name, a possibly missing `data-csrf-token` used as a header value, and a number passed where `URLSearchParams` expects strings.

## What Changes

- Move the script source to `src/tz_detect/static/tz_detect/ts/tzdetect.ts`, written in strict TypeScript, next to the compiled output, and exclude the `ts/` directory from the wheel and sdist so it is never shipped.
- Add a `tsconfig.json` that compiles it to `src/tz_detect/static/tz_detect/js/tzdetect.js` as a classic browser script (no modules), as today.
- Build `tzdetect.min.js` with the `minify` CLI instead of `npx terser@5`, as the sibling projects do: a `just minify` recipe, and a `just tsc` recipe that compiles with `tsc` and then runs `just minify`.
- The compiled `tzdetect.js` and `tzdetect.min.js` stay committed. The `{% tz_detect %}` markup, the request the script sends, the `tzdetect:set` event and the reload behave as today.
- When the script element or its `data-endpoint` / `data-csrf-header` / `data-csrf-token` attributes are missing, the script now does nothing instead of throwing or sending a request that is bound to fail; the tag always renders them, so pages using the tag see no difference.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling and source-language change with no change to the observable behaviour of the `detection-script` or `page-reload` capabilities, so the change sets `skip_specs: true`.

## Impact

- New files: `static/tz_detect/ts/tzdetect.ts`, `tsconfig.json`.
- Changed: `justfile`; `pyproject.toml` (build exclusion for `ts/`); `tzdetect.js` and `tzdetect.min.js` become build outputs (regenerated, behaviour unchanged).
- Tooling: `tsc` (TypeScript 6) and `minify` (tdewolff), both installed via MacPorts here, are needed only to rebuild the script, not to install, use or test the package. No npm, `package.json` or `node_modules`.
- CI and Python tests are unaffected; the built wheel and sdist contain the same files as before.
