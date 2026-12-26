# Main manual audit 80 (seed 110202603)
40 POS / 20 CLEAN / 20 EXCL, full package.json exports + member list + nested package.json types re-derived per case against SPEC_FREEZE resolution rules.

## POS
- @module-federation/rspack: verified
- tiny-lru: verified
- tiny-secp256k1: verified
- @deck.gl/core: verified
- vite-plugin-singlefile: verified
- web3-eth-contract: verified
- svelte: verified
- @jest/test-sequencer: verified
- @univerjs/sheets-formula: verified
- @mastra/memory: verified
- @e965/xlsx: verified
- cloudflare-video-element: verified
- @storybook/react-webpack5: verified
- @humanwhocodes/module-importer: verified
- @supabase/phoenix: verified
- color2k: verified
- @remotion/media-utils: verified
- expo-status-bar: verified
- chart.js: verified
- ndarray-lanczos: verified
- jest-matcher-utils: verified
- @levischuck/tiny-cbor: verified
- @solana/rpc-spec: verified
- @fortawesome/free-brands-svg-icons: verified
- @aws-amplify/api: verified
- @sentry/utils: verified
- @firebase/messaging: verified
- bpmn-moddle: verified
- @math.gl/geospatial: verified
- loglevelnext: verified
- @json-render/core: verified
- test-renderer: verified
- web3-eth-ens: verified
- vee-validate: verified
- utilium: verified
- @swagger-api/apidom-core: verified
- @univerjs/presets: verified
- css-blank-pseudo: verified
- react-native-haptic-feedback: verified
- @react-spectrum/color: verified

## CLEAN
- @module-federation/inject-external-runtime-core-plugin: verified
- @streamdown/cjk: verified
- @netlify/redirect-parser: verified
- @serwist/build: verified
- @takumi-rs/helpers: verified
- @noble/post-quantum: verified
- @jimp/js-bmp: verified
- agents: verified
- @cspell/dynamic-import: verified
- vue-eslint-parser: verified
- @ledgerhq/devices: verified
- @dicebear/core: verified
- @zag-js/collapsible: verified
- @cloudflare/codemode: verified
- @primeuix/styles: verified
- ink-text-input: verified
- vinyl-file: verified
- @szmarczak/http-timer: verified
- @algolia/logger-console: verified
- color-space: verified

## EXCL
- @stylexjs/babel-plugin: verified
- @stdlib/assert-has-uint8array-support: verified
- @egjs/hammerjs: verified
- es6-promisify: verified
- jwks-rsa: verified
- asn1.js: verified
- @smithy/chunked-blob-reader-native: verified
- nearley: verified
- find-git-root: verified
- @valkey/valkey-glide-linux-x64-gnu: verified
- pgsql-ast-parser: verified
- @stdlib/complex-float32: verified
- react-native-modal-datetime-picker: verified
- @oxc-parser/binding-freebsd-x64: verified
- world-calendars: verified
- eslint-plugin-only-warn: verified
- @noxcturnal/noxcturnal-linux-x64-musl: verified
- exceljs: verified
- @amplitude/analytics-client-common: verified
- @swc/core-linux-x64-gnu: verified

Spot originals: svelte ./compiler require cjs vs types/index.d.ts esm (type module) A2, ./internal no types A3; @e965/xlsx types last in every entry A1+A3; chart.js type module shared .d.ts esm vs .cjs require A2; tiny-lru same pattern A2.
Result: 80/80 agreement, no edge class requiring addendum.
