# P110 pilot + calibration manual-audit notes (independent re-derivation)

Method: for each named case I read the full stored record in
`data/pilot_records.jsonl` / `data/day1_records.jsonl` (untruncated
`package_json.exports`, full `members`, `pkg_types`, `bucket`) and re-derived
the classification from `SPEC_FREEZE.md` alone: root + non-wildcard subpaths
(excl. `./package.json`), first-match conditions esm{node,import,default} /
cjs{node,require,default} with `types` added for the types walk, sibling
`.js→.d.ts` / `.mjs→.d.mts` / `.cjs→.d.cts`, effective format by extension
else nearest `package.json` type else cjs. Stored `a1`–`a4`/`audit` fields
were compared only after deriving. No A4 (standard-condition target absent)
was found in any of the 35 eligible cases below; every standard target named
is present in its tarball member list.

## ⚠️ FLAGS (read first)

1. **Pilot exclusions are not re-derivable from the stored records.**
   `@1password/sdk-core`, `exenv`, `pwacompat`, `tcomb-validation`, and
   `postcss-modules-extract-imports` are stored with only
   `{rank,name,latest,status,dependent_packages_count,version,deprecated_field,bucket}`
   — no `package_json`, no `members`, no `pkg_types`. Their `no_exports`
   bucket is therefore an assertion I cannot check against evidence in
   `pilot_records.jsonl` (nor in `pilot_sample.jsonl`/`frame.jsonl`, which
   carry even less). This does not contradict `PILOT_AUDIT_20.md`, but its
   "no_exports verified ✓ / 20/20" is not reproducible from the retained
   data; only 15/20 pilot cases are independently verifiable here.
2. **`bare-path` `./package` edge:** the entry `./package → ./package.json`
   is not the excluded `./package.json` entry, and a literal reading of A3
   ("runtime resolves, no types resolved, bundled types exist") would add
   it in both modes. The classifier instead treats the `.json` target as
   non-code (`runtime_format: null`) and excludes it. Classification is
   unchanged (A3 via `./posix`/`./win32` either way), but the frozen spec
   text does not state this non-JS-target exclusion — worth an addendum
   line before main, since `./package`-style entries are common.
3. **`@glimmer/syntax` shadowed-but-rescued:** the outer `types` condition
   sits after `node` and is genuinely shadowed (the stored audit even lists
   it under `shadowed`), yet nested `types` inside `node>import` /
   `node>require` resolve, so A1 correctly does not fire (A1 requires no
   types resolved). Clean verdict stands; a naive "types not first ⇒ A1"
   rule would have false-positived here.
4. **`@humanfs/node` cjs mode resolves to nothing** (exports sugar has only
   `import`). Clean under Track A because A3 needs a resolved runtime, but
   CJS consumers get no entry at all — a real defect class the frozen
   tracks do not capture.
5. **`lib0` dist declarations do not rescue its `.cjs` string entries:**
   `dist/array.d.ts` etc. exist, but the frozen sibling rule maps
   `.cjs→.d.cts` only, and no `dist/*.d.cts` exists, so those entries are
   A3 as classified. (Consistent with TS NodeNext, which likewise wants
   `.d.cts` beside `.cjs`.)

No other disagreements: every eligible case below re-derives to exactly the
stored `a1`–`a4` flags and the audit-note verdict.

## Pilot 20

### Positives (10)

1. **@visx/tooltip@4.0.0 — A2 (esm only).** Root order `types, import,
   require`. ESM: `import → esm/index.js`, esm via nested
   `esm/package.json` type=module; types walk takes `types →
   lib/index.d.ts`, cjs because root type is null and `lib/` has no nested
   package.json. esm runtime vs cjs types = A2. CJS: `require →
   lib/index.js` (cjs) against the same `lib/index.d.ts` — matched, clean.
   All 8 declarations live under `lib/`; none beside the esm build.
2. **@solana/codecs-strings@8.7.0 — A1+A3 (both modes).** Exports is a
   root condition object (sugar), order `edge-light, workerd, browser,
   node, react-native, types`. The custom conditions are skipped, so
   `node` is the first standard match and `types` last is shadowed:
   esm `node>import → dist/index.node.mjs`, cjs `node>require →
   dist/index.node.cjs`. Sibling `dist/index.node.d.mts` /
   `dist/index.node.d.cts` are both absent; the 10 bundled declarations
   sit in `dist/types/` behind the unreachable `types →
   dist/types/index.d.ts`. Hence A1 (shadowed, nothing resolved) and A3
   in both modes, root type=commonjs notwithstanding.
