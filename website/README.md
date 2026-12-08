# website

Static site (Vite and TypeScript) for the study: pick a model and a rule, compare, step through the four extraction stages, export the ledger.

- Install and build: `npm ci && npm run build` (runs `build/project_data.py`, writes `dist/`).
- Check: `npm run check` compares `dist/data.json` with `claims.json` and `results/`.
- Export checker: `python3 tools/check_export.py <exported file>`.
- Preview: `npm run preview` (binds 127.0.0.1).
- `SITE_BASE` sets the base path at build time.
