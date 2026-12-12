# One Vendor, Many Hospitals: interactive companion (areca-tool)

Interactive check for the ARECA Case Competition 2026 paper "One Vendor, Many Hospitals" (Reserve at Discovery, Sections 4 to 7).
At the default settings it reproduces every paper number listed in `pipeline/golden.json` (56 checks plus 11 for Table 2).

Static site: no server, no tracking, no login, no runtime request to another domain.

## Run

```bash
cd web && npm ci && npm run dev      # http://localhost:5173/areca-tool/
npm test                             # Vitest: TypeScript domain code vs golden.json
npm run build && npx playwright test # smoke test, desktop and mobile
```

## Tests and data

```bash
pip install -r pipeline/requirements.txt
pytest pipeline/tests                 # reference_calc.py + exported files vs golden.json
```

Rebuild the data files (local step; the two model inputs of Darryll are not in the repo):

1. Put `04_Final_Frequency_Simulations_2026.csv` and `ARECA_Severity_Final_Parameters.csv` in `pipeline/inputs/darryll's files/`.
2. `python pipeline/export_task9.py` writes `pipeline/task9_out/` (same seed and RNG order as the paper's `task9_m0_vs_m2.py`).
3. `python pipeline/build_data.py` writes `web/public/data/` (sorted Float32 arrays, `manifest.json` with sha-256, `curves.json`).

## Deploy

Settings, Pages, Source: GitHub Actions. Every push to `main` runs all tests; the deploy job runs only if they pass.
Set the real repository URL in `web/src/lib/meta.ts` (`REPO_URL`).

Illustration for a competition paper. Not professional advice. No confirmed case of a hacked clinical AI injuring a patient has been identified.
