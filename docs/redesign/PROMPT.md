You are a senior front-end engineer finishing the UI of a small static site tonight. Work in this repository (`areca-tool`). The site is the interactive companion to an actuarial competition paper, and the judges will open it. It must look like a careful analyst's tool, not a template.

## What to read first (in this order)

1. `docs/redesign/UI_BLUEPRINT.md`: the specification. Follow it.
2. `docs/redesign/screens/*.png`: the visual target, desktop 1440 px and phone 390 px. Look at every image.
3. `docs/redesign/mockups/*.html`: the same screens as static HTML, with exact spacing, sizes and colours in inline styles. Use them to read measurements. Do not copy their markup wholesale; they are static mockups with hard-coded numbers.
4. `docs/redesign/drop-in/tokens.css`: the new design tokens.
5. The current code: `web/src/App.svelte`, `web/src/tabs/*.svelte`, `web/src/lib/ui/*.svelte`, `web/src/lib/charts/*.svelte`, `web/src/styles/tokens.css`, `web/tests/e2e/smoke.spec.ts`.

## Hard rules

- Do not modify anything in `pipeline/`, `web/public/data/`, `web/src/lib/domain/`, `web/src/lib/data/`, or `web/tests/unit/`. Do not change URL parameter names or parsing in `web/src/lib/state/params.svelte.ts`.
- Every number the site shows today must stay the same at every setting. The redesign changes presentation only.
- Only new dependencies allowed: `@fontsource/ibm-plex-sans`, `@fontsource/ibm-plex-mono`, `@fontsource/ibm-plex-serif`. No UI kit, no Tailwind, no icon set, no new chart library.
- In `web/tests/e2e/smoke.spec.ts` you may only: rename the tabs "Reserve" → "Reserving" and "Method & sources" → "Method", and change the expected `.badge` text `'changed'` to the regex `/^Δ/`. Keep every numeric assertion.
- Keep the test hooks in section 8 of the blueprint (`.out`, `.label`, `.val`, `.val.fail`, `.badge`, `.badge.ok`, radiogroup names, "Reset to paper defaults", "Assumptions").
- Never set text in the blue or orange data colours. No pills, no shadows, no border radius above 2 px, no gradients, no emoji.
- Do not invent numbers or figure labels. Charts that mirror paper Figures 2, 3 and 4 keep the paper's colours and series. Other charts are labelled "Tool view · not a paper figure".

## Plan (commit after each step, message `ui: <step>`)

1. **Tokens and fonts.** Replace `web/src/styles/tokens.css` with `docs/redesign/drop-in/tokens.css`. Install the three Fontsource packages and import the weights listed in blueprint 3.2 in `web/src/main.ts`. Run `npm run build` and `npm test`.
2. **Shell.** Build `AppHeader`, `StatusBar` and `Rail` (blueprint 5.1 to 5.3, 4.1) and the phone assumption bar and sheet (4.3). Rename the tabs. Run the e2e tests after updating the two tab names.
3. **Primitives.** `Readout`, `PaperMark` (restyle `PaperBadge`), `Ledger`, `.tl` tables, `Disclosure`, `Segmented`, `Slider`, `AppetiteMeter`, `Figure` (restyle `ChartFrame` with `w`/`h` props). Blueprint 5.4 to 5.13.
4. **Pricing tab** exactly as blueprint 6.1 and `screens/01-pricing.png`, including the live headline sentence.
5. **Reserving tab** as 6.2 and `02-reserving.png`. Restyle `Timeline.svelte` and `AttackCDF.svelte` to the paper encodings described there; put `RunOff` in the disclosure.
6. **Reinsurance tab** as 6.3 and `03-reinsurance.png`, with the three headline variants.
7. **Method tab** as 6.4 and `04-method.png`.
8. **Phone pass** at 390 px against `05-pricing-mobile.png` for all four tabs. No clipped labels, no horizontal page scroll, touch targets ≥ 44 px.
9. **Content fixes** in blueprint section 9 (items 1 to 5; item 6 if time allows). For item 3, if no direct PDF link is in `web/src/lib/meta.ts` yet, label the button "Paper and files ↗" and say so in your report.
10. **QA.** Run every command in blueprint section 11. Fix what fails. Then open the built site (`npm run preview`) and compare each tab at 1440 and 390 with the PNGs side by side; list any visible difference you left in place and why.

## Commands

```bash
python pipeline/reference_calc.py --sb pipeline/inputs/solution_b
pytest pipeline/tests -q
cd web && npm ci && npm test && npm run build
npx playwright test        # set PW_CHROME_PATH to a local Chrome if the Playwright browser download is blocked
```

## When you finish

Push to `main` (CI deploys GitHub Pages). Then write `docs/redesign/REPORT_REDESIGN.md` with:

1. Live URL and deployed commit.
2. Test results: reference_calc, pytest, Vitest, build, Playwright (desktop and mobile), with counts.
3. Lighthouse mobile scores (Performance, Accessibility, Best practices).
4. Screenshots after the redesign: `docs/redesign/screens-after/` at 1440 and 390 for each tab, plus Pricing and Reinsurance at e = 25%.
5. Checklist from blueprint section 11, each item ticked or explained.
6. Every place where you departed from the blueprint, and why.
7. Anything Yor must still provide (for example the direct PDF link).

Keep the report short and factual. If something is blocked, stop that item, say what blocked it, and continue with the rest.
