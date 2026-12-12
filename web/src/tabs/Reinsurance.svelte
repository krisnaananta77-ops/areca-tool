<script lang="ts">
  import { data, ensure, scenario } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { coverStats, premium, N_AI, ORDINARY_LOSS, capitalFreed, capitalWorth } from '../lib/domain';
  import Head from '../lib/ui/Head.svelte';
  import Readout, { type Cell } from '../lib/ui/Readout.svelte';
  import Section from '../lib/ui/Section.svelte';
  import Mark from '../lib/ui/Mark.svelte';
  import PaperBadge from '../lib/ui/PaperBadge.svelte';
  import AppetiteMeter from '../lib/ui/AppetiteMeter.svelte';
  import ReturnPeriod from '../lib/charts/ReturnPeriod.svelte';
  import { paperCheck } from '../lib/paper';
  import { usd, usdM, pct, num, eLabel } from '../lib/fmt';

  const ids = $derived({ m2: `M2_e${params.e}_c${params.cs}`, m0: `M0_e${params.e}_c${params.cs}`, ind: `IND_e${params.e}_c${params.cs}`, p: `M2_e${params.e}_c${params.cp}` });
  $effect(() => { void ensure([ids.m2, ids.p]).then(() => ensure([ids.m0, ids.ind])); });
  const appetite = $derived(params.app * ORDINARY_LOSS);
  const R = $derived(data.arrays[ids.m2]);
  const att = $derived(params.att * 1e6), lim = $derived(params.lim * 1e6);
  const cur = $derived(R ? coverStats(R, att, lim, params.k, appetite) : null);
  const none = $derived(R ? coverStats(R, 1e18, 0, params.k, appetite) : null);
  const freed = $derived(cur && none ? capitalFreed(none.var99, cur.var99) : 0);
  const worth = $derived(capitalWorth(freed, params.coc));
  const pr = $derived(data.arrays[ids.p] && scenario(ids.p) ? premium(data.arrays[ids.p], scenario(ids.p)!, att, lim, params.k, params.th, true, N_AI).premium : 0);
  const passes = $derived(cur ? cur.var99 <= appetite : false);
  const isChosen = $derived(params.att === 17 && params.lim === 5);
  const lbl = $derived(`${params.lim} xs ${params.att}`);
  const series = $derived(data.arrays[ids.m0] && data.arrays[ids.ind] && R && cur ? [
    { name: 'M0', color: 'var(--series-grey)', width: 1.5, sorted: data.arrays[ids.m0] },
    { name: 'Independent', color: 'var(--series-slate)', width: 1.5, sorted: data.arrays[ids.ind] },
    { name: 'M2 before cover', color: 'var(--orange)', width: 2, sorted: R },
    { name: `M2 after ${lbl}`, color: 'var(--ink)', width: 2.5, sorted: cur.net, strong: true },
  ] : null);

  const T = (key: string, a: number, l: number) => R ? { key, s: coverStats(R, a, l, params.k, appetite) } : null;
  const rows = $derived(R ? [T('none', 1e18, 0)!, ...(isChosen ? [] : [{ key: 'cur', s: cur! }]), T('5xs17', 17e6, 5e6)!, T('10xs17', 17e6, 10e6)!, T('20xs17', 17e6, 20e6)!] : []);
  const labelOf = (key: string) => key === 'none' ? 'None' : key === 'cur' ? `Current: ${lbl} aggregate` : key === '5xs17' ? '5 xs 17 aggregate · chosen' : key.replace('xs', ' xs ') + ' aggregate';
  const fields = [
    { id: 'margin', f: (s: { margin: number }) => s.margin / 1e6, show: (v: number) => num(v, 3) },
    { id: 'var99', f: (s: { var99: number }) => s.var99 / 1e6, show: (v: number) => num(v, 1) },
    { id: 'tvar99', f: (s: { tvar99: number }) => s.tvar99 / 1e6, show: (v: number) => num(v, 1) },
    { id: 'over', f: (s: { over: number }) => s.over, show: (v: number) => pct(v, 2) },
  ] as const;
  const bad = $derived.by(() => {
    let n = 0;
    for (const r of rows) { if (r.key === 'cur') continue; for (const f of fields) if (!paperCheck(`table3_${r.key}_${f.id}`, f.f(r.s as never)).ok) n++; }
    return n;
  });

  const headline = $derived(!cur ? 'Loading the simulation outputs…'
    : params.lim === 0 ? `Without an aggregate cover the 1-in-100 loss is ${usdM(cur.var99, 1)}, ${passes ? 'inside' : 'over'} the ${usdM(appetite, 2)} appetite.`
    : passes ? `A USD ${params.lim}M xs ${params.att}M aggregate cover brings the 1-in-100 loss to ${usdM(cur.var99, 1)}, inside the ${usdM(appetite, 2)} appetite.`
    : `Even with a USD ${params.lim}M xs ${params.att}M aggregate cover, the 1-in-100 loss is ${usdM(cur.var99, 1)}, ${usdM(cur.var99 - appetite, 1)} over the ${usdM(appetite, 2)} appetite.`);
  const pays = $derived(cur ? (cur.paysOneIn > 1e6 ? 'never' : `1 year in ${num(cur.paysOneIn)}`) : '');
  const r1 = $derived<Cell[]>(cur && none ? [
    { label: 'TVaR₉₉ net', short: 'TVaR₉₉', value: usdM(cur.tvar99, 1), sub: 'mean of worst 1%', check: 'table3_5xs17_tvar99', pv: cur.tvar99 / 1e6 },
    { label: '1-in-200 net', short: '1-in-200', value: usdM(cur.var995, 1), sub: `before cover ${(none.var995 / 1e6).toFixed(1)}`, check: 'var995_5xs17', pv: cur.var995 / 1e6 },
    { label: 'Years over appetite', short: 'Over', value: pct(cur.over, 2), sub: `${pct(none.over, 2)} before cover`, check: 'table3_5xs17_over', pv: cur.over },
    { label: 'Capital freed', short: 'Freed', value: usdM(freed, 1), sub: `worth ${usdM(worth, 2).replace('USD ', '')} a year at ${pct(params.coc, 0)}`, check: 'capital_freed', pv: freed / 1e6 },
  ] : []);
  const r2 = $derived<Cell[]>(cur ? [
    { label: 'Cover price a year', short: 'Price', value: usdM(cur.price, 2), sub: 'expected recovery + k × SD', check: 'cover_price_c136', pv: cur.price / 1e6 },
    { label: 'Reinsurer margin a year', short: 'Margin', value: usdM(cur.margin, 3), sub: pr ? `${pct(cur.margin / (pr * N_AI), 1)} of premium` : '', check: 'table3_5xs17_margin', pv: cur.margin / 1e6 },
    { label: 'Cover pays', short: 'Pays', value: pays, sub: 'share of years with a recovery', check: 'cover_pays_1_in', pv: cur.paysOneIn },
    { label: 'Premium with this cover', short: 'Premium', value: usd(pr), sub: `per AI hospital, c = ${params.cp}`, check: 'premium_e2_c118', pv: pr },
  ] : []);
