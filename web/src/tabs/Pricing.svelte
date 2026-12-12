<script lang="ts">
  import { data, ensure, scenario } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { N_AI, ORDINARY_LOSS, premium, premiumFromMeta, expectedGrossPerHospital, varAt, tvar99 } from '../lib/domain';
  import Head from '../lib/ui/Head.svelte';
  import Readout, { type Cell } from '../lib/ui/Readout.svelte';
  import Ledger from '../lib/ui/Ledger.svelte';
  import Section from '../lib/ui/Section.svelte';
  import Mark from '../lib/ui/Mark.svelte';
  import PaperBadge from '../lib/ui/PaperBadge.svelte';
  import Disclosure from '../lib/ui/Disclosure.svelte';
  import Waterfall from '../lib/charts/Waterfall.svelte';
  import { paperCheck } from '../lib/paper';
  import { usd, pct, num, eLabel } from '../lib/fmt';

  const idP = $derived(`M2_e${params.e}_c${params.cp}`);
  const idS = (m: string) => `${m}_e${params.e}_c${params.cs}`;
  // The comparison files (about 0.9 MB) load after the first view has painted, so the premium appears sooner.
  $effect(() => { void ensure([idP]).then(() => new Promise((r) => setTimeout(r, 400))).then(() => ensure([idS('M0'), idS('IND'), idS('M2')])); });

  const R = $derived(data.arrays[idP]);
  const meta = $derived(scenario(idP));
  const b = $derived(R && meta ? premium(R, meta, params.att * 1e6, params.lim * 1e6, params.k, params.th, true, N_AI) : null);
  const gross = $derived(meta ? expectedGrossPerHospital(meta, N_AI) : 0);
  const appetite = $derived(params.app * ORDINARY_LOSS);
  const ratio = $derived(b && gross ? b.premium / gross : 0);
  const share = $derived(b ? (b.premium * N_AI) / ORDINARY_LOSS : 0);
  const marginDrives = $derived(b ? b.pcMargin + b.aggregate > b.expenses : false);

  const T9 = { M0: ['m0_premium', 'm0_no_claim', 'm0_var99', 'm0_tvar99'], IND: ['indep_premium', 'indep_no_claim', 'indep_var99', 'indep_tvar99'], M2: ['m2_premium', 'table2_m2_no_claim_share', 'table2_m2_var99', 'table2_m2_tvar99'] } as const;
  const cols = [{ m: 'M0', t: 'M0' }, { m: 'IND', t: 'Independent' }, { m: 'M2', t: 'M2 (shared vendor)' }] as const;
  const t2 = $derived.by(() => {
    if (!b) return null;
    return cols.map(({ m }) => {
      const mp = scenario(`${m}_e${params.e}_c${params.cp}`), Rs = data.arrays[idS(m)];
      if (!mp || !Rs) return null;
      const p = m === 'M2' ? b.premium : premiumFromMeta(mp, params.k, params.th, N_AI);
      const v = varAt(Rs, 0.99);
      return { m, p, nc: mp.p_no_claim, v: v / 1e6, t: tvar99(Rs) / 1e6, need: v > appetite };
    });
  });
  const t2ready = $derived(t2 !== null && t2.every((c) => c !== null));
  const diffs = $derived.by(() => {
    if (!t2ready || !t2) return { bad: 0, n: 0 };
    let bad = 0, n = 0;
    for (const c of t2) { if (!c) continue; const ids = T9[c.m]; const vals = [c.p, c.nc, c.v, c.t]; vals.forEach((v, i) => { n++; if (!paperCheck(ids[i], v).ok) bad++; }); }
    return { bad, n };
  });
  const underprice = $derived(t2ready && t2 && t2[0] && t2[2] ? 1 - t2[0].p / t2[2].p : 0);

  const ratioOk = $derived(ratio.toFixed(1) === '2.3'), shareOk = $derived((share * 100).toFixed(2) === '0.34');
  const cells = $derived<Cell[]>(b ? [
    { label: 'Premium per AI hospital', value: usd(b.premium), sub: `Eq. 22, both covers at c = ${params.cp}`, check: 'premium_e2_c118', pv: b.premium, primary: true },
    { label: 'Expected gross loss', short: 'Exp. loss', value: usd(gross), sub: 'per AI hospital', check: 'expected_gross_per_hosp_e2', pv: gross },
    { label: 'Premium ÷ expected loss', short: 'Loading', value: `${ratio.toFixed(1)}×`, sub: 'loading', mark: ratioOk ? { ok: true, text: '§4.1' } : { ok: false, text: '2.3×' } },
    { label: 'Share of ordinary loss', short: 'Of ordinary', value: pct(share, 2), sub: 'of malpractice loss', mark: shareOk ? { ok: true, text: '§4.1' } : { ok: false, text: '0.34%' } },
  ] : []);
  const parts = $derived(b ? [
    { label: 'Loss kept by the insurer', v: b.kept, check: 'fig2_kept' },
    { label: 'Per-claim layer, expected', v: b.pcExpected, check: 'fig2_perclaim_expected' },
    { label: 'Per-claim layer margin, k × SD', v: b.pcMargin, check: 'fig2_perclaim_margin' },
    { label: 'Aggregate cover price', v: b.aggregate, check: 'fig2_aggregate_cover' },
    { label: `Expenses, θ = ${+(params.th * 100).toFixed(1)}%`, v: b.expenses, check: 'fig2_expenses' },
  ] : []);
