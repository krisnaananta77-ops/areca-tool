# ARECA tool: build report

## 1. Links

- Live tool: https://krisnaananta77-ops.github.io/areca-tool/ (GitHub Pages via Actions)
- Repo: https://github.com/krisnaananta77-ops/areca-tool · Commit deployed: `fe44348` · 12 Dec 2026
- UI: one-page story layout since 13 Dec 2026 (the 12 Dec tab redesign in `docs/redesign/` is superseded)

## 2. Status by phase

| Phase | Status | Notes |
|---|---|---|
| 0 Repo + Pages + URL | done | Public repo, CI test and deploy green. |
| 1 Data pipeline | done | 18 scenario files, `curves.json`, attack days, manifest with sha-256. `export_task9.py` reproduces the shipped `task9_m0_vs_m2.csv` byte for byte. |
| 2 Domain code (TypeScript) | done | Same conventions as `reference_calc.py`. Every golden check has a test. |
| 3 User interface | done | One scrolling page (Price, Reserve, Reinsure), 5 animated charts, input dock + Assumptions sheet, URL state, reset. Replaced the tab layout on 13 Dec. That change removed the Method tab, the footer disclaimer and the paper link. |
| 4 c = 1.11 / 1.25 (optional) | **not done** | Needs a 15 minute rerun of task2. Not started. |
| 5 QA | partly | Desktop and mobile smoke tests pass. Not tested on a real phone or Safari. |

## 3. Checks against the paper

| Suite | Passed / total | Command |
|---|---|---|
| `reference_calc.py` on the inputs | 56/56 ("all match") | `python pipeline/reference_calc.py --sb pipeline/inputs/solution_b` |
| pytest (reference + export + Table 2) | 70 pass + 1 skip (the task9 CSV check needs the local input files) | `pytest pipeline/tests` |
| Vitest (TypeScript domain) | 86/86 | `cd web && npm test` |
| Playwright smoke (desktop + mobile) | 12/12 | `cd web && npx playwright test` |

No golden value, tolerance or formula was changed. Failed checks: none.

## 4. Quality

- Lighthouse (mobile, simulated throttling, local preview, after redesign): Performance 87 · Accessibility 100 · Best practices 100
- JS bundle (gzip): 58.5 KB · CSS 7.1 KB
- Data loaded at first view: about 1.6 MB raw (four 400 KB arrays) plus 24 KB of JSON. The premium cards need only the first 400 KB. The spec asked for under 1 MB.
- Browsers tested: Chrome 'desktop' and Chrome mobile emulation (390 px). Not tested: Safari, a real phone.

## 5. Screenshots

In `screens/`: Pricing, Reserve, Reinsurance, Method & sources at 1280 px and 390 px, plus Pricing e = 25% and Reinsurance e = 25% (appetite fails: net VaR99 USD 63.5M).

## 6. Differences from the handoff

- Equations are text, not KaTeX (allowed by the spec). No new libraries.
- M0 has one array per e, written twice (c = 1.18 and 1.36) as the spec says. Table 2 premiums for M0 and Independent use the stored moments (`mean_G`, `mean_P`, `sd_P`), not the arrays. A test shows both give the same value within USD 0.01.
- G(t) beyond month 120 is held at the last grid value (as `numpy.interp`). The spec says 1. This changes nothing: the window ends by month 48.
- Playwright ran on local Google Chrome, because the Playwright browser download was blocked here. CI uses Playwright's Chromium.
- The paper button reads "Paper and files" and links to the Drive folder in the paper's Appendix B. Replace it with the PDF link (`PAPER_URL`, `PAPER_IS_PDF` in `web/src/lib/meta.ts`).
- The reference list in the Method tab names sources only. It has no numbers or years. Copy the paper's list if needed.

## 7. Open issues and risks

- The paper must not print the link before the site loads in a private window. The build sandbox could not open the live URL.
- `manifest.json` shows `git: uncommitted`. Rerun `python pipeline/build_data.py` after the first commit if you want the hash there. The footer already shows the build commit.
- Charts use narrower viewBoxes on phone. Not tested on a real phone.
- Paper draft v2 (separate from the tool): the Executive Summary is still a template (Team Name, "Australia", "AUD X", "X%") and recommends a "Shared AI Vendor Event" with per-event cat XoL. The body recommends the AI Batch Clause and an annual aggregate cover. Fix before 15 Dec.
