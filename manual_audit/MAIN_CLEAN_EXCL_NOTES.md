# P110 main manual audit — CLEAN 20 + EXCL 20 per-case notes

Cases are the CLEAN and EXCL lists in `main_audit_sample.json`. Each note was
re-derived from the full record in `data/main_records.jsonl` (untruncated
`package_json.exports`, `members`, `pkg_types`, `bucket`, Track-A flags) under
the SPEC_FREEZE resolution rules: root plus non-wildcard subpaths excluding
`./package.json`; first-match conditions esm {node, import, default} and
cjs {node, require, default}, with `types` added for the types pass; sibling
declaration fallback (.js→.d.ts, .mjs→.d.mts, .cjs→.d.cts); effective format
by extension, else nearest `package.json` `type`, else cjs. A1 = types
shadowed with nothing resolved, A2 = runtime/types format mismatch,
A3 = JS runtime with no types resolved while bundled types exist,
A4 = standard-condition target absent from the tarball.

**Disagreements with record flags: none.** Four CLEAN cases carry caveats that
are clean only because of how the frozen rules scope Track A, flagged inline
below: `@streamdown/cjk` (no cjs runtime at all), `@ledgerhq/devices`
(`lib-es` files are cjs-format), `agents`/`color-space` (non-JS entries with
no types), and the wildcard entries in `@primeuix/styles`,
`@algolia/logger-console` and `color-space` (Track B only, never audited).

One record-keeping gap on the EXCL side: the 19 `no_exports` records store no
`package_json` or `members` (collection returns at the exports gate, before
the tarball fetch), so the field-level citations for those cases come from
the npm registry version document for the exact recorded version, fetched
2026-12-26. The bucket, version and `deprecated_field=false` are from the
record itself.

## CLEAN (eligible, Track A all false)

### @module-federation/inject-external-runtime-core-plugin@2.9.7
Single root entry, and the `types` key sits inside each mode branch rather
than at the top: import resolves `dist/index.js` with `dist/index.d.ts`
(both esm, root `type: module` governs the plain extensions), require
resolves `dist/index.cjs` with `dist/index.d.cts` (both cjs by extension).
The tarball's only two declarations are exactly those two files, all four
targets are members, and nothing is shadowed because each branch lists
`types` before `default`. Legacy `main: ./dist/index.cjs` /
`types: ./dist/index.d.ts` are Track-B decoration only.

### @streamdown/cjk@1.0.8
Root exports are `{types: ./dist/index.d.ts, import: ./dist/index.js}` and
nothing else — no `require`, no `default`. The esm pass pairs
`dist/index.js` with `dist/index.d.ts`, both esm under `type: module`.
**Caveat:** the cjs pass resolves no runtime at all, so A2/A3 have nothing
to attach to; this is clean by the frozen rules, but a `require()` consumer
gets no entry point. Four members, one declaration, both named targets
present, so no A4 either.

### @netlify/redirect-parser@16.1.1
Exports is the bare string `./lib/index.js`, which both modes take as-is.
There is no `types` condition anywhere; the types pass falls back to the
sibling `lib/index.d.ts`, present among the 10 bundled declarations.
Root `type: module` makes runtime and sibling both esm, so the require
mode loads an esm file with esm types — matched, not masquerading.

### @serwist/build@9.6.0
Two audited entries, `.` and `./schema` (`./package.json` excluded by
rule), each `types`-first then `default`: `dist/index.mjs` /
`dist/index.d.mts` and `dist/index.schema.mjs` /
`dist/index.schema.d.mts`. Extensions alone fix both sides as esm; the
`default` condition means the cjs pass lands on the same esm pair rather
than a cjs build. A third declaration, a hashed chunk under
`dist/chunks/`, is not reachable from exports and plays no part.

### @takumi-rs/helpers@2.23.2
Five entries — `.`, `./html`, `./jsx`, `./emoji`, `./renderer` — all built
from the same mould with per-entry stems: import branch
`{types: ./dist/<stem>.d.mts, default: ./dist/<stem>.mjs}`, require branch
`{types: ./dist/<stem>.d.cts, default: ./dist/<stem>.cjs}`. Every stem
(index, html, jsx, emoji, renderer) has both declaration flavours among
the 18 bundled `.d.mts`/`.d.cts` files, formats agree mode by mode, and
no standard-condition target is missing from the 40 members.

