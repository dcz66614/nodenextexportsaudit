# Pilot manual audit 20 (seed 110202602, full package.json exports + members + nested package.json types)
POS 10: @visx/tooltip A2 (esm/index.js module vs lib .d.ts cjs) ✓; @solana/codecs-strings A1+A3 (types after node) ✓; jotai-x A2 (.mjs vs .d.ts cjs) ✓; @react-aria/calendar A2 ✓; @stitches/react A1+A3 (types last) ✓; @sentry/vercel-edge A2 (build/esm module vs build/types .d.ts cjs) ✓; lib0 A2+A3 (type module .d.ts esm vs .cjs) ✓; tabster A2 ✓; @swagger-api/apidom-parser-adapter-json A2 ✓; @intlify/core-base A2 ✓.
CLEAN 5: @trivago/prettier-plugin-sort-imports, victory-native, @udecode/react-hotkeys, @allurereport/summary, path-key — exports/members re-derived, no A. ✓
EXCL 5: @1password/sdk-core, exenv, pwacompat, tcomb-validation, postcss-modules-extract-imports — no_exports verified. ✓
Result 20/20. Recent subset (>=2025-01-01): 70/294=23.8% gate pass.
