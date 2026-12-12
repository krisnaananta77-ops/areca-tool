<script lang="ts">
  import { data, ensure } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { costPerDay, lambda, breakEvenDays, G, kappaAttack, runoffSummary, attackStats, EX } from '../lib/domain';
  import OutputCard from '../lib/ui/OutputCard.svelte';
  import Segmented from '../lib/ui/Segmented.svelte';
  import Slider from '../lib/ui/Slider.svelte';
  import NumberField from '../lib/ui/NumberField.svelte';
  import Timeline from '../lib/charts/Timeline.svelte';
  import AttackCDF from '../lib/charts/AttackCDF.svelte';
  import RunOff from '../lib/charts/RunOff.svelte';
  import { usd, usdM, pct, num } from '../lib/fmt';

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
  const modeOpts = [{ v: 'paper', t: 'Paper example' }, { v: 'single', t: 'Single attack' }];
  const patOpts = [{ v: 'Milliman', t: 'Milliman (base)' }, { v: 'Florida', t: 'Florida (check)' }];
</script>

<section aria-labelledby="h-reserve">
  <h2 id="h-reserve">Reserve at Discovery (Eq. 24)</h2>
  <div class="card inputs section">
    <Segmented id="mode" label="Mode" options={modeOpts} bind:value={params.mode} />
    <Segmented id="pat" label="Reporting pattern G(t)" options={patOpts} bind:value={params.pat} />
    <NumberField id="nh" label="Hospitals hit" min={1} max={5000} bind:value={params.nh} />
    <NumberField id="dd" label="Harmful days each" min={0} max={365} step={1} bind:value={params.dd} />
    <NumberField id="cr" label="Claim multiplier c" min={1.05} max={1.5} step={0.01} hint={params.cr === null ? 'follows the pricing c' : ''} bind:value={() => c, (v) => (params.cr = v)} />
    {#if single}
      <Slider id="t" label="Months since discovery t" min={0} max={60} step={0.5} bind:value={params.t} fmt={(v) => `${v}`} />
      <Slider id="w" label="Months from discovery to end of policy year" min={0} max={12} step={0.5} bind:value={params.w} fmt={(v) => `${v}`} />
    {/if}
    <div><button class="btn" type="button" onclick={() => (params.cr = null)} disabled={params.cr === null}>Use pricing c</button></div>
  </div>
  <p class="note">{single ? 'Single attack: valued t months after discovery; the window ends w + 36 months after discovery.' : 'Paper example: discovery spread evenly over the policy year, valued at year-end.'} D = {params.nh} × {params.dd} = {num(D)} harmful hospital-days. λ = {lambda(c).toFixed(5)}.</p>

  {#if cur && py}
    <div class="grid4 section">
      <OutputCard label="Expected cost D·λ·E[X]" value={usd(cost)} sub="USD {num(costPerDay(c))} per harmful day" check="cost_per_day_c118" paperValue={costPerDay(c)} />
      <OutputCard label={single ? 'κ (share inside the window)' : 'κ, policy-year average'} value={pct(kappa)} check="kappa_avg" paperValue={kappa} />
      <OutputCard label={single ? 'G(t*) filed so far' : 'G at year-end'} value={pct(gT)} check="G_yearend" paperValue={gT} />
      <OutputCard label="IBNR" value={usdM(ibnr, 2)} sub="D·λ·E[X]·[κ − G(t*)]" check="ibnr_example" paperValue={ibnr / 1e6} />
      <OutputCard label="M0 reserve (one claim)" value={usdM(m0, 2)} check="m0_reserve" paperValue={m0 / 1e6} />
      <OutputCard label="Break-even attack size vs M0" value={`${num(breakEvenDays(c))} days`} sub="harmful hospital-days" check="breakeven_days" paperValue={breakEvenDays(c)} />
    </div>
    <div class="charts section">
      <Timeline G={cur.G[params.pat]} t={single ? params.t : null} />
      {#if days && stats}<AttackCDF {days} rate={stats.rate} m0={m0Fixed / 1e6} />{:else}<p class="muted" role="status">Loading attack data…</p>{/if}
    </div>
    {#if stats && ro}
      <div class="grid4 section">
        <OutputCard label="Attacks below break-even" value={pct(stats.shareAttacksBelow, 0)} check="attacks_below_breakeven" paperValue={stats.shareAttacksBelow} />
        <OutputCard label="Their share of harmful days" value={pct(stats.shareDaysBelow, 0)} check="days_below_breakeven" paperValue={stats.shareDaysBelow} />
        <OutputCard label="IBNR, median attack" value={usdM(stats.ibnrMedian, 2)} check="ibnr_median_attack" paperValue={stats.ibnrMedian / 1e6} />
        <OutputCard label="IBNR, mean attack" value={usdM(stats.ibnrMean, 2)} check="ibnr_mean_attack" paperValue={stats.ibnrMean / 1e6} />
        <OutputCard label="IBNR share at year-end 1" value={pct(ro.ibnrShareYe1, 0)} check="runoff_ibnr_share_ye1" paperValue={ro.ibnrShareYe1} />
        <OutputCard label="RBNS peak" value={usdM(ro.rbnsPeak, 2)} sub="at year-end {ro.rbnsPeakYe}; IBNR is zero from year-end {ro.ibnrZeroFromYe}" check="runoff_rbns_peak" paperValue={ro.rbnsPeak / 1e6} />
      </div>
      <p class="note">Attack-size and run-off figures use the paper's e = 2% attack list and run-off table; they do not change with e, D or t. Attack-size figures follow c and the pattern.</p>
    {/if}
    <div class="section"><RunOff rows={cur.runoff[params.pat]} /></div>
  {:else}
    <p class="muted section" role="status">Loading the reporting curves…</p>
  {/if}
</section>

<style>
  .inputs { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; align-items: end; }
  .charts { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(520px, 100%), 1fr)); gap: 12px; }
  .btn:disabled { opacity: 0.5; cursor: default; }
</style>