### @noble/post-quantum@0.8.1
Nine bare-string entries at the package root: `.`→`./index.js` plus
`./_crystals.js`, `./falcon.js`, `./hybrid.js`, `./ml-dsa.js`,
`./ml-kem.js`, `./slh-dsa.js`, `./utils.js`, `./webcrypto.js`, each
pointing at itself. No `types` conditions; each runtime's sibling
(`index.d.ts`, `ml-kem.d.ts`, …) is in the member list, and
`type: module` puts every pair in esm for both modes. `_hashes.d.ts` is
bundled but unexported, which the rules do not penalise.

### @jimp/js-bmp@2.3.1
The interesting case for `pkg_types`: root `type` is `module`, but nested
package.json files mark `dist/esm` as `module` and `dist/commonjs` as
`commonjs`. Import takes `dist/esm/index.js` + `dist/esm/index.d.ts`
(esm via the nested type), require takes `dist/commonjs/index.js` +
`dist/commonjs/index.d.ts` (cjs via its nested type, overriding the
root). Plain `.js`/`.d.ts` extensions would mislead without the nested
types; with them, both modes agree internally. Only 9 members, 2
declarations, all targets present.

### agents@0.38.1
The big one: 82 export keys, 598 members, 184 declarations, no `main`.
81 entries share the shape `{types, import, require}` with import and
require naming the identical `dist/….js` file and `types` naming its
`.d.ts` counterpart — root `dist/index.js`, `./harness/container/daemon`
→ `dist/harness/container/daemon/index.js`, `./skills/runner` →
`dist/skills/runner.js`, and so on through the harness/mcp/voice/channel
families. A few mappings are non-obvious (`./x402` →
`dist/mcp/client/x402.js`, `./websearch` → `dist/web/search/index.js`,
`./browser/ai-sdk` → `dist/browser/tools/ai-sdk.js`) but in each the
`types` target sits beside the runtime target, and root `type: module`
makes every pair esm in both modes. **Caveat:** `./tsconfig` →
`./agents.tsconfig.json` is a JSON entry with no types; A3 only fires on
JS runtimes, so it stays clean. No standard-condition target among the
82 entries is absent from the tarball.

### @cspell/dynamic-import@10.7.0
Root exports list `require` before `import` and contain no `types` key at
all: `{require: ./dist/cjs/index.js, import: ./dist/esm/index.mjs}`.
Condition order does not hurt here because each mode's condition set
picks its own branch, and the types pass falls back to siblings —
`dist/esm/index.d.mts` beside the `.mjs` (esm), `dist/cjs/index.d.ts`
beside the `.js`, which root `type: commonjs` makes cjs. Both siblings
are among the 3 bundled declarations; formats match per mode.

