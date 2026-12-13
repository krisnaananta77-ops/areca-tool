<script lang="ts">
  import Chapter from '../lib/ui/Chapter.svelte';
  import Tile from '../lib/ui/Tile.svelte';
  import Num from '../lib/ui/Num.svelte';
  import Seg from '../lib/ui/Seg.svelte';
  import Stepper from '../lib/ui/Stepper.svelte';
  import Slider from '../lib/ui/Slider.svelte';
  import Timeline from '../lib/charts/Timeline.svelte';
  import AttackCDF from '../lib/charts/AttackCDF.svelte';
  import RunOff from '../lib/charts/RunOff.svelte';
  import { model } from '../lib/model.svelte';
  import { data } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { usdM, num, pct } from '../lib/fmt';
  const cur = $derived(data.curves);
  const ratio = $derived(model.m0 > 0 ? model.ibnr / model.m0 : 0);
  const fmtM = (v: number) => usdM(v, 2);
</script>

<Chapter id="reserve" eyebrow="Reserve" accent="var(--green)">
  {#snippet figure()}{#if cur}<Num value={model.ibnr} format={fmtM} testid="ibnr" />{:else}<span class="ph">USD …</span>{/if}{/snippet}
  {#snippet line()}
    IBNR {model.single ? `${params.t} months after discovery` : 'at year-end'} for an attack on
    <Stepper bind:value={params.nh} min={1} max={5000} label="Hospitals hit" /> hospitals,
    <Stepper bind:value={params.dd} min={0} max={365} label="Harmful days each" /> harmful days each.
  {/snippet}

  {#if cur}
    <Tile span={7}>
      <p class="eyebrow">Reserve at Discovery</p>
      <h3>We book the reserve the day the attack is found, not when claims arrive.</h3>
      <div class="ctl">
        <Seg size="sm" label="Reporting pattern" options={[{ v: 'Milliman', t: 'Milliman' }, { v: 'Florida', t: 'Florida' }]} bind:value={params.pat} />
        <Seg size="sm" label="Valuation" options={[{ v: 'paper', t: 'At year-end' }, { v: 'single', t: 'Pick a month' }]} bind:value={params.mode} />
      </div>
      <div class="months" class:open={model.single}>
        <div class="mi">
          <Slider label="Months since discovery" min={0} max={60} step={0.5} bind:value={params.t} format={(v) => `${v}`} />
          <Slider label="Months left in the policy year" min={0} max={12} step={0.5} bind:value={params.w} format={(v) => `${v}`} />
        </div>
      </div>
      <Timeline G={cur.G[params.pat]} t={model.single ? params.t : null} />
    </Tile>

    <Tile span={5} delay={120}>
      <p class="eyebrow">Versus one claim per attack</p>
      <p class="big"><Num value={ratio} format={(v) => `${v.toFixed(1)}×`} /></p>
      <p class="sub">{ratio >= 1 ? 'more reserve than booking one claim per attack.' : 'of the one-claim reserve: small attacks need less.'}</p>
      <div class="cmp">
        <div><span class="cl">Reserve at Discovery</span><span class="ct"><span class="cf us" style="width:{Math.min(100, (model.ibnr / Math.max(model.ibnr, model.m0, 1)) * 100)}%"></span></span><b class="num">{usdM(model.ibnr, 2)}</b></div>
        <div><span class="cl">One claim per attack</span><span class="ct"><span class="cf" style="width:{Math.min(100, (model.m0 / Math.max(model.ibnr, model.m0, 1)) * 100)}%"></span></span><b class="num">{usdM(model.m0, 2)}</b></div>
      </div>
      <p class="foot">They agree at <b class="num">{num(model.breakEven)}</b> harmful hospital-days. Bigger attacks need more.</p>
    </Tile>

    <Tile span={7}>
      <p class="eyebrow">Attack sizes</p>
      <h3>Most attacks are small. A few carry the harm.</h3>
      <div class="keys"><span><i style="background:var(--blue)"></i>Share of attacks</span><span><i style="background:var(--orange)"></i>Share of harmful days</span></div>
      {#if data.arrays['attacks'] && model.attack}<AttackCDF days={data.arrays['attacks']} rate={model.attack.rate} m0={model.m0Fixed / 1e6} />{:else}<p class="sub">Loading…</p>{/if}
    </Tile>

    {#if model.runoff}
      <Tile span={5} delay={120}>
        <p class="eyebrow">Run-off</p>
        <h3>IBNR is gone by year {model.runoff.ibnrZeroFromYe}.</h3>
        <p class="sub">{pct(model.runoff.ibnrShareYe1, 0)} of the year's AI cost is still IBNR at the first year-end.</p>
        <div class="keys"><span><i style="background:var(--blue)"></i>IBNR</span><span><i style="background:var(--orange)"></i>Reported, not paid</span></div>
        <RunOff rows={cur.runoff[params.pat]} />
      </Tile>
    {/if}
  {/if}
</Chapter>

<style>
  .ph { color: var(--line); }
  .ctl { display: flex; gap: 10px; flex-wrap: wrap; }
  .months { display: grid; grid-template-rows: 0fr; transition: grid-template-rows .5s var(--ease); }
  .months.open { grid-template-rows: 1fr; }
  .mi { overflow: hidden; display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  .months.open .mi { padding: 4px 0 8px; }
  .keys { display: flex; gap: 18px; flex-wrap: wrap; font-size: 14px; color: var(--ink-2); }
  .keys span { display: inline-flex; align-items: center; gap: 7px; } .keys i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }
  .cmp { display: flex; flex-direction: column; gap: 14px; margin-top: 6px; }
  .cmp > div { display: grid; grid-template-columns: 1fr auto; gap: 6px 12px; font-size: 14px; color: var(--ink-2); }
  .cmp b { grid-row: 1; grid-column: 2; color: var(--ink); }
  .ct { grid-column: 1 / -1; height: 10px; border-radius: 10px; background: var(--hair); overflow: hidden; }
  .cf { display: block; height: 100%; border-radius: 10px; background: var(--grey); transition: width 1s var(--ease-out); } .cf.us { background: var(--green); }
  .foot { font-size: 15px; color: var(--muted); margin-top: auto; }
  :global(.rv:not(.in)) .cf { width: 0 !important; }
  @media (max-width: 599px) { .mi { grid-template-columns: 1fr; } }
</style>
