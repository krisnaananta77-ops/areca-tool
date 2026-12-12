# ARECA tool: UI blueprint ("Ledger")

This is the specification for the redesign of `krisnaananta77-ops/areca-tool`, the companion site to the paper *One Vendor, Many Hospitals: Pricing and Containing Cyber-Triggered Clinical AI Accumulation* (ARECA Case Competition 2026). The site goes in Appendix B of the paper, and the judges will open it.

The mockups in `mockups/` (open them in a browser) and the screenshots in `screens/` are the visual target. When this document and a mockup disagree, this document wins. When this document says nothing, copy the mockup.

---

## 0. Scope

**Change:** layout, styling, component markup, copy, chart styling, the content fixes in section 9.

**Do not change:**
- `pipeline/` (all of it), `web/public/data/`, `pipeline/golden.json`, `web/public/data/golden.json`.
- `web/src/lib/domain/*`, `web/src/lib/data/store.svelte.ts`, the URL parameter names and parsing in `web/src/lib/state/params.svelte.ts`.
- `web/tests/unit/*`. All 86 unit tests must still pass untouched.
- No new runtime dependencies except the three `@fontsource` font packages (section 3.2). No UI kit, no Tailwind, no icon library, no chart library beyond the d3 modules already installed.

**May change:** `web/tests/e2e/smoke.spec.ts`, only where a visible label or selector changes (section 8). Every assertion on a number stays, with the same value.

The finished site must show the same numbers as today at every setting. The redesign changes how they look and read.

---

## 1. Why this direction

The current build reads like a default template: grey rounded cards everywhere, green pills on every number, one font, 4-up tiles. The team picked direction B (dense analyst console) with two corrections:

1. **Less "AI dashboard".** No dark navy sidebar, no blue primary buttons, no pills, no rounded cards with shadows, no 4 equal KPI tiles, no gradients, no emoji, no icons for decoration.
2. **Borrow from direction C.** Each tab opens with one sentence that answers the tab's question with the live numbers. The reader gets the answer first, then the evidence.

The result is a working document for an actuary. Numbers sit in ruled strips and booktabs tables, like an actuarial exhibit or a reinsurance slip. Charts look like the paper's figures. One typeface family, square corners, hairline rules.

### 1.1 Do and don't

| Do | Don't |
|---|---|
| Hairline rules (1 px `--rule`) and whitespace to separate blocks | Cards with borders, shadows or radius above 2 px around every block |
| One ruled "readout strip" per tab, first cell larger | Four equal KPI tiles |
| Tiny mono paper marks: `✓ Fig 2`, `Δ Fig 2` | Green or grey pills, "= paper (Sec 4.1)" badges |
| Status as text plus an 8 px square | Coloured backgrounds, traffic-light chips |
| Paper colours (blue, orange, green, navy) inside charts only | Coloured buttons, coloured headings, coloured links |
| IBM Plex Sans for words, Plex Mono for every number, Plex Serif italic for symbols | Inter or system font only; numbers in proportional figures |
| Direct labels on lines | Legends far from the data when a direct label fits |
| Headline sentence that changes with the inputs | Static titles like "Premium per AI hospital, e = 2%, c = 1.18" |
| Section numbers that match the paper (§4.1, Eq. 22, Figure 2, Table 2) | Invented figure numbers for charts that are not in the paper |

---

## 2. References

Use these for judgement calls. The mockups already apply them.

- **Financial Times, Visual Vocabulary.** Chart choice and restraint. https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary
- **Our World in Data, Grapher.** Headline-first chart pages, "Table" toggle next to every chart, sources under the chart. Example: https://ourworldindata.org/grapher/life-expectancy
- **IBM Carbon, data visualization.** Axis, gridline and label rules that suit IBM Plex. https://carbondesignsystem.com/data-visualization/getting-started/
- **IBM Plex** typeface family. https://www.ibm.com/plex/ ; npm packages via Fontsource: https://fontsource.org/fonts/ibm-plex-sans
- **Observable Plot.** Tick, grid and direct-label conventions for small analytic charts. https://observablehq.com/plot/
- **WCAG 2.2 quick reference**, for contrast and focus. https://www.w3.org/WAI/WCAG22/quickref/
- **The paper itself** (Figures 2 to 4, Tables 2 and 3). Every chart that mirrors a paper figure keeps that figure's colours and series.

