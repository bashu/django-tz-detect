# Design

## Context

See proposal.md - Why. Current state:

- `src/tz_detect/static/tz_detect/js/tzdetect.js` is a hand-written classic script (an IIFE, no modules) that `tz_detect/detector.html` loads with `<script src async data-*>`. It reads its settings from `document.currentScript.dataset`, which only works in a classic script while it runs.
- `tzdetect.min.js` was built by hand with `npx terser@5` and committed; the `justfile` has no recipe for it.
- `tsc` 6.0.2 (with the DOM type definitions) and `minify` are available from MacPorts. No npm project exists, and none is wanted.
- django-charsleft-widget (archived change `port-charsleft-js-to-typescript`) and django-clearable-widget did the same port; their layout, `tsconfig.json`, build exclusion and recipes are reused here unchanged in shape.

## Goals / Non-Goals

**Goals:**
- `static/tz_detect/ts/tzdetect.ts` is the single source of the script; `tzdetect.js` and `tzdetect.min.js` are generated from it.
- Strict type checking, so `null`, missing-attribute and type mistakes are compile errors.
- Generated code stays readable and behaves like the current script.

**Non-Goals:**
- Bundling, ES modules or an npm/`package.json` setup.
- Changing the tag's markup, the request, the `tzdetect:set` event or the reload and its loop guard.
- Running `tsc` in CI (outputs are committed, as with minification).

## Decisions

### D1: Source in `static/tz_detect/ts/`, excluded from the build

As in the sibling projects: the source sits next to the `js/` it belongs with, and `pyproject.toml` excludes the directory for all targets, since hatchling would otherwise ship it in both the wheel and the sdist:

```toml
build.exclude = [ "src/tz_detect/static/tz_detect/ts" ]
```

### D2: Classic script, not a module

No `import`/`export`, so `tsc` emits a plain script that the existing `<script async>` tag loads as today. This is also required: `document.currentScript` is `null` in module scripts. The script exposes no global, so unlike charsleft no `interface Window` declaration is needed. `tsc` adds `"use strict"` at the top of the output, so the hand-written one inside the IIFE is dropped.

### D3: `tsconfig.json`

The sibling projects' file with the paths changed:

```json
{
  "compilerOptions": {
    "strict": true,
    "target": "es2020",
    "lib": ["es2020", "dom"],
    "types": [],
    "rootDir": "src/tz_detect/static/tz_detect/ts",
    "outDir": "src/tz_detect/static/tz_detect/js"
  },
  "include": ["src/tz_detect/static/tz_detect/ts/*.ts"]
}
```

`es2020` covers everything the script uses (arrow functions, destructuring, optional `catch` binding, `fetch`, `performance.timeOrigin`).

### D4: Typing the existing code

The port keeps the structure (the IIFE, the cookie check, the `fetch` chain, `canReload`) and its comments, and adds types. A strict-mode spike on the current code reports four errors, and a fifth once the first four are fixed; with the fixes below, the spike compiles cleanly:

- `document.currentScript` may be `null` -> read it into a variable and return when it is missing. Today the script would throw a `TypeError` there; now it does nothing.
- `endpoint` from `dataset` may be `undefined`, but `fetch()` needs a URL, and `csrfHeader` may be `undefined`, but it is used as a computed header name -> return when either is missing. The tag always renders both attributes, so this only changes markup the tag never produces.
- `new URLSearchParams({offset, timezone})` with a number `offset` -> `` `${offset}` ``, the same text the browser produced by conversion. The `tzdetect:set` event keeps the number in `detail.offset`.
- `csrfToken` may be `undefined`, but header values must be strings -> return when it is missing, like `endpoint` and `csrfHeader`. Today a missing attribute sends the header value `undefined`, which the endpoint rejects with 403; now no request is sent. The tag always renders `data-csrf-token`; an empty value (no token in the context) is still sent and rejected, as today.

### D5: Build recipes

- `just minify` runs `minify -o .../tzdetect.min.js .../tzdetect.js` and then appends a newline, since `minify` writes none and every text file ends with exactly one LF.
- `just tsc` runs `tsc -p .` and then `just minify`. `tsc` exits non-zero on type errors, so a broken source never reaches the minified file.

Both recipes name their tool in a comment, as in the sibling projects.

## Risks / Trade-offs

- [Generated `tzdetect.js` differs in formatting from the hand-written one] -> review the diff once for behavioural equivalence, and check the example in a browser.
- [`minify` output differs from terser's] -> only the minified text changes; `node --check` and the browser check on the example with `DEBUG = False` cover it.
- [Someone edits `tzdetect.js` by hand and the next build overwrites it] -> a header comment in `tzdetect.ts` (kept by `tsc`) says the JS is generated.
- [`tsc` and `minify` are MacPorts installs, not pinned] -> outputs are committed; the recipe comments name the tools.

## Migration Plan

None for users: the shipped files and behaviour are unchanged.