3. **jotai-x@2.3.4 — A2 (esm only).** Order `types, import, module,
   require` (`module` is custom and in any case after `import`). ESM
   runtime `dist/index.mjs` (esm by extension) vs types `dist/index.d.ts`
   (cjs, root type null) = A2 — even though `dist/index.d.mts` is in the
   tarball, the `types` condition points at the `.d.ts`, so the `.d.mts`
   is unreachable. CJS `require → dist/index.js` (cjs) matches the types.
4. **@react-aria/calendar@3.10.1 — A2 (esm only).** Order `source, types,
   import, require`; `source → ./src/index.ts` is custom and skipped.
   ESM `import → dist/import.mjs` vs types `dist/types/src/index.d.ts`
   (the sole bundled declaration, cjs under null root type) = A2. CJS
   `require → dist/main.js` (cjs) matches. The `module` field
   (`dist/module.js`) plays no part under exports resolution.
5. **@stitches/react@1.2.8 — A1+A3 (root both modes; `./global` A3).**
   Root type=module, order `require, import, types` — types last, shadowed
   in both modes: esm `import → dist/index.mjs`, cjs `require →
   dist/index.cjs`, siblings `dist/index.d.mts`/`dist/index.d.cts` absent,
   the 8 declarations under `types/` (incl. shadowed `types/index.d.ts`)
   unreachable. `./global` is a bare string `dist/index.global.js` (esm
   via root type=module) with no `types` condition and no
   `dist/index.global.d.ts` sibling: A3 in both modes, but not A1 since
   nothing was shadowed.
6. **@sentry/vercel-edge@11.29.0 — A2 (esm only).** Nested form:
   `import{types, default}`, `require{types, default}`. ESM runtime
   `import>default → build/esm/index.js`, esm via `build/esm/package.json`
   type=module; types `import>types → build/types/index.d.ts`, cjs (root
   type null, no nested package.json under `build/types/`). A2. CJS
   `require>default → build/cjs/index.js` (cjs) matches the same types.
7. **lib0@0.2.121 — A2+A3, at scale.** Root type=module; 147 audited
   entries (plus excluded `./package.json`): 52 condition entries
   `types,module,import,require`, 45 `./<name>.js` strings, 45
   `./dist/<name>.cjs` strings, 4 special condition entries
   (`./hash/sha256`, `./logging`, `./webcrypto`, `./performance`), and
   `./isomorphic`. A2 fires on 56 cjs entry-modes: every condition entry's
   `require → dist/*.cjs` (cjs) against its first-position `types →
   *.d.ts`, which is esm under type=module; the 4 specials reach the same
   mismatch via `node>require → dist/*.node.cjs` after skipping
   `deno`/`bun`/`browser`/`react-native`. Their esm sides
   (`import → *.js`, or `node>default → *.node.js`) match the esm types.
   A3 fires on 94 entry-modes: the 45 `./dist/*.cjs` strings in both modes
   (90; no `.d.cts` siblings — see flag 5), `./isomorphic.js` string in
   both modes (no `isomorphic.d.ts` among the 251 bundled declarations),
   and `./isomorphic` in both modes (order `module,import,require`, no
   `types` condition at all; esm `isomorphic.js`, cjs
   `dist/isomorphic.cjs`, neither with a sibling). The 45 `./<name>.js`
   strings are clean via sibling `<name>.d.ts` (esm/esm). Root itself is
   A2-cjs (`require → dist/index.cjs` vs `types → index.d.ts` esm), so
   this is not a subpath-only positive.
8. **tabster@8.9.0 — A2 (cjs only).** Root type=module, order `types,
   import, require`, types `dist/esm/index.d.ts` (esm). ESM `import →
   dist/esm/index.js` (esm) matches; CJS `require → dist/cjs/index.cjs`
   (cjs) against esm types = A2 (FalseCJS direction). `./dist/*` wildcard
   is Track B only and correctly excluded; 41 declarations all under
   `dist/esm/`.
9. **@swagger-api/apidom-parser-adapter-json@1.16.0 — A2 (cjs only).**
   Sugar root, order `types, node{import, require}, browser, default`,
   root type=module so the single declaration
   `types/apidom-parser-adapter-json.d.ts` is esm. Both modes resolve
   through `node` (first standard condition after types): esm
   `node>import → src/adapter-node.mjs` matches; cjs `node>require →
   src/adapter-node.cjs` does not = A2. `browser` and the trailing
   `default → src/adapter-node.cjs` are never reached in either mode.