</script>

<Head kicker="§4.1 Pricing · Equation 22 · e = {eLabel(params.e)}, c = {params.cp}"
  headline={b ? `Each AI hospital pays ${usd(b.premium)} a year, ${ratio.toFixed(1)} times its expected AI loss.` : 'Loading the simulation outputs…'}
  lede={b ? `${marginDrives ? 'Reinsurance margin, not expected claims, drives the gap. ' : ''}The premium is ${pct(share, 2)} of the same hospitals' ordinary malpractice loss.` : ''} />

{#if b && meta}
  <div>
    <Readout {cells} />
  </div>

  <div class="row">
    <div class="fig"><Waterfall {b} expectedGross={gross} /></div>
    <div class="led"><Ledger rows={parts} total={{ label: 'Premium', v: b.premium, check: 'premium_e2_c118' }} /></div>
  </div>

  <Disclosure summary="Show the working (Equation 22)">
    <p class="eq"><i class="sym">P</i> = ( E[<i class="sym">A</i><sub>ret</sub>] + Σ<sub>ℓ</sub> ( E[<i class="sym">R</i><sub>ℓ</sub>] + <i class="sym">k</i> · SD[<i class="sym">R</i><sub>ℓ</sub>] ) ) / ( <i class="sym">n</i><sub>AI</sub> · (1 − <i class="sym">θ</i>) )</p>
    <p><i class="sym">A</i><sub>ret</sub> is the loss kept after both covers. <i class="sym">R</i><sub>ℓ</sub> is the recovery from layer ℓ: the USD 20M xs 5M per-claim layer and the annual aggregate cover. <i class="sym">n</i><sub>AI</sub> = 499, <i class="sym">θ</i> = {pct(params.th)} expenses, <i class="sym">k</i> = {pct(params.k, 0)} reinsurer margin, as a share of the SD of the recovery.</p>
  </Disclosure>

  <Section kicker="Table 2 · e = {eLabel(params.e)}" title={t2ready ? `A model that ignores the shared vendor under-prices by ${pct(underprice, 0)}` : 'Conventional and clustered models'}
    sub="Same 499 hospitals under three loss models. Premiums at c = {params.cp}; tail measures after the per-claim layer at c = {params.cs}. M0 books each eligible attack as one claim, its most favourable reading.">
    {#if t2ready && t2}
      <div class="table-scroll">
        <div class="table-scroll"><table class="tl">
          <thead><tr><th scope="col">Measure</th>{#each cols as c}<th scope="col" class:hi={c.m === 'M2'}>{c.t}</th>{/each}</tr></thead>
          <tbody>
            {#each [{ n: 'Premium per AI hospital, USD', i: 0, f: (v: number) => num(v) }, { n: 'Years with no AI claim', i: 1, f: (v: number) => pct(v, 0) }, { n: 'VaR₉₉, USD M', i: 2, f: (v: number) => num(v, 1) }, { n: 'TVaR₉₉, USD M', i: 3, f: (v: number) => num(v, 1) }] as r}
              <tr><th scope="row">{r.n}</th>{#each t2 as c}{#if c}{@const v = [c.p, c.nc, c.v, c.t][r.i]}<td class:hi={c.m === 'M2'}>{r.f(v)}{#if !paperCheck(T9[c.m][r.i], v).ok}<br /><PaperBadge check={T9[c.m][r.i]} value={v} />{/if}</td>{/if}{/each}</tr>
            {/each}
            <tr><th scope="row">Needs the aggregate cover (VaR₉₉ above {num(appetite / 1e6, 2)})</th>{#each t2 as c}{#if c}<td class:hi={c.m === 'M2'}>{c.need ? 'Yes' : 'No'}</td>{/if}{/each}</tr>
          </tbody>
        </table></div>
      </div>
      <div class="markline"><Mark ok={diffs.bad === 0} label="Table 2, all {diffs.n} values" diff={diffs.bad} /></div>
    {:else}
      <p class="note" role="status">Loading comparison models…</p>
    {/if}
  </Section>
{:else}
  <div class="skel" role="status"><div class="bar"></div><div class="bar b2"></div>Loading the simulation outputs…</div>
{/if}

<style>
  .row { display: flex; flex-wrap: wrap; gap: 32px; align-items: flex-start; }
  .fig { flex: 999 1 560px; min-width: 0; } .led { flex: 1 1 280px; min-width: 240px; padding-top: 22px; }
  .markline { text-align: right; margin-top: 8px; }
  .eq { font-family: var(--font-serif); font-style: italic; font-size: 16px; margin-bottom: 8px; }
  .skel { font-size: var(--fs-13); color: var(--muted); } .skel .bar { height: 40px; width: 260px; background: var(--rule); margin: 12px 0; } .skel .b2 { height: 200px; width: 100%; }
  @media (max-width: 899px) { .row { gap: 24px; } .led { padding-top: 0; } }
</style>