</script>

<Head kicker="§4.3 Capital and reinsurance · stress case c = {params.cs} · e = {eLabel(params.e)}" {headline}
  lede={cur ? (params.lim === 0 ? 'With no limit the cover costs nothing and pays nothing.' : `The cover pays about ${cur.paysOneIn > 1e6 ? 'never' : `one year in ${num(cur.paysOneIn)}`} and costs ${usdM(cur.price, 2)} a year, of which ${usdM(cur.margin, 2)} is the reinsurer's margin.`) : ''} />

{#if cur && none}
  <AppetiteMeter var99={cur.var99} before={none.var99} {appetite} pass={passes} />
  <div class="two"><Readout cells={r1} equal /><Readout cells={r2} equal /></div>
  {#if !isChosen}<p class="note">The paper's marks refer to the 5 xs 17 cover and read Δ for other settings.</p>{/if}

  {#if series}<ReturnPeriod {series} appetiteM={appetite / 1e6} netLabel={`M2 after ${lbl}`} />{:else}<p class="note" role="status">Loading comparison models…</p>{/if}

  <Section kicker="Table 3 · USD M a year" title="Options tested" sub="Margin is k × SD of the recovery. Per-attack covers need attack-level data and are shown as published, not recomputed.">
    <div class="table-scroll">
      <div class="table-scroll"><table class="tl">
        <thead><tr><th scope="col">Cover added</th><th scope="col">Margin</th><th scope="col">VaR₉₉</th><th scope="col">TVaR₉₉</th><th scope="col">Years over</th></tr></thead>
        <tbody>
          {#each rows as r}
            <tr><th scope="row" class:hi={r.key === 'cur'}>{labelOf(r.key)}</th>
              {#each fields as f}{@const v = f.f(r.s as never)}<td class:hi={r.key === 'cur'}>{f.show(v)}{#if r.key !== 'cur' && !paperCheck(`table3_${r.key}_${f.id}`, v).ok}<br /><PaperBadge check={`table3_${r.key}_${f.id}`} value={v} />{/if}</td>{/each}
            </tr>
          {/each}
          <tr><th scope="row">10 xs 15 per attack · as published</th><td>0.274</td><td>15.9</td><td>25.6</td><td>0.65%</td></tr>
        </tbody>
      </table></div>
    </div>
    <div class="markline"><Mark ok={bad === 0} label="Table 3, all 20 values" diff={bad} /></div>
    {#if params.e === 0.25}<p class="note" style="margin-top:12px">At e = 25% the cheapest cover that passes in the paper is USD 100M xs 17.5M (margin USD 3.3M a year).</p>{/if}
  </Section>
{:else}
  <div class="skel" role="status"><div class="bar"></div>Loading the simulation outputs…</div>
{/if}

<style>
  .two { display: flex; flex-direction: column; gap: 24px; }
  .markline { text-align: right; margin-top: 8px; }
  .skel { font-size: var(--fs-13); color: var(--muted); } .skel .bar { height: 40px; width: 260px; background: var(--rule); margin: 12px 0; }
  @media (max-width: 899px) { .markline { text-align: left; } }
</style>
