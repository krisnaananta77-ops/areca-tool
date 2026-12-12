<script lang="ts">
  import { data, ensure } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { costPerDay, breakEvenDays, G, kappaAttack, runoffSummary, attackStats, EX } from '../lib/domain';
  import Head from '../lib/ui/Head.svelte';
  import Readout, { type Cell } from '../lib/ui/Readout.svelte';
  import Section from '../lib/ui/Section.svelte';
  import Segmented from '../lib/ui/Segmented.svelte';
  import Slider from '../lib/ui/Slider.svelte';
  import NumberField from '../lib/ui/NumberField.svelte';
  import PaperBadge from '../lib/ui/PaperBadge.svelte';
  import Disclosure from '../lib/ui/Disclosure.svelte';
  import Timeline from '../lib/charts/Timeline.svelte';
  import AttackCDF from '../lib/charts/AttackCDF.svelte';
  import RunOff from '../lib/charts/RunOff.svelte';
  import { usdM, pct, num } from '../lib/fmt';

  $effect(() => { void ensure(['attacks']); });
  const cur = $derived(data.curves);
  const c = $derived(params.cr ?? params.cp);
  const D = $derived(params.nh * params.dd);
  const single = $derived(params.mode === 'single');
  const py = $derived(cur?.policy_year[params.pat]);
  const kappa = $derived(cur ? (single ? kappaAttack(cur, params.w, params.pat) : py!.kappa) : 0);
  const tStar = $derived(single ? Math.min(params.t, params.w + 36) : 0);
  const gT = $derived(cur ? (single ? G(cur, params.pat, tStar) : py!.G_ye) : 0);
  const cost = $derived(D * costPerDay(c));
  const ibnr = $derived(Math.max(0, cost * (kappa - gT)));
  const m0 = $derived(EX * (kappa - gT));
  const days = $derived(data.arrays['attacks']);
  const stats = $derived(cur && days ? attackStats(days, c, py!.kappa, py!.G_ye) : null);
  const ro = $derived(cur ? runoffSummary(cur.runoff[params.pat]) : null);
  const m0Fixed = $derived(py ? EX * (py.kappa - py.G_ye) : 0);
  const be = $derived(breakEvenDays(c));
  const modeOpts = [{ v: 'paper', t: 'Paper example' }, { v: 'single', t: 'Single attack' }];
  const patOpts = [{ v: 'Milliman', t: 'Milliman' }, { v: 'Florida', t: 'Florida' }];
  const headline = $derived(
    !cur ? 'Loading the reporting curves…'
    : !single ? `An attack of ${num(D)} harmful hospital-days needs a ${usdM(ibnr, 2)} IBNR at year-end. M0 would book ${usdM(m0, 2)}.`
    : ibnr === 0 ? `${params.t} months after discovery the 36-month window has closed, so this attack needs no IBNR.`
    : `${params.t} months after discovery, an attack of ${num(D)} harmful hospital-days still needs a ${usdM(ibnr, 2)} IBNR.`);
  const cells = $derived<Cell[]>(cur ? [
    { label: 'IBNR', value: usdM(ibnr, 2), sub: 'D · λ · E[X] · [κ − G(t*)]', check: 'ibnr_example', pv: ibnr / 1e6, primary: true },
    { label: 'Expected cost', short: 'Exp. cost', value: usdM(cost, 2), sub: `USD ${num(costPerDay(c))} per harmful day`, check: 'cost_per_day_c118', pv: costPerDay(c) },
    { label: single ? 'κ, inside window' : 'κ, inside window', short: 'κ', value: pct(kappa), sub: single ? 'share inside the window' : 'policy-year average', check: 'kappa_avg', pv: kappa },
    { label: single ? 'Filed so far' : 'Filed by year-end', short: single ? 'Filed' : 'Filed', value: pct(gT), sub: single ? 'G(t*)' : 'G at year-end', check: 'G_yearend', pv: gT },
  ] : []);
</script>

<Head kicker="§4.1 Reserving · Equations 23 and 24 · {params.pat} pattern" {headline}
  lede="Reserve at Discovery books the expected cost of logged harmful days when the vendor reports the attack, before claims arrive." />