---

## 3. Tokens

`drop-in/tokens.css` replaces `web/src/styles/tokens.css`. It keeps the old variable names as aliases, so nothing breaks on the first build.

### 3.1 Colour

| Token | Hex | Use |
|---|---|---|
| `--bg` | `#F5F5F2` | page background |
| `--surface` | `#FFFFFF` | header, rail, inputs, framed input bar |
| `--ink` | `#15171C` | text, strong rules, primary button, selected segment |
| `--ink-2` | `#3B4049` | body copy under headlines, table headers |
| `--muted` | `#666C77` | labels, axis text, paper marks (4.8:1 on `--bg`) |
| `--rule` | `#E3E3DE` | hairlines |
| `--rule-2` | `#CFCFC8` | input and segmented borders |
| `--tint` | `#F1F5FB` | "our model" column in tables (M2) |
| `--blue` `--orange` `--green` | `#2A78D6` `#EB6834` `#1BAF7A` | chart data only, same as the paper |
| `--paper-navy` | `#1D3F6E` | premium bar in Figure 2 (as in the paper) |
| `--ok` | `#0E7A4E` | "within appetite", ✓ glyph |
| `--warn` | `#B4500E` | "over appetite", Δ marks, changed-from-paper dot |

Rules:
- Blue and orange fail 4.5:1 as small text. Never set text in `--blue` or `--orange`. Chart annotations are `--ink` or `--ink-2`, next to a coloured line or swatch.
- Status is never colour alone. Always a word ("within appetite") plus, at most, an 8 px square.

### 3.2 Type

Install and import (in `src/main.ts`, before `tokens.css`):

```bash
npm i @fontsource/ibm-plex-sans @fontsource/ibm-plex-mono @fontsource/ibm-plex-serif
```
```ts
import '@fontsource/ibm-plex-sans/400.css';
import '@fontsource/ibm-plex-sans/500.css';
import '@fontsource/ibm-plex-sans/600.css';
import '@fontsource/ibm-plex-mono/400.css';
import '@fontsource/ibm-plex-mono/500.css';
import '@fontsource/ibm-plex-mono/600.css';
import '@fontsource/ibm-plex-serif/400-italic.css';
import '@fontsource/ibm-plex-serif/500-italic.css';
```

| Role | Font | Size / line / weight |
|---|---|---|
| Headline sentence (h1) | Plex Sans | 30 / 1.2 / 600, letter-spacing -0.012em, max-width 820 px, `text-wrap: balance` |
| Lede under headline | Plex Sans | 15 / 1.55 / 400, `--ink-2`, max-width 720 px |
| Section title (h2) | Plex Sans | 18 / 1.25 / 600 |
| Figure title | Plex Sans | 15 / 1.3 / 600 |
| Body, table text | Plex Sans | 13 to 14 / 1.5 |
| Labels | Plex Sans | 12 / 1.4, `--muted` |
| Group labels in rail | Plex Sans | 11, 600, uppercase, letter-spacing 0.08em |
| Kicker ("§4.1 Pricing · Equation 22") | Plex Mono | 12, `--muted` |
| Primary number | Plex Mono | 40 / 1.15 / 600, letter-spacing -0.02em |
| Other readout numbers | Plex Mono | 24 / 1.15 / 500 |
| Table numbers, axis ticks, paper marks | Plex Mono | 11 to 13 |
| Maths symbols (e, c, k, θ, λ, κ, G, D) | Plex Serif italic | inherits size, weight 500 |

Every number on the site is Plex Mono with tabular figures. Every symbol from the paper is Plex Serif italic (`<i class="sym">e</i>`).

### 3.3 Space, shape, motion

- 4 px grid: 4, 8, 12, 16, 20, 24, 32, 40, 64.
- Radius 2 px everywhere. No shadows.
- Transitions: colour and border only, 120 ms. No animated numbers, no chart animation. Respect `prefers-reduced-motion`.
- Focus: 2 px `--focus` outline, offset 2 px, on every interactive element.

---

## 4. Layout

### 4.1 Desktop (≥ 1100 px)

