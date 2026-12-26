# P110 main POS manual-audit notes (40 cases)

Method, in brief: each case below was re-derived from its full record in
`data/main_records.jsonl` (untruncated `package_json.exports`, full `members`
list, `pkg_types`), applying the frozen rules in `SPEC_FREEZE.md` — root plus
non-wildcard subpaths excluding `./package.json`; first-match conditions
esm{node,import,default} / cjs{node,require,default}, with `types` added for
the types walk; sibling declarations `.js`→`.d.ts`, `.mjs`→`.d.mts`,
`.cjs`→`.d.cts`; effective format from extension, else nearest `package.json`
`type`, else cjs. No target package code was executed or read. "Nearest type"
below names the `pkg_types` entry that governs a `.js`/`.d.ts` path; `.mjs`,
`.cjs`, `.d.mts` and `.d.cts` carry their format in the extension regardless.

> **Disagreement flagged up front — case 29, `@math.gl/geospatial`, A3.**
> Under a literal reading of the frozen A3 wording ("runtime resolves, no
> types resolved, bundled types exist"), the string entry
> `./crs-projjson.schema.json` → `./src/crs/projjson.schema.json` resolves in
> both modes with no types beside it, in a tarball carrying 627 bundled
> declarations — that is A3, yet the record has `a3=false`. The record's
> behaviour is only consistent with an unstated JS-target restriction on A3
> (a `.json` schema asset is not a typed entry point, so excluding it is
> substantively sensible), but that restriction is not in `SPEC_FREEZE.md` as
> written. I have not forced agreement: the tally at the end counts this as
> 39/40 exact flag agreement, 40/40 if the JS-only reading of A3 is adopted.
> No other case disagreed on any of `track_a`/`a1`–`a4`. In particular, no
> case produced A4: every standard-condition target in all 40 records is
> present in its tarball (the one absent target found anywhere,
> `@storybook/react-webpack5`'s custom `code` condition, is custom-condition
> and therefore excluded from A4 by the frozen rule).

## Cases

1. **@module-federation/rspack@2.9.7 — A2 (esm, all 3 entries).** The root,
   `./plugin` and `./remote-entry-plugin` all use the same nested shape,
   `import:{types,default}` beside `require:{types,default}`, with one shared
   declaration per entry (`dist/index.d.ts`, `dist/plugin.d.ts`,
   `dist/remote-entry-plugin.d.ts`). Root `pkg_types` is `{'': None}`, so each
   `.d.ts` is cjs-format; the esm walk lands on `dist/index.mjs` /
   `dist/plugin.mjs` / `dist/remote-entry-plugin.mjs` (esm by extension),
   giving the masquerade three times over, while cjs pairs `dist/*.js`
   (cjs under the typeless root) with the same declarations cleanly. Four
   further declarations (`dist/logger.d.ts`, `dist/ModuleFederationPlugin.d.ts`
   etc.) are bundled but referenced by no export condition.

2. **tiny-lru@13.1.1 — A2 (cjs, root only).** A single flat condition object
   `{types, import, require}` and a six-member tarball with exactly one
   declaration, `types/lru.d.ts`, sitting under root `type: module`, hence
   esm-format. That suits the esm runtime `dist/tiny-lru.js` (also esm via
   the root type) but not the cjs runtime `dist/tiny-lru.cjs`, whose
   extension makes it cjs against an esm declaration — the whole finding is
   that one shared `types/` file serving both modes.

3. **tiny-secp256k1@2.2.5 — A3 (cjs, root).** There is no `types` condition
   anywhere; resolution hangs on siblings. The esm walk goes
   `node`→`import` (the custom `module` key inside `node` is skipped, as is
   the top-level custom `browser`) to `lib/index.js`, esm under root
   `type: module`, and finds sibling `lib/index.d.ts`. The cjs walk goes
   `node`→`require` to `lib/cjs/index.cjs`, where the sibling would be
   `lib/cjs/index.d.cts` — absent from the 28 members, even though eight
   declarations exist under `lib/` and the legacy `types` field points at
   `lib/index.d.ts`. Exports resolution never consults that field, so cjs
   types are dropped: A3, and not A1, since no `types` condition exists to
   be shadowed.

4. **@deck.gl/core@10.0.0 — A2 (cjs, all 3 entries).** Root, `./sql` and
   `./arrow` each put `types` first, then `import`/`require`; root and
   `./arrow` also carry a custom `visgl:webgl-only` branch (targets under
   `dist.webgl-only/`, present in the 1,111 members, excluded from the
   standard walks). Root `type: module` makes every `.d.ts`
   (`dist/index.d.ts`, `dist/arrow/upstream-math/sql-parser.d.ts`,
   `dist/arrow/upstream-luma/arrow-converter.d.ts`) esm-format, matching the
   `import` `.js` runtimes but not the `require` `.cjs` runtimes
   (`dist/index.cjs`, `…/sql-parser.cjs`, `…/arrow-converter.cjs`) — three
   cjs masquerades in a tarball with 156 bundled declarations.

5. **vite-plugin-singlefile@2.3.4 — A2 (cjs, root).** This one has the nested
   `package.json` structure the others lack: `pkg_types` is
   `{'dist/cjs': 'commonjs', 'dist/esm': 'module', '': 'module'}`. The single
   `types` condition points into the esm tree,
   `dist/esm/declarations/index.d.ts` (esm via `dist/esm`), pairing correctly
   with `import` → `dist/esm/index.js` but masquerading against `require` →
   `dist/cjs/index.js` (cjs via `dist/cjs`). A cjs-side declaration,
   `dist/cjs/declarations/index.d.ts`, is in the tarball yet no condition
   references it.

6. **web3-eth-contract@4.7.2 — A2 (esm, root), the mirror image of case 5.**
   Here the root is typeless (`'': None`) with `lib/esm: module` and
   `lib/commonjs: commonjs` nested types, and the `types` condition points
   at `lib/types/index.d.ts` — outside both nested trees, so it inherits the
   typeless root and is cjs-format. That fits `require` →
   `lib/commonjs/index.js` and clashes with `import` → `lib/esm/index.js`
   (esm via `lib/esm`). The tarball duplicates all nine declarations under
   both `lib/types/` and `lib/commonjs/`; the `lib/commonjs/` copies are
   never named by `exports`.

7. **svelte@5.63.0 — A2 (cjs, `./compiler`) plus A3 (both modes, 9
   `./internal…` entries).** The widest map in this sample after case 29: 26
   entries, of which `./package.json` is excluded, `./action` and
   `./elements` are types-only (no runtime condition at all, so neither A3
   nor A4), and most public subpaths (`./animate`, `./store`, `./legacy`, …)
   share `types/index.d.ts` with a `default` runtime under root
   `type: module`, esm on both sides; custom `svelte-custom-renderer`,
   `worker` and `browser` branches are skipped by the standard walks. Two
   distinct defects hide in that uniformity. First, `./compiler` is the only
   entry with a `require` condition, landing on `compiler/index.js` under
   the nested `compiler: commonjs` type — cjs runtime against the esm
   `types/index.d.ts`, an A2 that the esm walk (`default` →
   `src/compiler/index.js`) does not share. Second, the nine
   `./internal`, `./internal/client`, `./internal/disclose-version`,
   `./internal/init-operations`, `./internal/flags/{async,legacy,tracing,custom-renderer}`
   and `./internal/server` entries have only `default` (plus customs on two
   of them) and no sibling declaration beside e.g. `src/internal/index.js`
   or `src/internal/flags/async.js` among the 15 bundled `.d.ts` files —
   A3 in both modes, since `default` serves esm and cjs alike.

8. **@jest/test-sequencer@30.5.2 — A2 (esm, root).** Five members, one
   declaration (`build/index.d.ts`), typeless root. Condition order is
   `types, require, import, default`; the esm walk skips `require` and takes
   `import` → `build/index.mjs` (esm by extension) against the cjs-format
   `build/index.d.ts`, while cjs takes `require` → `build/index.js` and
   matches. `./package.json` is the only other entry.

9. **@univerjs/sheets-formula@1.7.0 — A1+A3 (both modes, all 4 non-wildcard
   entries).** Every condition object is ordered `import, require, types` —
   `types` last — so the types walk hits a runtime condition first at root
   (`lib/es/index.js` / `lib/cjs/index.js`), `./worker`
   (`lib/es/worker.js` / `lib/cjs/worker.js`), `./facade` and its alias
   `./lib/facade` (`lib/es/facade.js` / `lib/cjs/facade.js`), and the
   shadowed targets (`lib/types/index.d.ts`, `lib/types/worker.d.ts`,
   `lib/types/facade/index.d.ts`) are never reached. No sibling declaration
   rescues any of them (nothing beside the `lib/es/` or `lib/cjs/` files;
   all 52 declarations live under `lib/types/`), so each is A1 and, runtime
   resolving with no types, also A3. Root is typeless, so the `.js`
   runtimes are cjs-format in both modes. Three wildcard entries (`./*`,
   `./locale/*`, `./lib/*`) are out of scope for Track A and were not
   resolved.

10. **@mastra/memory@1.45.0 — A2 (cjs, all 3 entries).** Root, `./processors`
    and `./hooks` repeat the nested `import:{types,default}` /
    `require:{types,default}` shape under root `type: module`, sharing one
    `.d.ts` per entry across modes (`dist/index.d.ts`,
    `dist/processors/index.d.ts`, `dist/hooks.d.ts`, all esm-format). The
    `require` defaults are `.cjs` files (`dist/index.cjs`,
    `dist/processors/index.cjs`, `dist/hooks.cjs`), so each cjs pairing
    masquerades; esm pairings (`dist/index.js` etc.) agree. The odd
    `pkg_types` entry `dist/_types/@internal_ai-sdk-v4@0.0.103: module`
    governs none of the export targets. 85 declarations are bundled.

11. **@e965/xlsx@0.20.3 — A1+A3 (16 entries, with one sibling rescue).**
    Every one of the 16 entries puts `types` after `import` and/or
    `require`, so the types condition is shadowed throughout: at the root
    (`xlsx.mjs` esm / `xlsx.js` cjs under the typeless root, shadowed
    `types/index.d.ts`), in the single-mode aliases `./xlsx.mjs` and
    `./xlsx.js`, in the six `dist/xlsx.{core,full,mini}.min[.js]` entries
    (both modes landing on the same minified `.js`, cjs-format, shadowed
    `types/index.d.ts` again), in the three `zahl` entries (shadowed
    `dist/zahl.d.ts`; note the sibling for `dist/xlsx.zahl.mjs` would be
    `dist/xlsx.zahl.d.mts`, which does not exist — the bundled file is
    `dist/zahl.d.ts`), and in the esm side of the `cpexcel` entries
    (`dist/cpexcel.full.mjs`, shadowed `dist/cpexcel.d.ts`). The exception
    that proves the A1 definition: on the cjs side of `./dist/cpexcel`,
    `./dist/cpexcel.js` and `./dist/cpexcel.full`, the runtime
    `dist/cpexcel.js` has a real sibling `dist/cpexcel.d.ts` in the
    26-member tarball, so types do resolve despite the shadowing and those
    three mode-walks are neither A1 nor A3. Only three declarations are
    bundled in total (`types/index.d.ts`, `dist/zahl.d.ts`,
    `dist/cpexcel.d.ts`), and the first two are unreachable through
    `exports` in any mode that has a runtime.

12. **cloudflare-video-element@1.3.6 — A2 (cjs, both entries).** Root and
    `./react` are `types, import, require, default` objects; `pkg_types`
    splits `{'dist/cjs': 'commonjs', '': 'module'}`. Declarations
    `dist/cloudflare-video-element.d.ts` and `dist/react.d.ts` sit in
    `dist/` under the module root (esm), matching the `import` runtimes
    beside them, but `require` dives into `dist/cjs/…js` (cjs via the nested
    type) against those esm declarations. A third declaration,
    `cloudflare-video-element.d.ts` at the tarball root, is referenced by
    nothing.

13. **@storybook/react-webpack5@11.1.0 — A3 (both modes, `./preset`).**
    Root and `./node` are well formed for this audit's purposes:
    `types` first (`dist/index.d.ts`, `dist/node/index.d.ts`), a custom
    `code` condition second, `default` runtime third, everything esm under
    root `type: module`. The `code` targets `./src/index.ts` and
    `./src/node/index.ts` are absent from the 23 members, but custom
    conditions are excluded from A4, so that absence is not a finding here.
    The finding is `./preset`, a bare string `./dist/preset.js` with no
    `types` condition and no sibling `dist/preset.d.ts` (the three bundled
    declarations are `dist/index.d.ts`, `dist/node/index.d.ts` and a chunk
    file) — A3 in both modes. A top-level `preset.js` also ships, but
    `exports` does not point at it.

14. **@humanwhocodes/module-importer@1.0.1 — A3 (both modes, root).** The
    exports value is a bare condition object, `{require, import}`, with no
    `types` key at all. Esm takes `src/module-importer.js` (esm under root
    `type: module`), cjs takes `src/module-importer.cjs`; the siblings
    `src/module-importer.d.ts` and `src/module-importer.d.cts` are both
    absent, because the two bundled declarations live in a different tree
    (`dist/module-importer.d.ts` and `dist/module-importer.d.cts`, the pair
    the legacy `types` field half-names). Nothing is shadowed — there is
    simply no types route in `exports` — so A3 without A1.

15. **@supabase/phoenix@0.4.5 — A2 (esm, root).** Nested
    `import:{types,default}` / `require:{types,default}` sharing
    `priv/static/types/index.d.ts`, which under the typeless root is
    cjs-format. Cjs runtime `priv/static/phoenix.cjs.js` is a `.js` file
    under that same typeless root, hence cjs despite the `.cjs` in its
    name, and matches; esm runtime `priv/static/phoenix.mjs` is esm by
    extension and masquerades against the cjs declaration. Twelve
    declarations ship under `priv/static/types/`.

16. **color2k@2.2.0 — A2 (esm, root); the array form.** Root `exports` is an
    array: a condition object `{types, import, default}` followed by a bare
    fallback string `./dist/index.exports.require.cjs.js`. The first element
    resolves in both modes, so the fallback is never the operative target.
    There is no `require` condition — cjs arrives via `default` →
    `dist/index.exports.require.cjs.js` (cjs under the typeless root,
    matching `dist/index.d.ts`), while esm takes `import` →
    `dist/index.exports.import.es.mjs` (esm by extension) against that
    cjs-format declaration. 26 per-function declarations sit in `dist/`
    alongside `dist/index.d.ts`.

17. **@remotion/media-utils@4.0.551 — A2 (esm, root).** Condition order at
    the root is `types, module, import, require`: the custom `module` key
    (pointing at the same `dist/esm/index.mjs` as `import`) is skipped by
    the standard walks and does not shadow `types`, which precedes it.
    `dist/index.d.ts` under the typeless root is cjs-format, matching
    `require` → `dist/index.js` and masquerading against `import` →
    `dist/esm/index.mjs`. `./package.json`, listed first in the map, is
    excluded; 33 declarations are bundled under `dist/`.

18. **expo-status-bar@58.0.6 — A3 (both modes, `./app.plugin.js`).** The
    root is the most elaborate types construction in the sample: `types` is
    itself an object, `{expo-source: ./src/index.ts, default:
    ./build/index.d.ts}`, so the types walk skips the custom `expo-source`
    key and takes the nested `default`; runtime likewise skips a top-level
    `expo-source` and takes `default` → `build/index.js`, cjs on both sides
    under the typeless root, in both modes (there is no `import`/`require`
    split). `./plugin` is a bare string `plugin/build/index.js` rescued by
    its sibling `plugin/build/index.d.ts`. What remains is
    `./app.plugin.js` → `app.plugin.js`, a bare string whose sibling
    `app.plugin.d.ts` does not exist among the eight bundled declarations —
    A3 in both modes, and the reason this package is positive at all.

19. **chart.js@4.6.4 — A2 (cjs, all 3 entries).** Root, `./auto` and
    `./helpers` are uniform `types, import, require` objects, and unusually
    the nested types reinforce rather than relieve the problem: `pkg_types`
    is `{'auto': 'module', 'helpers': 'module', '': 'module'}`, so
    `dist/types.d.ts`, `auto/auto.d.ts` and `helpers/helpers.d.ts` are all
    esm-format, as are the `import` `.js` runtimes, while every `require`
    runtime is a `.cjs` file (`dist/chart.cjs`, `auto/auto.cjs`,
    `helpers/helpers.cjs`). Three cjs masquerades; 92 declarations bundled,
    most under `dist/`.

20. **ndarray-lanczos@0.3.0 — A2 (cjs, root).** A flat
    `{types, require, default}` object with no `import` key: esm falls
    through to `default` → `dist/ndarray-lanczos.modern.js` (esm under root
    `type: module`, matching `dist/src/index.d.ts`, also esm under that
    root), and cjs takes `require` → `dist/ndarray-lanczos.cjs` against the
    same esm declaration. Only three declarations ship
    (`dist/src/index.d.ts`, `dist/src/convolve.d.ts`,
    `dist/vendor/filters.d.ts`), none of them a `.d.cts` for the cjs side.

21. **jest-matcher-utils@30.5.2 — A2 (esm, root).** Same Jest shape as case
    8 — `types, require, import, default`, six members, single declaration
    `build/index.d.ts`, typeless root — and the same outcome by the same
    route: esm skips `require`, takes `import` → `build/index.mjs` against
    the cjs-format declaration; cjs takes `require` → `build/index.js` and
    agrees. The `default` duplicate of the cjs file is reached by neither
    standard walk.

22. **@levischuck/tiny-cbor@0.4.2 — A2 (cjs, root).** The two runtime trees
    carry opposite nested types, `esm: module` and `script: commonjs`, over
    a typeless root. The single `types` condition points into the esm tree
    (`esm/index.d.ts`, esm via `esm/`), pairing with `import` →
    `esm/index.js` and masquerading against `require` → `script/index.js`
    (cjs via `script/`). A parallel cjs-side declaration tree exists —
    `script/index.d.ts`, `script/cbor/cbor.d.ts`,
    `script/cbor/cbor_internal.d.ts` mirroring the three under `esm/` — but
    `exports` never names it.

23. **@solana/rpc-spec@8.7.0 — A1+A3 (both modes, root).** The root condition
    object is a stack of environment keys — `edge-light`, `workerd`,
    `browser`, then standard `node`, then custom `react-native`, and only
    then `types` last. The custom branches do not shadow anything (they are
    skipped), but `node` does: both standard walks enter `node` and take
    `import` → `dist/index.node.mjs` (esm) or `require` →
    `dist/index.node.cjs` (cjs) before the types walk can reach the
    trailing `types` → `dist/types/index.d.ts`. Siblings
    `dist/index.node.d.mts` / `dist/index.node.d.cts` are absent (the four
    bundled declarations are all under `dist/types/`), so the shadowing is
    unrescued: A1, and with runtime resolving typelessly, A3. Root
    `type: commonjs` is explicit in `pkg_types` but governs neither runtime,
    both being extension-typed.

24. **@fortawesome/free-brands-svg-icons@7.3.1 — A2 (esm, three alias
    entries).** The largest tarball here by declaration count: 1,224
    members, 610 of them `.d.ts` icon files. Only three non-wildcard
    entries exist — `.`, `./index`, `./index.js` — and they are identical
    `types, import, require, default` objects pointing at `index.d.ts`,
    `index.mjs`, `index.js`, `index.js`. Under the typeless root the
    declaration is cjs-format, so each alias masquerades in esm mode
    (`index.mjs` against `index.d.ts`) and agrees in cjs mode. The
    `./*` → `./*.js` wildcard that exposes the individual icons is out of
    Track A scope, so the 610 per-icon declarations play no part in the
    derivation.

25. **@aws-amplify/api@6.4.4 — A2 (esm, all 3 entries).** Root and
    `./internals` lead with a custom `react-native` key before `types`;
    because custom keys are skipped rather than matched, `types` is not
    shadowed and resolves normally (`dist/esm/index.d.ts`,
    `dist/esm/internals/index.d.ts`; `./server` has no `react-native` key
    and resolves `dist/esm/server.d.ts`). Despite living under `dist/esm/`,
    those declarations are cjs-format: there is no nested `package.json`
    type above them (`pkg_types` records `internals: None`, `server: None`,
    `'': None`, none of which is an ancestor of the `dist/esm/…` paths), so
    the typeless root governs. The `import` runtimes are `.mjs` files
    (`dist/esm/index.mjs`, `dist/esm/internals/index.mjs`,
    `dist/esm/server.mjs`) — esm by extension, hence three esm
    masquerades — while `require` lands on `dist/cjs/…js`, cjs under the
    same typeless root, and agrees. Six declarations bundled.

26. **@sentry/utils@8.55.2 — A2 (esm, root).** Nested
    `import:{types,default}` / `require:{types,default}` sharing
    `build/types/index.d.ts`. The asymmetry is in the runtime trees:
    `build/esm` carries a nested `module` type, so `import` →
    `build/esm/index.js` is esm, while the declaration sits in
    `build/types/` under the typeless root and is cjs-format; `require` →
    `build/cjs/index.js` is cjs under that root and matches. A second
    declaration, `build/types-ts3.8/index.d.ts`, ships for old TypeScript
    and is named by no condition. `./package.json` is listed before the
    root entry and excluded as usual.

27. **@firebase/messaging@0.13.4 — A2 (esm, both entries).** Neither entry
    has an `import` condition. At the root (`types, require, module,
    default`) the esm walk skips `require` and the custom `module`, landing
    on `default` → `dist/esm/index.esm.js`, esm via the nested
    `dist/esm: module` type, against `dist/index-public.d.ts` in `dist/`
    under the typeless root (cjs-format). `./sw` repeats the pattern:
    `default` → `dist/esm/index.sw.esm.js` against
    `dist/sw/index-public.d.ts`. Cjs walks take `require` →
    `dist/index.cjs.js` and `dist/index.sw.cjs` respectively and agree with
    the cjs declarations. The `sw: None` entry in `pkg_types` governs no
    export target. 102 declarations are bundled, in duplicated `dist/` and
    `dist/esm/` trees.

28. **bpmn-moddle@10.4.0 — A3 (both modes, root).** The root is a bare string,
    `./dist/index.js`, esm under root `type: module`, with no `types`
    condition and no sibling `dist/index.d.ts` among the 22 members. The
    package's declarations are instead quarantined behind a types-only
    subpath, `./types` → `{types: ./dist/types/index.d.ts}`, which has no
    runtime and so contributes no finding of its own; the five bundled
    declarations all live under `dist/types/`. A `./resources/*` wildcard
    is out of scope. Root runtime resolving with types unreachable from
    that entry is A3 in both modes.

29. **@math.gl/geospatial@5.0.7 — A2 (cjs, 118 entries); A3 disputed, see
    the flag at the top.** There is no root `.` entry at all: the map is 119
    subpaths over a 3,396-member tarball with 627 declarations, root
    `type: module`, no `main`/`types` fields. 118 entries are JS entry
    points in two shapes — 82 as `{types, import, require}` (e.g. `./tasks`
    → `dist/tasks/index.d.ts` / `dist/tasks/index.js` /
    `dist/tasks/index.cjs`) and 36 with a leading custom `source` key
    pointing at the `.ts` original (e.g. `./projection-projections-merc`),
    which the standard walks skip without shadowing the `types` key behind
    it. In every one of the 118, the `.d.ts` is esm-format under the module
    root, the `import` `.js` agrees, and the `require` `.cjs` masquerades:
    118 cjs A2 walks, no exceptions, and every standard-condition target is
    present in the tarball. The 119th entry,
    `./crs-projjson.schema.json` → `./src/crs/projjson.schema.json`, is the
    disagreement described above: literal-spec A3, recorded as not-A3.

30. **loglevelnext@6.0.0 — A2 (esm, root), with the fix already in the
    tarball.** Nested `import:{types,default}` / `require:{types,default}`,
    but both `types` keys point at `dist/index.d.ts` (cjs-format under the
    typeless root), so `import` → `dist/index.mjs` masquerades while
    `require` → `dist/index.js` agrees. The eight members include
    `dist/index.d.mts` — an esm-format declaration that would pair correctly
    with the `.mjs` runtime — yet no condition references it.

31. **@json-render/core@0.24.0 — A2 (esm, both entries).** Root and
    `./store-utils` are flat `types, import, require` objects over a
    typeless root: declarations `dist/index.d.ts` and
    `dist/store-utils.d.ts` are cjs-format, `require` runtimes
    `dist/index.js` / `dist/store-utils.js` agree, and `import` runtimes
    `dist/index.mjs` / `dist/store-utils.mjs` masquerade. As in case 30, the
    correct esm declarations already ship — `dist/index.d.mts`,
    `dist/store-utils.d.mts`, plus hashed chunk declarations in both
    formats (`dist/store-utils-fdfDHtNl.d.mts`/`.d.ts`), six in total — and
    `exports` points at the `.d.ts` side for both modes.

32. **test-renderer@1.3.4 — A2 (cjs, root).** Flat `types, import, require`
    under root `type: module`, single declaration `dist/index.d.ts`
    (esm-format). Esm pairs it with `dist/index.js` (esm via the root type)
    cleanly; cjs pairs it with `dist/index.cjs` and masquerades. The
    `./package.json` entry is itself a condition object
    (`{default: ./package.json}`) and is excluded by entry name regardless.

33. **web3-eth-ens@4.4.0 — A2 (esm, root).** Structurally the twin of case 6,
    down to the duplicated declaration trees: root typeless, `lib/esm:
    module`, `lib/commonjs: commonjs`, `types` → `lib/types/index.d.ts`
    inheriting the typeless root (cjs-format), `import` →
    `lib/esm/index.js` (esm via `lib/esm`) masquerading, `require` →
    `lib/commonjs/index.js` agreeing, and the eight `lib/commonjs/*.d.ts`
    copies unreferenced by `exports`. Sixteen declarations in total, no
    `types` field in `package_json`.

34. **vee-validate@4.15.1 — A2 (cjs, root).** Flat `types, import, require`
    under root `type: module` with a single bundled declaration,
    `dist/vee-validate.d.ts` (esm-format). The esm runtime is
    `dist/vee-validate.mjs` and agrees; the cjs runtime
    `dist/vee-validate.cjs` masquerades against the esm declaration. A
    `./dist/*` → `./dist/*` wildcard exposes the dist tree but is out of
    Track A scope.

35. **utilium@3.16.0 — A3 (both modes, `./eslint`).** No condition objects
    anywhere: root is the bare string `./dist/index.js` and is rescued by
    sibling `dist/index.d.ts` (esm on both sides under root
    `type: module`, both modes taking the same file), while `./eslint` is
    the bare string `./eslint.shared.js` at the tarball root, whose sibling
    `eslint.shared.d.ts` does not exist — the 26 bundled declarations are
    all under `dist/`, mirroring the `dist/*.js` modules one-for-one. The
    `./*` → `./dist/*.js` wildcard is out of scope, so the per-module
    subpaths it exposes contribute nothing here; the eslint entry alone
    makes the package positive.

36. **@swagger-api/apidom-core@1.16.0 — A2 (cjs, root).** A flat
    `{types, import, require}` condition object as the whole `exports`
    value, root `type: module`. The declaration `types/apidom-core.d.ts`
    is esm-format under that root and pairs with `import` →
    `src/index.mjs`; `require` → `src/index.cjs` masquerades against it.
    Only two declarations ship (`types/apidom-core.d.ts`,
    `types/minim.d.ts`) among 102 members, the rest being sources and
    fixtures the exports map does not reach.

37. **@univerjs/presets@1.7.0 — A1+A3 (both modes, root).** The small sibling
    of case 9: eight members, root ordered `import, require, types`, so
    `lib/es/index.js` (esm walk) and `lib/cjs/index.js` (cjs walk) are both
    reached before the trailing `types` → `lib/types/index.d.ts`, and
    neither runtime has a sibling declaration (the only two bundled are
    `lib/types/index.d.ts` and `lib/types/preset.d.ts`). Typeless root, so
    both `.js` runtimes are cjs-format. A `./lib/*` wildcard is the only
    other entry and is out of scope.

38. **css-blank-pseudo@8.0.2 — A3 (both modes, `./browser` and
    `./browser-global`).** The root is clean: `types` →
    `dist/index.d.ts`, `default` → `dist/index.mjs`, esm both sides under
    root `type: module`, in both modes. The subpaths have no `types`
    condition at all: `./browser` splits `import` → `dist/browser.mjs` /
    `require` → `dist/browser.cjs` (with `default` duplicating the `.mjs`),
    and the siblings `dist/browser.d.mts` / `dist/browser.d.cts` are
    absent; `./browser-global` is `default` → `dist/browser-global.js`
    (esm via the root type) with no `dist/browser-global.d.ts`. The single
    bundled declaration is the root's `dist/index.d.ts`, so both subpaths
    are A3 in both modes — four typeless walks from one declaration file
    that only the root can reach.

39. **react-native-haptic-feedback@3.0.0 — A2 (esm, root).** Condition order
    `types, react-native, import, require, default`: the custom
    `react-native` branch (`./src/index.ts`, present in the tarball) sits
    after `types` and is skipped by the standard walks in any case.
    `pkg_types` splits `lib/module: module` and `lib/commonjs: commonjs`
    over a typeless root, and the declaration
    `lib/typescript/index.d.ts` sits outside both, inheriting the typeless
    root (cjs-format). Hence `require` → `lib/commonjs/index.js` agrees and
    `import` → `lib/module/index.js` (esm via `lib/module`) masquerades —
    the case-6 geometry again, with `lib/typescript/` in the `lib/types/`
    role. Eleven declarations under `lib/typescript/`.

40. **@react-spectrum/color@3.2.1 — A2 (esm, root).** The root leads with a
    custom `source` key (`./src/index.ts`) before `types`; since `source`
    is not a standard condition it is skipped and does not shadow the
    `types` key behind it, which resolves to
    `dist/types/src/index.d.ts` — cjs-format under the typeless root, and
    the only declaration in the ten-member tarball. `require` →
    `dist/main.js` agrees with it; `import` → `dist/import.mjs` is esm by
    extension and masquerades.

## Tally

40 POS cases re-derived. Mechanism incidence in my derivation: A1 in 4 cases
(9, 11, 23, 37 — each also A3), A2 in 29 cases (28 A2-only, plus svelte's
A2+A3), A3 in 12 cases on the record's reading (7 A3-only, 4 A1+A3, 1 A2+A3),
A4 in 0 cases. Agreement with the records' `track_a`/`a1`–`a4` flags: every
case is Track-A positive in both derivations (40/40 on `track_a`); exact
per-mechanism flag agreement is **39/40**, the sole exception being case 29
(`@math.gl/geospatial`), where the literal frozen A3 wording additionally
captures the `./crs-projjson.schema.json` asset entry and the record does
not. If A3 is read as applying only to JS entry points — the reading the
record evidently implements — agreement is 40/40, and the only action item
is to write that restriction into the spec rather than leave it implicit.