10. **@intlify/core-base@11.6.0 — A2 (esm only).** Order `types, import,
    browser, node{import{production,development,default},
    require{production,development,default}}`, root type null, one
    declaration `dist/core-base.d.ts` (cjs). ESM stops at `import →
    dist/core-base.mjs` (esm) before ever reaching `node`: A2. CJS skips
    `import` and custom `browser`, then `node>require` skips custom
    `production`/`development` and lands on `default → index.js` (cjs),
    matching the types. `./dist/*` wildcard excluded as Track B.

### Clean (5)

11. **@trivago/prettier-plugin-sort-imports@7.0.0 — clean.** Order
    `types, default` only; both modes take `default → lib/src/index.js`,
    esm under root type=module, types `lib/src/index.d.ts` likewise esm.
    No import/require split to masquerade through; 28 declarations under
    `lib/src/`.
12. **victory-native@45.0.0 — clean, but only because both modes are
    really CJS.** Order `types, react-native, import, require, default`;
    custom `react-native → src/index.ts` skipped, and `import` and
    `require` both point at `dist/index.js`, which is cjs-format under
    null root type — so the "esm" mode runtime is a CJS file matching
    types `dist/index.d.ts` (cjs). The trailing `default → src/index.ts`
    is never selected and the target exists in the 674 members, so no
    A4. 224 bundled declarations, all under `dist/`.
13. **@udecode/react-hotkeys@52.0.11 — clean.** Root is a bare string
    `./dist/index.js` (plus excluded `./package.json`); type=module makes
    it esm in both modes, sibling `dist/index.d.ts` (the only declaration
    in 4 members) is esm. No condition order to get wrong.
14. **@allurereport/summary@3.34.1 — clean.** Same string-root shape:
    `. → dist/index.js`, esm under type=module, sibling
    `dist/index.d.ts` esm; the second declaration `dist/generators.d.ts`
    is not referenced by exports. Both modes identical.
15. **path-key@4.0.0 — clean.** Exports is the string `"./index.js"` with
    no `main`/`types` fields at all; type=module, sibling `index.d.ts`
    present, esm/esm in both modes. The minimal correct package.

### Excluded (5) — see flag 1

16. **@1password/sdk-core@0.6.0** (rank 9030, active, not deprecated):
    bucket `no_exports` asserted; record retains no package.json/members
    to verify against. **Unverifiable from stored data.**
17. **exenv@1.2.2** (rank 6090, active, not deprecated): same — bucket
    asserted, evidence fields absent. **Unverifiable.**
18. **pwacompat@2.0.17** (rank 14139, active, not deprecated): same.
    **Unverifiable.**
19. **tcomb-validation@3.4.1** (rank 10362, active, not deprecated):
    same. **Unverifiable.**
20. **postcss-modules-extract-imports@3.1.0** (rank 2119, active, not
    deprecated): same. **Unverifiable.**

## Calibration 20 (Day-1, non-pilot)

1. **@nivo/theming@0.99.0 — A2 (esm only).** Order `types, import,
   require`, root type null. ESM `import → dist/nivo-theming.mjs` vs
   types `dist/types/index.d.ts` (cjs) = A2. CJS `require →
   dist/nivo-theming.cjs.js` — note the `.cjs.js` name still ends in
   `.js`, so format comes from the null root type: cjs, matching types.
2. **zod-openapi@6.0.3 — clean.** No `types` condition anywhere: `.` and
   `./api` are each `import → lib/*.mjs`, `require → lib/*.cjs`, rescued
   by exact siblings `lib/index.d.mts`/`lib/index.d.cts` and
   `lib/api.d.mts`/`lib/api.d.cts`. The nested `api/package.json`
   (type=module) is a red herring — no export target lives under `api/`.
   (The calibration note's "@zod/source" custom-condition remark does not
   correspond to anything in this record's exports; no custom conditions
   are present here.)
3. **@solana/signers@8.7.0 — A1+A3 (both modes).** Same Solana shape as
   pilot case 2, independently confirmed: sugar root ordered
   `edge-light, workerd, browser, node, react-native, types`; `node`
   wins in both modes (`dist/index.node.mjs` / `dist/index.node.cjs`),
   `types → dist/types/index.d.ts` shadowed last, no
   `dist/index.node.d.mts`/`.d.cts` siblings among the 23 declarations
   in `dist/types/`. A1+A3 both modes.