```
┌ header (white, 1px bottom rule) ─────────────────────────────────────────────────────┐
│ One Vendor, Many Hospitals                     01 Pricing  02 Reserving  03 ...  04  │
│ Pricing and containing ... · ARECA 2026                       [Copy link] [Read the paper ↗]
├ status bar (white, 1px bottom rule, 12px text) ──────────────────────────────────────┤
│ ■ Paper defaults. Every figure on this page matches the paper.     100,000 ... · build│
├ rail 300px (white, right rule) ┬ main (bg, padding 32/40, content max 1040px) ───────┤
│ Assumptions    Reset to paper  │ kicker                                               │
│ EXPOSURE                       │ Headline sentence                                    │
│  e  [0.4% | 2% | 25%]          │ lede                                                 │
│ CLAIMS ...                     │ readout strip                                        │
│                                │ figure + side ledger                                 │
│                                │ disclosure "Show the working"                        │
│                                │ section: table                                       │
├ footer ──────────────────────────────────────────────────────────────────────────────┤
```

- Header height about 56 px. Title block left; tabs; actions right. Tabs are text with a 2 px `--ink` underline when selected, number prefix in mono `--muted` (`aria-hidden="true"` on the number so the tab's accessible name stays "Pricing").
- Status bar: full width under the header (section 5.3).
- Rail: 300 px, `position: sticky; top: 0; height: 100vh; overflow-y: auto` inside the flex row. Content scrolls under it.
- Main: `padding: 32px 40px 64px`; inner column `max-width: 1040px`; vertical gap 36 px between blocks.
- Footer: disclaimer left, data version in mono right.

### 4.2 Tablet (900 to 1099 px)

Rail narrows to 260 px. Readout strip wraps to 2 × 2. Figure and side ledger stack.

### 4.3 Phone (< 900 px), see `05-pricing-mobile`

- Header: title on one line, "Paper ↗" button; tabs below in a horizontally scrollable row (no wrap, no cut-off labels; `scroll-snap-type: x`).
- The rail is replaced by an **assumption bar**: a full-width button (min height 48 px) showing the current values in mono (`e 2% · c 1.18 · k 0.30 · θ 25%`) and "Assumptions ▾". It opens the same rail content as a sheet over the page (full height, own scroll, "Done" button at the bottom, `Esc` closes, focus trapped, focus returns to the bar). Its accessible name must contain "Assumptions" (e2e test).
- Readout: primary cell full width, others in a 3-column grid below.
- Charts keep a minimum width of 340 px; tables scroll horizontally inside `.table-scroll`.
- Touch targets ≥ 44 px.

---

## 5. Components

Build these in `web/src/lib/ui/`. Keep the existing ones' props where possible so the tabs change little.

### 5.1 `AppHeader.svelte` (new; replaces the header in `App.svelte`)
- Title "One Vendor, Many Hospitals" (15/600). Subtitle "Pricing and containing cyber-triggered clinical AI accumulation · ARECA 2026" (12, `--muted`). The page `<title>` becomes "One Vendor, Many Hospitals · ARECA 2026 interactive companion".
- Tabs: reuse `Tabs.svelte` logic (roles, arrow keys) with the new look. Labels: **Pricing, Reserving, Reinsurance, Method**.
- Actions: `Copy link` (secondary; shows "Link copied" for 1.5 s), `Read the paper ↗` (primary, `--ink`). See section 9 for its URL.

### 5.2 `Rail.svelte` (new; holds the assumption controls now in `App.svelte`)
- Head: "Assumptions" (15/600) and a link-style button "Reset to paper" with `aria-label="Reset to paper defaults"` (e2e test).
- Line under the head: "All values are the paper's. Change any to test it." or "N changes from the paper." (count of params that differ from `DEFAULTS`, ignoring tab and reserve-tab fields).
- Groups, in this order, each with an uppercase group label:
  - **Exposure:** Clinical eligibility *e* (segmented 0.4% / 2% / 25%). Note: "Share of eligible attacks that reach clinical AI."
  - **Claims:** Claim multiplier *c*, pricing (1.18 / 1.36). Claim multiplier *c*, stress (1.18 / 1.36). Note: "Used for capital and reinsurance tests."
  - **Reinsurance:** Reinsurer margin *k* (× SD) slider + number box. Aggregate cover "USD M": two number boxes `[5] xs [17]` (limit xs attachment).
  - **Costs and capital:** Expense ratio *θ* slider + number. Risk appetite slider + number, note "= USD 18.73M net VaR₉₉ limit" (live). Cost of capital (4% / 6%).
- `AssumptionRow`: label left (symbol in `.sym`), "paper 2%" right in mono 11 px `--muted`. When the value differs from the paper default: an 8 px `--warn` square before the label and "paper 2%" turns `--warn`.
- Accessible names of the radiogroups must stay exactly as today ("Clinical eligibility e", "Claim multiplier c for pricing", "Claim multiplier c for stress tests", "Cost of capital"), because the e2e tests use them. Put the visible label in the row and keep `aria-label` with the old text.

### 5.3 `StatusBar.svelte` (new)
- Default: `■` (8 px, `--ok`) + "Paper defaults. Every figure on this page matches the paper."
- Changed: `■` (`--warn`) + "Scenario: e = 25% (paper 2%), k = 0.40 (paper 0.30). Figures marked Δ differ from the paper." + link "Reset".
- Right side (desktop only): "100,000 simulated years per scenario · build {COMMIT}" in mono `--muted`.
- Method tab: "Method and sources. Values below are the paper's inputs."

### 5.4 `Readout.svelte` (new; replaces the `.grid4` of `OutputCard`s)
- One horizontal strip: `border-top: 1.5px solid var(--ink); border-bottom: 1px solid var(--rule)`. Cells separated by 1 px vertical `--rule`. No backgrounds.
- Cell: label (12, `--muted`), value (mono; 40 px for the first cell when `primary`, else 24 px), a bottom line with the sub-text left and the paper mark right.
- **Test hooks:** each cell keeps `class="out"`, the label `class="label"`, the value `class="val"` with `pass` / `fail` classes when given a status, and the paper mark inside it as `.badge` (see 5.5). The e2e tests find cells by exact label text, so keep the labels named in section 8.
- 4 cells per strip. Wraps to 2 × 2 under 1100 px and to primary + 3 columns on phone.

### 5.5 `PaperMark.svelte` (replaces the look of `PaperBadge.svelte`; keep the file name or re-export)
- Same props and the same golden-check logic as `PaperBadge` today.
- Matches: `<span class="badge ok">✓ Fig 2</span>`, mono 11 px `--muted`, the ✓ in `--ok`. Text is the first part of `item.where` shortened: "Sec 4.1" → "§4.1", "Fig 2" stays, "Table 3" stays.
- Differs: `<span class="badge">Δ paper 5,152</span>`, mono 11 px `--warn`.
- `title` attribute keeps the full text ("Matches the paper value 5152 (Fig 2)").
- No background, no border, no pill.

### 5.6 `Figure.svelte` (restyle `ChartFrame.svelte`)
- No card. Order: kicker ("Figure 2" for paper figures; "Tool view · not a paper figure" otherwise), title (15/600, a statement, not a label), legend row, chart, caption row with the units left and "Show as table" link-button right.
- SVG `viewBox` must match the rendered width class of its slot (about 720 for full-width-with-side-ledger, 500 for half width, 1040 for full width) so 11 px text stays 11 px. Make `ChartFrame` take `w` and `h` props instead of the fixed 640 × 300.
- "Show as table" keeps today's behaviour; the table uses `.tl`.

### 5.7 `Ledger.svelte` (new): the build-up list beside Figure 2
- Rows: label left, mono value right, 1 px `--rule` between rows. Total row: `border-top: 3px double var(--ink)`, 15 px, 600.
- One paper mark under the list ("✓ Fig 2, all six" when all six parts match; otherwise list each changed part's mark in its row).

### 5.8 `DataTable` styling: class `.tl` (in tokens.css)
- Booktabs: 1.5 px `--ink` top rule, 1 px `--ink` under the header, 1.5 px `--ink` bottom rule, hairlines between rows, no vertical lines.
- Numbers right-aligned mono. The M2 column has class `hi` (tint + 600).
- Paper marks go in a right-aligned line under the table (one mark per table when all values match; when some differ, show `Δ` marks inside the changed cells as a second line).

### 5.9 `Disclosure.svelte` (restyle)
- `<details>` with a 1 px rule above and below, summary 13/500 with a ▸ / ▾ marker. Body 13 px `--ink-2`. Equations inside in `.sym`-style serif italic at 16 px.

### 5.10 `Segmented.svelte` (restyle)
- Inline (not full width), 1 px `--rule-2` border, square corners, mono 12 px options, min height 32 px (44 px on phone). Selected: `--ink` background, white text. Keep `role="radiogroup"`, `role="radio"`, `aria-checked`.

### 5.11 `Slider.svelte` (restyle)
- 2 px track `--rule-2`, filled part `--ink`, thumb 12 × 14 px white with 1.5 px `--ink` border, square. Number box to the right (mono 12, 64 px wide, right-aligned). Native `<input type="range">` stays underneath for accessibility; style it, don't replace it.

### 5.12 `AppetiteMeter.svelte` (new; Reinsurance tab)
- Framed block (white, 1 px `--rule`, padding 16/20). Title "Net VaR₉₉ against the appetite" left; right: "**17.0** / 18.73 USD M · within appetite, 1.7M headroom" (or "over appetite by 44.8M" in `--warn`).
- Bar 10 px high, `--bg` track, `--ink` fill to the net VaR₉₉, a 2 px `--warn` tick at the appetite, a 2 px `--orange` tick at "before cover". Scale max = max(25, 1.2 × before-cover VaR₉₉), rounded up to 5.
- Labels under the bar in mono 11: "0", "appetite 18.73" (`--warn`), "before cover 21.2" (`--ink-2`), max.
- **Test hook:** the block also carries `class="out"`, a `.label` with the exact text "Net VaR₉₉ vs risk appetite" (can be `sr-only` if the visible title differs), a `.val` with `pass`/`fail`, and the `.badge`.

### 5.13 Buttons
- Primary: `--ink` fill, white text (only "Read the paper ↗" and the phone sheet's "Done").
- Secondary: white, 1 px `--rule-2`, hover border `--ink`.
- Link-button: underlined 12 px `--ink-2` ("Reset to paper", "Show as table", "Use pricing c").

---

## 6. Screens

Headline sentences are built from the live values with the existing `fmt.ts` helpers. When a value is changed from the paper, the sentence still reads correctly. Each template below gives the default rendering in brackets.

### 6.1 Pricing (`01-pricing`)

1. Kicker: `§4.1 Pricing · Equation 22 · e = {eLabel}, c = {cp}`
2. Headline: `Each AI hospital pays {usd(premium)} a year, {ratio}× its expected AI loss.` → [Each AI hospital pays USD 5,152 a year, 2.3 times its expected AI loss.] Write "times" in words in the headline; use "×" in the readout.
3. Lede: `Reinsurance margin, not expected claims, drives the gap. The premium is {share} of the same hospitals' ordinary malpractice loss.` Only show the first sentence when margin (layer margin + aggregate cover) > expected claims (loss kept + layer expected); otherwise drop it.
4. Readout (4 cells, first primary):
   - "Premium per AI hospital" · `usd(b.premium)` · sub "Eq. 22, both covers at c = {cp}" · mark `premium_e2_c118`
   - "Expected gross loss" · `usd(gross)` · sub "per AI hospital" · mark `expected_gross_per_hosp_e2`
   - "Premium ÷ expected loss" · `{ratio}×` · sub "loading" · mark: show "✓ §4.1" when the value rounds to 2.3 at defaults, else "Δ paper 2.3×"
   - "Share of ordinary loss" · `pct(..., 2)` · sub "of malpractice loss" · same rule against 0.34%
5. Row: Figure 2 (left, flex 999 1 560px) + Build-up ledger (right, flex 1 1 280px).
   - Figure kicker "Figure 2", title "Where the {usd(premium)} comes from", legend: Expected claims (blue), Reinsurance margin and cover (orange), Expenses (green).
   - Ledger rows: Loss kept by the insurer; Per-claim layer, expected; Per-claim layer margin, *k* × SD; Aggregate cover price; Expenses, *θ* = {th}; **Premium**. No subtotal row (expected claims 2,224 ≠ expected gross loss 2,252 because the gross figure includes the aggregate layer's expected loss; a subtotal invites the question).
6. Disclosure "Show the working (Equation 22)": formula in serif italic, then the existing explanation text.
7. Section "Table 2 · e = {eLabel}" with title `A model that ignores the shared vendor under-prices by {1 − M0/M2}` → [44%], and sub-text "Same 499 hospitals under three loss models. Premiums at c = {cp}; tail measures after the per-claim layer at c = {cs}. M0 books each eligible attack as one claim, its most favourable reading." Columns: Measure, M0, Independent, M2 (shared vendor) with `hi`. Rows as today. Mark line under the table.

### 6.2 Reserving (`02-reserving`)

1. Kicker: `§4.1 Reserving · Equations 23 and 24 · {pattern} pattern`
2. Headline (paper example mode): `An attack of {num(D)} harmful hospital-days needs a {usdM(ibnr,2)} IBNR at year-end. M0 would book {usdM(m0,2)}.`
   Single-attack mode: `{t} months after discovery, an attack of {num(D)} harmful hospital-days still needs a {usdM(ibnr,2)} IBNR.` When `ibnr = 0`: `{t} months after discovery the 36-month window has closed, so this attack needs no IBNR.`
3. Lede: "Reserve at Discovery books the expected cost of logged harmful days when the vendor reports the attack, before claims arrive."
4. Input bar (white, 1 px `--rule`, padding 16/20, wraps): Valuation (Paper example / Single attack), Reporting pattern *G*(t) (Milliman / Florida), Hospitals hit, Harmful days each, Claim multiplier *c* (shows "1.18 · follows pricing" until edited, then a number box and "Use pricing c" link-button), and in single mode the two sliders (months since discovery *t*, months to end of policy year *w*). Right end: `D = 40 × 25 = 1,000 hospital-days` in mono.
5. Readout: "IBNR" (primary; keep this exact label for the e2e test; sub `D · λ · E[X] · [κ − G(t*)]`), "Expected cost" (sub "USD {costPerDay} per harmful day"), "κ, inside window" / "κ, policy-year average", "Filed by year-end" / "G(t*) filed so far".
6. Row of two half-width figures:
   - **Figure 3** "The reserve is on the books from discovery". Paper encoding: Reserve at Discovery line in blue at 100% from month 0, claims filed G(t) in orange, IBNR area in green at 16% opacity, orange pre-discovery band (−0.58 to 0), dashed discovery line, dot and label "half filed by month 11". In single mode add the `t` marker as today (ink, 1.5 px).
   - **Figure 4** "Most attacks are small, a few hold the harm". Paper encoding: x = IBNR for one attack at year-end, USD M, log scale 0.001 to 30; blue = cumulative share of attacks, orange = cumulative share of harmful days; dashed vertical at the M0 reserve (USD 0.15M) with dots and labels "69% of attacks below" / "but only 5% of days".
7. Section "Attack-size view", title "Above 377 days, one claim per attack under-reserves", sub "The two methods agree at {breakEven} hospital-days. {below}% of attacks fall below that size but cause only {days}% of harmful days." Table (Measure, Value, Paper): M0 reserve, Break-even attack size vs M0, Attacks below break-even, Their share of harmful days, IBNR median attack, IBNR mean attack. Values and marks from the existing `stats` and `OutputCard` checks.
8. Disclosure "Run-off of one policy year: IBNR {58%} of incurred at year-end 1, RBNS peaks at {usdM} at year-end {3}, IBNR zero from year-end {4}", containing the existing RunOff chart (restyled, stacked IBNR blue / RBNS orange) and its table.
9. Note under it: "Attack-size and run-off figures use the paper's e = 2% attack list and run-off table; they do not change with e, D or t." (existing text).

### 6.3 Reinsurance (`03-reinsurance`)

1. Kicker: `§4.3 Capital and reinsurance · stress case c = {cs} · e = {eLabel}`
2. Headline:
   - passes: `A USD {lim}M xs {att}M aggregate cover brings the 1-in-100 loss to {usdM(var99,1)}, inside the {usdM(appetite,2)} appetite.`
   - fails: `Even with a USD {lim}M xs {att}M aggregate cover, the 1-in-100 loss is {usdM(var99,1)}, {usdM(var99 − appetite,1)} over the {usdM(appetite,2)} appetite.`
   - no cover (lim = 0): `Without an aggregate cover the 1-in-100 loss is {usdM}, {inside / over} the {usdM} appetite.`
3. Lede: `The cover pays about one year in {paysOneIn} and costs {usdM(price,2)} a year, of which {usdM(margin,2)} is the reinsurer's margin.`
4. AppetiteMeter (5.12).
5. Readout 1: "TVaR₉₉ net", "1-in-200 net" (sub "before cover {none.var995}"), "Years over appetite" (sub "{none.over} before cover"), "Capital freed" (sub "worth {worth} a year at {coc}").
6. Readout 2: "Cover price a year", "Reinsurer margin a year" (sub "{share}% of premium"), "Cover pays" ("1 year in 63"), "Premium with this cover" (sub "per AI hospital, c = {cp}").
7. Full-width chart, kicker "Tool view · not a paper figure", title "The cover cuts the tail where the clustered model breaks the appetite". Return period 2 to 500 (log), USD M. Series: M0 (`--series-grey`, 1.5 px), Independent (`--series-slate`, 1.5 px), M2 before cover (`--orange`, 2 px), M2 after current cover (`--ink`, 2.5 px). Direct labels at the right end with a short coloured line before each label, text in `--ink-2` (net in `--ink` 600). Dashed `--warn` appetite line labelled "risk appetite 18.73". Light vertical at 100 years labelled "1 in 100". No legend row.
8. Section "Table 3 · USD M a year", title "Options tested", sub as in the mockup. Rows: None; current cover (label "{lim} xs {att} aggregate · chosen" when it equals 5 xs 17, otherwise "Current: {lim} xs {att} aggregate" as an extra row, highlighted with `hi`); 5 xs 17; 10 xs 17; 20 xs 17; "10 xs 15 per attack · as published" (static paper values). Mark line under.
9. If e = 25%: note "At e = 25% the cheapest cover that passes in the paper is USD 100M xs 17.5M (margin USD 3.3M a year)."

### 6.4 Method (`04-method`)

1. Kicker: "Method, assumptions and sources · read with Sections 2 to 7 of the paper". Headline: "How every number on this site is computed, and where each input comes from."
2. Two columns: sticky table of contents (200 px; links to anchors: Loss model, Premium, Harmful days, Reserve at Discovery, Risk appetite, Assumption register, Sources, Limitations, Reproducibility) and the content.
3. Equation blocks: title + equation number right "(22)"; equation in Plex Serif italic 17 px; one paragraph. Text from today's Method tab.
4. Assumption register as `.tl` (Item, Value, Tested, Basis). Claims window basis: **"Milliman pattern: 37.4% / 8.7% / 4.4% outside"** (see section 9).
5. Sources: today's list. Limitations: today's list, as plain paragraphs with hairlines between.
6. Reproducibility: inside a Disclosure; the checksum table in mono 12 px.

### 6.5 Loading, empty and error states
- Loading: skeleton bars in `--rule` at the size of the readout values and chart boxes, plus `role="status"` text "Loading the simulation outputs…" (keep the word "Loading" for the e2e helper). No spinner.
- Error: a ruled block, `--warn` square + "Could not load {file}. Reload the page." with the error text in mono below.

---

## 7. Charts: shared rules

- No frame around charts. Gridlines 1 px `--rule`; the zero line 1 px `--ink`.
- Axis tick labels mono 11 px `--muted`. Axis titles go in the caption row, not rotated on the axis.
- Line widths: main series 2 to 2.5 px; reference series 1.5 px; reference lines 1 px dashed `2 3` or `3 2`.
- Bars: no rounded corners, 50% of the band width.
- Value labels on bars: mono 12 px `--ink`, 600 for the total.
- Annotations: Plex Sans 11 px `--ink` / `--ink-2`, never in a series colour.
- Every chart keeps "Show as table" and an `aria-label` that states the main reading in one sentence.
- Paper figures (2, 3, 4) keep the paper's colours and series. Tool-only charts say "Tool view · not a paper figure".

---

## 8. Test hooks the redesign must keep

`web/tests/e2e/smoke.spec.ts` depends on:

| Hook | Where | Keep |
|---|---|---|
| `.out` with `.label` exact text | readout cells, AppetiteMeter | "Premium per AI hospital", "IBNR", "Net VaR₉₉ vs risk appetite" |
| `.val`, `.val.fail` | readout values, meter | value text identical (e.g. "USD 5,152", "USD 0.41M", "USD 43,680") |
| `.badge`, `.badge.ok` | PaperMark | `.ok` when matching |
| radiogroup names | Rail | "Clinical eligibility e" with radios "0.4%", "2%", "25%" |
| button name | Rail / sheet | "Reset to paper defaults", "Assumptions" (phone) |
| tab names | header | update the test from "Reserve" to "Reserving" and "Method & sources" to "Method" |
| status text | loading | contains "Loading" |

Allowed test edits: the two tab names, and `.badge` text `'changed'` → a regex `/^Δ/`. Nothing else.

---

## 9. Content fixes (do these too)

1. **Title.** Replace "Reserve at Discovery: interactive check" everywhere (header, `<title>`, README, REPORT) with "One Vendor, Many Hospitals" (+ subtitle in 5.1).
2. **Window share.** Method tab shows 4.5% for the 36-month window; the paper says 4.4%. The data file stores the share rounded to 4 decimals (`0.0445`), so rounding it again gives 4.5. Show the paper's three values as text ("37.4% / 8.7% / 4.4%"), with a code comment that they are the paper's figures from `task3_policy_year.csv` before rounding. Do not change `golden.json` or the data files.
3. **Paper link.** "Read the paper ↗" must open the PDF. Ask Yor for the direct PDF link (Google Drive file link) and put it in `PAPER_URL` in `web/src/lib/meta.ts`. Until then, keep the Drive folder link and label the button "Paper and files ↗".
4. **REPORT.md** is stale (says "not deployed"). Update after deploy: live URL, commit, test counts, Lighthouse.
5. **Phone tabs.** No tab label may be cut off at 390 px (now "Method & sources" is cut).
6. **First load.** Load only what the open tab needs: Pricing needs `M2_e{e}_c{cp}` first; load the three stress arrays after first paint. Target under 1 MB before the readout shows. Optional if time runs out.

---

## 10. Accessibility checklist

- Text contrast ≥ 4.5:1 (all tokens above pass on `--bg` and `--surface`, except blue and orange, which are never text).
- Focus visible on every control; tab order header → rail → main.
- Tabs: arrow keys, `aria-selected`, `aria-controls` (existing logic).
- Sheet on phone: focus trap, `Esc`, return focus, `aria-modal="true"`, labelled by "Assumptions".
- Charts: `role="img"` + one-sentence `aria-label`; table alternative.
- Numbers update with `aria-live="polite"` on readout values only (not on every table cell).
- Lighthouse accessibility stays at 100.

---

## 11. Acceptance

The redesign is done when all of this holds:

- [ ] Desktop 1440 and phone 390 screenshots of all four tabs look like `screens/` (same structure, type, rules, colours). Put your screenshots in `web/test-results/screens/` (the e2e test already writes them) and copy them to `screens-after/` at the repo root.
- [ ] `python pipeline/reference_calc.py --sb pipeline/inputs/solution_b` → "all match"
- [ ] `pytest pipeline/tests` → 70 passed, 1 skipped (or 71 locally)
- [ ] `cd web && npm test` → 86 passed, no unit test edited
- [ ] `npm run build` → no type errors
- [ ] `npx playwright test` → all pass on desktop and mobile
- [ ] At defaults every paper mark on every tab reads ✓ (the first e2e test checks this)
- [ ] e = 25%: Pricing premium USD 43,680 with a Δ mark; Reinsurance verdict "over appetite"
- [ ] No text in `--blue` or `--orange`; no pills; no shadows; no radius above 2 px; no Google Fonts request (fonts are bundled)
- [ ] Lighthouse mobile: Accessibility 100, Best practices 100, Performance ≥ 90
- [ ] Section 9 items 1 to 5 done (6 optional)
- [ ] CI green on `main`, Pages deployed, live URL opens in a private window