### vue-eslint-parser@10.5.1
Exports is just `{".": "./dist/index.cjs", "./package.json": …}`. Both
modes resolve the same `dist/index.cjs`, the sibling fallback finds
`dist/index.d.cts` (the tarball's sole declaration, 6 members total), and
the `.cjs`/`.d.cts` extensions settle both formats as cjs despite there
being no `type` field at all. Nothing to shadow, nothing dangling.

### @ledgerhq/devices@8.19.1
`.` and `./helpers`, each `{import: ./lib-es/<stem>.js, require:
./lib/<stem>.js, default: ./lib/<stem>.js}`, no `types` condition, so
siblings `lib-es/index.d.ts`, `lib/index.d.ts`, `lib-es/helpers.d.ts`,
`lib/helpers.d.ts` carry the types pass (all 4 declarations in the
tarball). **Caveat:** there is no `type` field and no nested package.json
types, so every `.js`/`.d.ts` here is cjs-format — including the
`lib-es` files behind the `import` condition. Runtime and types agree
(cjs/cjs in both modes), so no A2 under the frozen definition; the
directory name promises more than the format delivers.

### @dicebear/core@11.2.1
Two bare-string entries, `.`→`./lib/index.js` and `./lite`→
`./lib/lite.js`, types by sibling (`lib/index.d.ts`, `lib/lite.d.ts`).
Root `type: module` makes both pairs esm whichever mode asks. The
tarball is declaration-heavy (39 of 81 members) but only those two
siblings matter to exports, and both are present.

### @zag-js/collapsible@1.49.5
`.` and `./anatomy`, mode-branched with `types` first in each branch.
Import: `dist/index.mjs`/`dist/index.d.mts` and
`dist/collapsible.anatomy.mjs`/`dist/collapsible.anatomy.d.mts` (esm by
extension). Require: `dist/index.js`/`dist/index.d.ts` and the anatomy
`.js`/`.d.ts` pair, cjs because the package has no `type` field. The
anatomy stem (`collapsible.anatomy`) is consistent across all four of
its files, and all targets sit in the 31-member list.

### @cloudflare/codemode@0.5.11
Six entries — `.`, `./ai`, `./mcp`, `./tanstack-ai`, `./browser`,
`./vite` — each `{types: ./dist/<stem>.d.ts, import: ./dist/<stem>.js,
require: ./dist/<stem>.js}`. Import and require deliberately converge on
the same file, and `type: module` makes that file and its declaration
esm, so the cjs pass sees an esm runtime with esm types rather than a
mismatch. No `main` field; `types: dist/index.d.ts` at top level is
Track B. All 12 named targets are members (44 total, 11 declarations).

### @primeuix/styles@3.1.1
Audited entries are `.` and `./base`, both `{types: ….d.mts, import:
….mjs, default: ….mjs}` (`dist/index.*`, `dist/base/index.*`), esm by
extension with no `type` field needed, `default` serving the cjs pass
the same esm pair. **Caveat:** `./*` → `{types: ./dist/types.d.mts,
import/default: ./dist/*/index.mjs}` is a wildcard, counted in Track B
and never resolved under the frozen rules — its `dist/types.d.mts` does
exist in the tarball, but per-subpath wildcard targets were not audited.
Only 3 declarations among 110 members, and the audited four targets are
all present.

### ink-text-input@6.0.0
Exports is a condition object, not a subpath map: `{types:
./build/index.d.ts, default: ./build/index.js}`, normalised to the root
entry. `types` comes first so nothing shadows it; `default` gives both
modes `build/index.js`, esm alongside its declaration under
`type: module`. No `main`, no top-level `types` field — exports carries
the whole contract, and both files are in the 6-member tarball.

### vinyl-file@5.0.0
Same condition-object shape as ink-text-input but at the package root:
`{types: ./index.d.ts, default: ./index.js}`. Both modes land on
`index.js` with `index.d.ts` resolved through the leading `types` key,
esm/esm via `type: module`. Five members, one declaration, no legacy
`main`/`types` fields to contradict the exports map.

### @szmarczak/http-timer@5.0.1
Bare-string exports `./dist/source/index.js`; sibling
`dist/source/index.d.ts` supplies types, `type: module` supplies esm
format for both, in both modes. The top-level `types` field reads
`dist/source` — a directory, not a declaration file — but that field is
Track B only and the exports-driven resolution never consults it. Five
members, the one declaration exactly where the sibling rule looks.

### @algolia/logger-console@5.68.0
Root entry nests the mode split inside `types` itself:
`{types: {import: ./dist/logger.d.ts, module: ./dist/logger.d.ts,
require: ./dist/logger.d.cts}, import: ./dist/logger.js, module:
./dist/logger.js, require: ./dist/logger.cjs}`. The esm types pass takes
`logger.d.ts` (esm under root `type: module`) for `logger.js`; the cjs
pass takes `logger.d.cts` for `logger.cjs` — cjs/cjs. **Caveat:**
`./src/*` → `./src/*.ts` is a wildcard into raw TypeScript sources,
Track B only, not resolved. No `main` or top-level `types` field; all
root targets present among 10 members.

### color-space@3.6.0
47 export keys, 737 members, 245 declarations. Six keys are wildcards
(`./gl/*.glsl.js`, `./gl/*.js`, `./gl/*`, `./spaces/*.js`, `./*.js`,
`./*` — Track B, unaudited), leaving 41 audited entries. 37 of those are
`{types: ./types/<…>.d.ts, default: ./<…>.js}` pairs under
`type: module`, including alias pairs that share one target
(`.`/`./index.js` → `index.js` + `types/index.d.ts`; `./lite`/
`./lite.js`, `./lut`/`./lut.js`, `./ocio`/`./ocio.js`, `./icc`/
`./icc.js`, `./wasm`/`./wasm.js`, `./util`/`./util.js`) and the `gl`
family where names shift (`./gl` → `gl/compose.js` + `types/gl.d.ts`,
`./gl/all` → `gl/index.js` + `types/gl-all.d.ts`, `./wasm/spaces` →
`wasm/spaces.js` + `types/wasm-spaces.d.ts`). **Caveats:** `./data` is
explicitly `null` (blocked, excluded from A4 by rule), and
`./data.json`, `./conformance.json`, `./color-space.wasm` →
`dist/color-space.wasm` are non-JS entries with no types, outside A3's
scope. Every standard-condition target in the 41 audited entries is a
tarball member.

## EXCL (excluded before Track A)

Gate order in collection is: `@types/` name, deprecated, then missing
`exports`, then oversize/fetch, then bundled types. So a `no_exports`
bucket means the package failed at the exports gate regardless of what
its `main`/`types` fields say; several cases below would also have
failed later gates, noted where so. None of the 20 is deprecated
(`deprecated_field=false` in every record, no `deprecated` field in the
registry documents), none is an `@types/` package, and none was excluded
for size.

### @stylexjs/babel-plugin@0.19.2 — no_exports
Registry document has `main: lib/index.js`, `types: ./lib/index.d.ts`
and a `browser: lib/index.browser.js` build, but no `exports` key at
all. Bundled types almost certainly exist; eligibility still fails
because the audit is defined over the exports map.

### @stdlib/assert-has-uint8array-support@0.2.3 — no_exports
`main: ./lib` (a directory) and `types: ./docs/types`, no `exports`, no
`type`. The stdlib layout routes everything through `main`; nothing for
the exports resolver to read.

### @egjs/hammerjs@2.0.17 — no_exports
Dual legacy fields — `main: dist/hammer.js`, `module:
dist/hammer.esm.js`, `types: src/hammer.d.ts` — but the `exports` key
is absent, so the esm/cjs split it does declare is outside the frame.

### es6-promisify@7.0.0 — no_bundled_types
The one EXCL case with a full record, and the only one that passed the
exports gate: `exports: {import: ./dist/promisify.mjs, require:
./dist/promisify.js}`, mirrored by `main`/`module`. It fails the next
gate — the 5 tarball members are `LICENSE`, `README.md`, `package.json`,
`dist/promisify.js`, `dist/promisify.mjs`, with zero `.d.ts`/`.d.mts`/
`.d.cts` and no `types`/`typings` field in package.json
(`bundled_types_count=0`, `pkg_types={'': None}`). Types, if any, live
in a separate `@types` package, which the spec excludes by design.

### jwks-rsa@4.1.0 — no_exports
`main: src/index.js` with `types: index.d.ts` at the root; no `exports`,
no `module`, no `type`. A single-entry CommonJS-style layout that never
adopted an exports map.

### asn1.js@5.4.1 — no_exports
Only `main: lib/asn1.js` — no `exports`, and also no `types`/`typings`
field, so it would have failed the bundled-types gate too had it passed
the exports gate. Bucket records the first failing gate, correctly.

### @smithy/chunked-blob-reader-native@4.5.2 — no_exports
AWS SDK style triple build declared the legacy way: `main:
./dist-cjs/index.js`, `module: ./dist-es/index.js`, `types:
./dist-types/index.d.ts`, 6 files unpacked. No `exports` key, so the
dist-cjs/dist-es split is invisible to this audit.

### nearley@2.20.1 — no_exports
`main: lib/nearley.js` plus four `bin` entries (`nearleyc`,
`nearley-test`, `nearley-unparse`, `nearley-railroad`); no `exports`
and no `types` field. Like asn1.js it fails two gates, exports first.

### find-git-root@1.1.0 — no_exports
Minimal legacy package: `main: index.js`, `types: index.d.ts`, 7 files,
no `exports`, no `type`. The declaration sits beside the entry but
without an exports map there is no NodeNext contract to audit.

### @valkey/valkey-glide-linux-x64-gnu@2.7.0 — no_exports
Platform binary package: `main: valkey-glide.linux-x64-gnu.node`, 4
files, ~17.2 MB unpacked, no `exports` and no types fields. Not an
oversize exclusion — unpacked size is under the 32 MiB compressed cap
and the bucket was assigned at the exports gate before any size check.

### pgsql-ast-parser@12.0.2 — no_exports
`main: index.js`, `types: ./index.d.ts`, 184 files; no `exports`, no
`module`. A large TypeScript-compiled package still routing through
legacy fields only.

### @stdlib/complex-float32@0.4.1 — no_exports
Same stdlib pattern as the assert package above but with a file main:
`main: lib/index.js`, `types: ./docs/types`, no `exports`. Two stdlib
cases in the sample, same reason, independently present in both
registry documents.

### react-native-modal-datetime-picker@18.0.0 — no_exports
`main: src/index.js` and the older `typings: typings/index.d.ts`
spelling rather than `types`; no `exports`. React Native source-entry
layout, outside the exports frame.

### @oxc-parser/binding-freebsd-x64@0.164.0 — no_exports
Native binding package: `main: parser.freebsd-x64.node`, 3 files, no
`exports`, no types. The `.node` binary is the whole product; there is
no JS entry whose types contract could be audited.

### world-calendars@1.0.4 — no_exports
`main: dist/index.js` only — no `exports`, no `types`/`typings`, no
`module`, across 106 files. Fails the exports gate and would fail
bundled-types next; bucket is the first gate.

### eslint-plugin-only-warn@1.2.1 — no_exports
The only EXCL case declaring `type: commonjs`, with `main:
src/only-warn.js` and `types: types/only-warn.d.ts`. Still no
`exports` key, so the explicit type declaration does not bring it into
the frame.

### @noxcturnal/noxcturnal-linux-x64-musl@0.2.4 — no_exports
musl platform binary: `main: noxcturnal.linux-x64-musl.node`, 4 files,
~12.0 MB unpacked, no `exports`, no types fields. Same shape as the
valkey and oxc binding packages; excluded for the missing exports map,
not for size.

### exceljs@4.4.0 — no_exports
`main: ./excel.js`, `types: ./index.d.ts`, `browser:
./dist/exceljs.min.js`; 519 files, ~21.8 MB unpacked — the largest
EXCL case, yet still under the size cap and bucketed at the exports
gate, which collection checks before tarball size. No `exports` key
despite the browser build.

### @amplitude/analytics-client-common@2.4.60 — no_exports
Legacy dual build: `main: lib/cjs/index.js`, `module:
lib/esm/index.js`, `types: lib/esm/index.d.ts` (types pointing into the
esm tree). No `exports`, so whether the cjs entry's types masquerade is
a question this audit never gets to ask.

### @swc/core-linux-x64-gnu@1.16.32 — no_exports
`main: swc.linux-x64-gnu.node`, 4 files, ~9.7 MB unpacked, no
`exports`, no types. Fourth native-binary case in the sample, same
first-gate reason as the other three.

## Tally

- CLEAN: 20/20 agree with the record flags (`eligible`, Track A and
  A1–A4 all false). Four carry scope caveats noted inline
  (`@streamdown/cjk`, `@ledgerhq/devices`, `agents`/`color-space`
  non-JS entries, wildcard entries in three packages); none changes a
  flag under SPEC_FREEZE.
- EXCL: 20/20 agree with the record buckets — 19 `no_exports`, 1
  `no_bundled_types` (es6-promisify). No deprecated, types-only,
  oversize or fetch/parse exclusions in this sample.
- Disagreements requiring a flag change or spec addendum: 0.