4. **@allurereport/plugin-agent@3.34.1 — clean.** String root
   `. → dist/index.js`, type=module, sibling `dist/index.d.ts` esm;
   18 declarations under `dist/`, both modes identical.
5. **bare-path@3.1.3 — A3 (subpaths only).** Root `types, default`:
   `default → index.js` cjs (null root type) with types `index.d.ts`
   cjs — clean, so root-only Track A is false. But `./posix →
   lib/posix.js` and `./win32 → lib/win32.js` are bare strings with no
   `lib/posix.d.ts`/`lib/win32.d.ts` siblings; the sole bundled
   declaration is the root `index.d.ts`, which satisfies A3's
   "bundled types exist" while covering neither subpath. A3 in both
   modes for both subpaths. (`./package → package.json`: flag 2.)
6. **react-native-uuid@4.0.1 — clean.** Order `react-native{…}, import{
   types, default}, require{types, default}`; the custom `react-native`
   block (with its `.native` variants) is skipped entirely. ESM:
   `import>default → dist/esm/index.js`, esm via `dist/esm/package.json`
   type=module, types `dist/esm/index.d.ts` esm. CJS: `require>default →
   dist/cjs/index.js`, cjs via `dist/cjs/package.json` type=commonjs
   (root is also commonjs), types `dist/cjs/index.d.ts` cjs. Nested
   package.json types do the work here.
7. **@humanfs/node@0.17.0 — clean (with flag 4).** Sugar root with a
   single `import{types, default}`: esm runtime `src/index.js` (esm,
   root type=module), types `dist/index.d.ts` (esm) — matched. CJS mode
   matches no condition (`node`/`require`/`default` all absent at top
   level; the `default` is nested inside `import`), so runtime is null
   and no A-code fires. Correct per spec; a CJS consumer nonetheless
   cannot load the package.
8. **victory-scatter@38.2.1 — clean.** `import → dist/index.mjs`,
   `require → dist/index.cjs`, no `types` condition; siblings
   `dist/index.d.mts` and `dist/index.d.cts` resolve each mode in its
   own format. The extra `dist/victory-scatter.d.mts`/`.d.cts` pair is
   unreferenced by exports.
9. **@glimmer/syntax@0.97.0 — clean (flag 3).** Order `node{require{
   types, default}, import{types, default}}, types, default`, root
   type=module, 6 members, 2 declarations. ESM enters `node`, skips
   `require` (not in the esm set), takes `import`: runtime
   `dist/es/index.js` esm, types `dist/es/index.d.ts` esm. CJS takes
   `node>require`: runtime `dist/cjs/index.cjs`, types
   `dist/cjs/index.d.cts`. The outer `types → dist/es/index.d.ts` after
   `node` is shadowed in both modes, but nested types resolve, so no A1
   and no A2 — the attw-correct outcome.
10. **@turf/helpers@7.5.1 — clean.** Textbook nested form:
    `import{types → dist/esm/index.d.ts, default → dist/esm/index.js}`
    (esm/esm under root type=module) and `require{types →
    dist/cjs/index.d.cts, default → dist/cjs/index.cjs}` (cjs/cjs).
    Only 2 declarations in 9 members, both wired correctly. (The
    top-level `types` field points at the esm declaration, but exports
    resolution never consults it.)
11. **@fluentui/react-tags@9.9.10 — clean.** `import{types →
    dist/index.d.ts, default → lib/index.js}`: runtime esm under root
    type=module, types esm. `require{types → dist/index.d.cts, default →
    lib-commonjs/index.cjs}`: cjs/cjs. Just 2 declarations among 198
    members, split one per mode exactly as needed; no `types` field.
12. **@simplewebauthn/browser@14.2.0 — clean.** `import → esm/index.js`,
    `require → script/index.js`, no `types` condition; siblings
    `esm/index.d.ts` and `script/index.d.ts` resolve, and their formats
    come from nested package.json files — `esm/` type=module (esm),
    `script/` type=commonjs (cjs) — while the root type is null. Without
    the nested types this would misread as cjs/cjs and false-positive
    A2 on the esm side. 42 declarations mirrored across both trees.
13. **retext-stringify@4.0.0 — clean.** Exports string `"./index.js"`,
    type=module, sibling `index.d.ts` present: esm/esm both modes, no
    main/types fields. 6 members, 2 declarations.