<div class="inbar">
  <div class="f"><span class="fl">Valuation</span><Segmented id="mode" label="Valuation" options={modeOpts} bind:value={params.mode} /></div>
  <div class="f"><span class="fl">Reporting pattern <i class="sym">G</i>(t)</span><Segmented id="pat" label="Reporting pattern" options={patOpts} bind:value={params.pat} /></div>
  <div class="f"><label class="fl" for="nh">Hospitals hit</label><NumberField id="nh" label="Hospitals hit" min={1} max={5000} bind:value={params.nh} /></div>
  <div class="f"><label class="fl" for="dd">Harmful days each</label><NumberField id="dd" label="Harmful days each" min={0} max={365} bind:value={params.dd} /></div>
  <div class="f"><span class="fl">Claim multiplier <i class="sym">c</i></span>
    {#if params.cr === null}
      <span class="cv"><span class="mono">{c.toFixed(2)}</span> <span class="muted">· follows pricing</span> <button class="link-btn" type="button" onclick={() => (params.cr = c)}>Change</button></span>
    {:else}
      <span class="cv"><NumberField id="cr" label="Claim multiplier c" min={1.05} max={1.5} step={0.01} width={72} bind:value={() => c, (v) => (params.cr = v)} /> <button class="link-btn" type="button" onclick={() => (params.cr = null)}>Use pricing c</button></span>
    {/if}
  </div>
  {#if single}
    <div class="f wide"><span class="fl">Months since discovery <i class="sym">t</i></span><Slider id="t" label="Months since discovery t" min={0} max={60} step={0.5} bind:value={params.t} decimals={1} /></div>
    <div class="f wide"><span class="fl">Months to end of policy year <i class="sym">w</i></span><Slider id="w" label="Months from discovery to end of policy year" min={0} max={12} step={0.5} bind:value={params.w} decimals={1} /></div>
  {/if}
  <div class="dline mono"><i class="sym">D</i> = {params.nh} × {params.dd} = {num(D)} hospital-days</div>
</div>

{#if cur && py}
  <Readout {cells} />

  <div class="figs">
    <Timeline G={cur.G[params.pat]} t={single ? params.t : null} />
    {#if days && stats}<AttackCDF {days} rate={stats.rate} m0={m0Fixed / 1e6} />{:else}<p class="note" role="status">Loading attack data…</p>{/if}
  </div>

  {#if stats && ro}
    <Section kicker="Attack-size view" title={`Above ${num(be)} days, one claim per attack under-reserves`}
      sub={`The two methods agree at ${num(be)} hospital-days. ${pct(stats.shareAttacksBelow, 0)} of attacks fall below that size but cause only ${pct(stats.shareDaysBelow, 0)} of harmful days.`}>
      <div class="table-scroll">
        <table class="tl">
          <thead><tr><th scope="col">Measure</th><th scope="col">Value</th><th scope="col">Paper</th></tr></thead>
          <tbody>
            <tr><th scope="row">M0 reserve, one claim per attack</th><td>{usdM(m0, 2)}</td><td><PaperBadge check="m0_reserve" value={m0 / 1e6} /></td></tr>
            <tr><th scope="row">Break-even attack size vs M0</th><td>{num(be)} days</td><td><PaperBadge check="breakeven_days" value={be} /></td></tr>
            <tr><th scope="row">Attacks below break-even</th><td>{pct(stats.shareAttacksBelow, 0)}</td><td><PaperBadge check="attacks_below_breakeven" value={stats.shareAttacksBelow} /></td></tr>
            <tr><th scope="row">Their share of harmful days</th><td>{pct(stats.shareDaysBelow, 0)}</td><td><PaperBadge check="days_below_breakeven" value={stats.shareDaysBelow} /></td></tr>
            <tr><th scope="row">IBNR, median attack</th><td>{usdM(stats.ibnrMedian, 2)}</td><td><PaperBadge check="ibnr_median_attack" value={stats.ibnrMedian / 1e6} /></td></tr>
            <tr><th scope="row">IBNR, mean attack</th><td>{usdM(stats.ibnrMean, 2)}</td><td><PaperBadge check="ibnr_mean_attack" value={stats.ibnrMean / 1e6} /></td></tr>
          </tbody>
        </table>
      </div>
      <p class="note" style="margin-top:8px">Attack-size and run-off figures use the paper's e = 2% attack list and run-off table; they do not change with e, D or t. Attack-size figures follow c and the pattern.</p>
    </Section>

    <Disclosure summary={`Run-off of one policy year: IBNR ${pct(ro.ibnrShareYe1, 0)} of incurred at year-end 1, RBNS peaks at ${usdM(ro.rbnsPeak, 2)} at year-end ${ro.rbnsPeakYe}, IBNR zero from year-end ${ro.ibnrZeroFromYe}`}>
      <RunOff rows={cur.runoff[params.pat]} />
      <div class="ro-marks"><PaperBadge check="runoff_ibnr_share_ye1" value={ro.ibnrShareYe1} /> <PaperBadge check="runoff_rbns_peak" value={ro.rbnsPeak / 1e6} /></div>
    </Disclosure>
  {/if}
{:else}
  <div class="skel" role="status"><div class="bar"></div>Loading the reporting curves…</div>
{/if}

<style>
  .inbar { display: flex; flex-wrap: wrap; gap: 16px 28px; align-items: flex-end; background: var(--surface); border: 1px solid var(--rule); padding: 16px 20px; }
  .f { display: flex; flex-direction: column; gap: 6px; min-width: 0; } .f.wide { flex: 1 1 220px; }
  .fl { font-size: var(--fs-12); color: var(--muted); }
  .cv { display: inline-flex; gap: 8px; align-items: baseline; font-size: var(--fs-13); min-height: 32px; }
  .dline { flex-basis: 100%; text-align: right; font-size: var(--fs-12); color: var(--ink-2); }
  .figs { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(420px, 100%), 1fr)); gap: 32px; }
  .ro-marks { display: flex; gap: 16px; justify-content: flex-end; margin-top: 8px; }
  .skel { font-size: var(--fs-13); color: var(--muted); } .skel .bar { height: 40px; width: 260px; background: var(--rule); margin: 12px 0; }
  @media (max-width: 899px) { .dline { text-align: left; } .inbar { padding: 16px; } }
</style>
