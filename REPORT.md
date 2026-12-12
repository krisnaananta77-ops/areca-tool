# ARECA tool: build report

## 1. Links

- Live tool: **not deployed.** No public repo was created. Krisna creates `areca-tool` and uploads this folder (see README).
- Commit deployed: none yet · Built 12 Dec 2026 (UTC)

## 2. Status by phase

| Phase | Status | Notes |
|---|---|---|
| 0 Repo + Pages + URL | **not done** | Needs a public repo under Krisna's GitHub account. Workflow `.github/workflows/ci.yml` is ready. |
| 1 Data pipeline | done | 18 scenario files, `curves.json`, attack days, manifest with sha-256. `export_task9.py` reproduces the shipped `task9_m0_vs_m2.csv` byte for byte. |
| 2 Domain code (TypeScript) | done | Same conventions as `reference_calc.py`. Every golden check has a test. |
| 3 User interface | done | 4 tabs, 5 charts with "Show as table", URL state, reset, copy link. |
| 4 c = 1.11 / 1.25 (optional) | **not done** | Needs a 15 minute rerun of task2. Not started. |
| 5 QA | partly | Desktop and mobile smoke tests pass. Not tested on a real phone or Safari. |

## 3. Checks against the paper

| Suite | Passed / total | Command |
|---|---|---|
| `reference_calc.py` on the inputs | 56/56 ("all match") | `python pipeline/reference_calc.py --sb pipeline/inputs/solution_b` |
| pytest (reference + export + Table 2) | 71/71 locally; 70 pass + 1 skip on a clean copy (the task9 CSV check needs the local input files) | `pytest pipeline/tests` |
| Vitest (TypeScript domain) | 86/86 | `cd web && npm test` |
| Playwright smoke (desktop + mobile) | 12/12 | `cd web && npx playwright test` |

No golden value, tolerance or formula was changed. Failed checks: none.

## 4. Quality

- Lighthouse (mobile, simulated throttling, local preview): Performance 90 · Accessibility 100 · Best practices 100
- JS bundle (gzip): 50.5 KB · CSS 2.3 KB
- Data loaded at first view: about 1.6 MB raw (four 400 KB arrays) plus 24 KB of JSON. The premium cards need only the first 400 KB. The spec asked for under 1 MB.
- Browsers tested: Chrome 'desktop' and Chrome mobile emulation (390 px). Not tested: Safari, a real phone.

## 5. Screenshots

In `screens/`: Pricing, Reserve, Reinsurance, Method & sources at 1280 px and 390 px, plus Pricing e = 25% and Reinsurance e = 25% (appetite fails: net VaR99 USD 63.5M).

## 6. Differences from the handoff

- Equations are text, not KaTeX (allowed by the spec). No new libraries.
- M0 has one array per e, written twice (c = 1.18 and 1.36) as the spec says. Table 2 premiums for M0 and Independent use the stored moments (`mean_G`, `mean_P`, `sd_P`), not the arrays. A test shows both give the same value within USD 0.01.
- G(t) beyond month 120 is held at the last grid value (as `numpy.interp`). The spec says 1. This changes nothing: the window ends by month 48.
- Playwright ran on local Google Chrome, because the Playwright browser download was blocked here. CI uses Playwright's Chromium.
- The "Paper (PDF)" button links to the Drive folder in the paper's Appendix B. Replace it with the PDF link.
- `REPO_URL` in `web/src/lib/meta.ts` is a placeholder (`REPLACE_ME`). Set it before the build.
- The reference list in the Method tab names sources only. It has no numbers or years. Copy the paper's list if needed.

## 7. Open issues and risks

- No URL exists yet. The paper must not print a link before the site loads in a private window.
- `manifest.json` shows `git: uncommitted`. Rerun `python pipeline/build_data.py` after the first commit if you want the hash there. The footer already shows the build commit.
- Chart text is small on a phone, because the SVG scales down.
- Paper draft v2 (separate from the tool): the Executive Summary is still a template (Team Name, "Australia", "AUD X", "X%") and recommends a "Shared AI Vendor Event" with per-event cat XoL. The body recommends the AI Batch Clause and an annual aggregate cover. Fix before 15 Dec.