14. **@turf/boolean-contains@7.5.1 — clean.** Independently the same
    correct Turf wiring as case 10: `import{types dist/esm/index.d.ts,
    default dist/esm/index.js}`, `require{types dist/cjs/index.d.cts,
    default dist/cjs/index.cjs}`, root type=module. No masquerading in
    either direction.
15. **string-collapse-leading-whitespace@8.0.0 — clean.** Sugar root
    ordered `types, script, default`; custom `script →
    dist/string-collapse-leading-whitespace.umd.js` is skipped (and
    excluded from A4), both modes take `default →
    dist/string-collapse-leading-whitespace.esm.js`, esm under root
    type=module, types `types/index.d.ts` esm. The `.esm.js` infix is
    cosmetic; format comes from package type.
16. **aws-jwt-verify@5.2.1 — A2 (esm, all 13 entries).** Root plus 12
    subpaths (`./assert`, `./alb-cache`, `./alb-verifier`, `./cache`,
    `./cognito-verifier`, `./error`, `./https`, `./jwk`, `./jwt`,
    `./jwt-model`, `./jwt-verifier`, `./safe-json-parse`), each ordered
    `types, import, require` with types at the package root
    (`index.d.ts`, `assert.d.ts`, …) where root type=commonjs makes them
    cjs. ESM `import → dist/esm/<name>.js` is esm via
    `dist/esm/package.json` type=module: A2 on all 13. CJS `require →
    dist/cjs/<name>.js` is cjs via `dist/cjs/package.json`
    type=commonjs, matching the root declarations. Root is positive, so
    not subpath-only.
17. **hast-util-has-property@3.0.0 — clean.** Exports string
    `"./index.js"`, type=module, sibling `index.d.ts`: esm/esm both
    modes; 7 members, 2 declarations, no main/types fields.
18. **amazon-cognito-identity-js@10.0.4 — clean.** Three entries (`.`,
    `./browser`, `./server`), each `import{types → dist[/browser|/server]/
    index.d.ts, default → …/index.js}` (esm/esm under root type=module)
    and `require{types → …/index.d.cts, default → …/index.cjs}`
    (cjs/cjs). 8 declarations cover all six entry-modes with the right
    format each time.
19. **@csstools/postcss-syntax-descriptor-syntax-production@2.0.2 —
    clean.** Order `types, default`; both modes `default →
    dist/index.mjs` (esm by extension), types `dist/index.d.ts` — esm
    here, not cjs, because root type=module. A `.d.ts` beside an `.mjs`
    is fine when package type says module; contrast jotai-x (pilot 3),
    where null root type made the same pairing A2.
20. **@percy/config@1.33.2 — A3 (subpaths only).** Root `types, default`:
    `default → dist/index.js` esm (type=module), types
    `types/index.d.ts` esm — clean root. `./utils → dist/utils/index.js`
    and `./test/helpers → test/helpers.js` are bare strings with no
    siblings (`dist/utils/index.d.ts`, `test/helpers.d.ts` absent); the
    package's only declaration is the root `types/index.d.ts`. A3 in
    both modes for both subpaths; root-only Track A false.

## Tallies

- **Pilot: 15/20 independently verified** (10 positives + 5 clean
  re-derive exactly, 0 disagreements); the 5 `no_exports` exclusions are
  **unverifiable from the stored records** (flag 1), so a 20/20 claim
  cannot be reproduced from retained evidence.
- **Calibration: 20/20 agreement** (5 positives — @nivo/theming A2,
  @solana/signers A1+A3, bare-path A3, aws-jwt-verify A2, @percy/config
  A3 — and 15 clean; all re-derive exactly as stored, 0 disagreements;
  edge cases in flags 2–4 noted).

## R2 addendum: pilot exclusions verified against registry (2026-12-26)
The 5 pilot no_exports records store no package_json/members. Verified 2026-12-26 against the npm registry version document for the exact recorded version (static metadata only): @1password/sdk-core@0.6.0 exports absent (main nodejs/core.js, types nodejs/core.d.ts); exenv@1.2.2 exports absent (main index.js); pwacompat@2.0.17 exports absent (main pwacompat.min.js, module src/pwacompat.js); tcomb-validation@3.4.1 exports absent (main index.js, typings index.d.ts); postcss-modules-extract-imports@3.1.0 exports absent (main src/index.js). So pilot audit is 20/20 with this registry re-verification; from retained records alone it was 15/20 verifiable + 5 unverifiable, disclosed honestly.
