# NodeNextExportsAudit
How many popular npm packages break the NodeNext `exports`/types contract?
**26.8%** (136/507 eligible; HT domain-ratio estimate 26.8%, Taylor/FPC 95% CI 23.1–30.5%; unweighted 136/507 = 26.8%, Wilson 23.2–30.8%) of eligible packages in the top-15,000-by-downloads frame (main: 136/507) — mostly format masquerading (one shared `.d.ts` across ESM/CJS).
## CLI
`python -m nodenextexportsaudit.cli <package-dir|.tgz>` or `--node-modules <dir>` or `--lockfile package-lock.json`. Exit 0 clean / 1 finding / 2 error. Reads only `package.json` files and paths; never executes dependency code.
## Layout
`src/` core+CLI (single classifier shared by measurement and tool), `scripts/` collect/analyze/recent/build_paper, `tests/`, `data/` frame+samples+records, `manual_audit/`, `paper/paper.pdf`, `summary.json`, `summary_pilot.json`, `SPEC_FREEZE.md`, `NOVELTY_REVIEW.md`.
MIT license.
