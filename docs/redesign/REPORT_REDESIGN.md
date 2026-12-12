# ARECA tool: UI redesign report

## 1. Result

- Live: https://krisnaananta77-ops.github.io/areca-tool/ (CI test and deploy jobs both green)
- Deployed commit: `fe44348` (later commits only change docs)
- Not opened from the build sandbox (host blocked). Check in a private window.
- Scope kept: `pipeline/`, `web/public/data/`, `web/src/lib/domain/`, `web/src/lib/data/`, `web/tests/unit/`, `params.svelte.ts` have **zero diff** vs the previous commit.

## 2. Tests

| Suite | Result |
|---|---|
| `reference_calc.py` | 56/56, "all match" |
| pytest | 70 passed, 1 skipped (needs local task9 input files) |
| Vitest | 86/86 |
| `npm run build` (svelte-check + vite) | 0 errors, 0 warnings |
| Playwright desktop + mobile | 12/12 (local Chrome; CI uses Chromium) |

`smoke.spec.ts` edits, only the allowed ones: tab names "Reserving" and "Method" (3 places), `.badge` text `'changed'` → `/^Δ/`. Every numeric assertion is kept.

## 3. Lighthouse (mobile, local preview)

Performance 87 · Accessibility 100 · Best practices 100. LCP 3.4 s, CLS 0.001, TBT 240 ms.
Before the redesign: 90 / 100 / 100. Performance is 3 points lower (larger CSS and 8 font files). JS 58.5 KB gzip, CSS 7.1 KB gzip.
Two load fixes were needed: the comparison files now load 400 ms after the first view; `main` has `min-height: 100svh` so the footer does not shift.

## 4. Screenshots

`docs/redesign/screens-after/`: `desktop-1440-*` and `mobile-390-*` for pricing, reserving, reinsurance, method, pricing-e25, reinsurance-e25 (12 files). No horizontal scroll at 390 px (all 6 phone shots are exactly 390 wide).

## 5. Blueprint §11 checklist

- [x] Title "One Vendor, Many Hospitals" in header, `<title>`, README H1
- [x] Method window share shows the paper's "37.4% / 8.7% / 4.4%" (static text + code comment)
- [x] Paper button present, label "Paper and files ↗" (fallback)
- [x] Root `REPORT.md` updated (live URL, commit, counts, Lighthouse)
- [x] No phone tab label cut off at 390 px
- [x] All touch targets 44 px or more on phone (checked by script; only the skip link is smaller and is off-screen)
- [x] Test hooks kept (`.out .label .val .val.fail .badge .badge.ok`, radiogroup names, "Reset to paper defaults", "Assumptions", "Loading")
- [x] Paper figures 2, 3, 4 keep paper colours and series; other charts are labelled "Tool view · not a paper figure"
- [x] Every number is unchanged at every setting (domain code untouched; 86 unit + 12 e2e pass)
- [x] Every paper mark is ✓ at the defaults
- [x] No Google Fonts request (fonts bundled via Fontsource)
- [x] No shadows, no pills, no emoji, no radius above 2px, no text in blue or orange data colours
- [~] One hard-stop `linear-gradient` stays in the slider track. It draws the filled part of the range, not decoration.
- [ ] §9 item 6 (lazy first-load): done only in part (comparison files deferred). The first view still loads the 4 curve and premium files that the domain code requests. `lib/data` was off limits.

## 6. Departures from the blueprint

1. **Pricing lede rule.** The blueprint says "margin > expected claims", which is false at defaults (1,640 < 2,224) yet the target image shows the sentence. I used margin + aggregate > expenses (1,640 > 1,288).
2. **Aggregate cover** in the rail: two number boxes "Cover limit" and "Cover attachment".
3. **Phone short labels** on readout cells.
4. **Extra phone-only "Reset to paper defaults" button** in the status bar. The rail is hidden on phone, and the e2e reset test needs a visible one.
5. **Phone charts** use narrower viewBoxes.
6. **Readouts on phone**: `equal` strips are 2 × 2, not 4 across. The meter legend is a plain row.
7. **Method file count** is computed (20), not the mockup's 19.
8. **Heading levels**: figure and table titles are `h2` (not `h3`) to pass the Lighthouse heading-order check.
9. Tables in Pricing and Reinsurance sit in a scroll box on phone.

## 7. Yor must still provide

- A direct PDF link for the paper. Set `PAPER_URL` and `PAPER_IS_PDF = true` in `web/src/lib/meta.ts`. The button then reads "Read the paper ↗".
- Not tested: Safari and a real phone.
