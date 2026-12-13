<script lang="ts">
  import Chapter from '../lib/ui/Chapter.svelte';
  import Tile from '../lib/ui/Tile.svelte';
  import Num from '../lib/ui/Num.svelte';
  import ReturnPeriod from '../lib/charts/ReturnPeriod.svelte';
  import { model } from '../lib/model.svelte';
  import { data } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { usdM, num, pct } from '../lib/fmt';
  const c = $derived(model.cover), n = $derived(model.none);
  const app = $derived(model.appetite);
  const scaleMax = $derived(n ? Math.ceil(Math.max(25e6, n.var99 * 1.2, app * 1.2) / 5e6) * 5e6 : 25e6);
  const at = (v: number) => `${Math.min(100, (v / scaleMax) * 100)}%`;
  const fmt1 = (v: number) => usdM(v, 1);
  const coverName = $derived(params.lim === 0 ? 'no aggregate cover' : `the USD ${params.lim}M xs ${params.att}M cover`);
  let series = $state<S[] | null>(null);
  type S = { name: string; color: string; width: number; sorted: ArrayLike<number>; strong?: boolean };
  const seriesNow = $derived<S[] | null>(data.arrays[model.idS.M0] && data.arrays[model.idS.IND] && model.Rs && c ? [
    { name: 'One claim per attack', color: 'var(--grey)', width: 2, sorted: data.arrays[model.idS.M0] },
    { name: 'Independent', color: 'var(--slate)', width: 2, sorted: data.arrays[model.idS.IND] },
    { name: 'Shared vendor', color: 'var(--orange)', width: 3, sorted: model.Rs },
    { name: 'After cover', color: 'var(--c-net)', width: 3.5, sorted: c.net, strong: true },
  ] : null);
  $effect(() => { if (seriesNow) series = seriesNow; });
  function pick(att: number, lim: number) { params.att = att; params.lim = lim; }
</script>

<Chapter id="reinsure" eyebrow="Reinsure" accent="var(--orange)" dark>
  {#snippet figure()}{#if c}<Num value={c.var99} format={fmt1} testid="var99" />{:else}<span class="ph">USD …</span>{/if}{/snippet}
  {#snippet line()}
    1-in-100 year loss with {coverName}.
    {#if c}<span class="verdict" class:fail={!model.passes} data-testid="verdict">{model.passes ? 'Within' : 'Over'} the {usdM(app, 2)} risk appetite</span>{/if}
  {/snippet}

  {#if c && n}
    <Tile span={12}>
      <p class="eyebrow">Against the risk appetite</p>
      <div class="gauge" role="img" aria-label="1-in-100 loss {usdM(c.var99, 1)} after cover, {usdM(n.var99, 1)} before cover, appetite {usdM(app, 2)}.">
        <span class="before" style="width:{at(n.var99)}"></span>
        <span class="after" class:fail={!model.passes} style="width:{at(c.var99)}"></span>
        <span class="lim" style="left:{at(app)}"><span class="lt">Appetite {usdM(app, 1)}</span></span>
      </div>
      <div class="gl"><span>Before cover <b class="num">{usdM(n.var99, 1)}</b></span><span>After cover <b class="num">{usdM(c.var99, 1)}</b></span>
        <span>{model.passes ? 'Headroom' : 'Shortfall'} <b class="num">{usdM(Math.abs(app - c.var99), 1)}</b></span></div>
    </Tile>

    <Tile span={8}>
      <p class="eyebrow">The tail</p>
      <h3>The cover trims the bad years, where the shared vendor breaks the appetite.</h3>
      {#if series}<ReturnPeriod {series} appetiteM={app / 1e6} />{:else}<p class="sub">Loading…</p>{/if}
    </Tile>

    <Tile span={4} delay={120}>
      <p class="eyebrow">Choose a cover</p>
      <div class="opts" role="radiogroup" aria-label="Aggregate cover options">
        {#each model.options ?? [] as o}
          {@const on = (o.lim === 0 && params.lim === 0) || (o.lim === params.lim && o.att === params.att)}
          {@const ok = o.s.var99 <= app}
          <button type="button" role="radio" aria-checked={on} class:on onclick={() => pick(o.att, o.lim)}>
            <span class="on1"><span class="ol">{o.label}</span><span class="ov num">{usdM(o.s.var99, 1)}</span></span>
            <span class="on2"><span>{o.lim ? `margin ${usdM(o.s.margin, 2)} a year` : 'no cost'}</span><span class="pf" class:bad={!ok}>{ok ? 'within' : 'over'}</span></span>
          </button>
        {/each}
      </div>
      {#if params.e === 0.25}<p class="foot">At 25% eligibility the paper's cheapest passing cover is USD 100M xs 17.5M.</p>{/if}
    </Tile>

    <Tile span={4}>
      <p class="big"><Num value={c.price} format={(v) => usdM(v, 2)} /></p>
      <p class="sub">a year for the cover, of which {usdM(c.margin, 2)} is the reinsurer's margin.</p>
    </Tile>
    <Tile span={4} delay={100}>
      <p class="big">{#if c.paysOneIn > 1e6}Never{:else}1 in <Num value={c.paysOneIn} format={(v) => num(v)} />{/if}</p>
      <p class="sub">years the cover pays out.</p>
    </Tile>
    <Tile span={4} delay={200}>
      <p class="big"><Num value={model.freed} format={fmt1} /></p>
      <p class="sub">of capital freed, worth {usdM(model.worth, 2)} a year at {pct(params.coc, 0)}.</p>
    </Tile>
  {/if}
</Chapter>

<style>
  .ph { color: var(--line); }
  .verdict { display: inline-flex; align-items: center; gap: 8px; margin-left: 6px; padding: 4px 14px; border-radius: 999px; font-size: 0.8em; font-weight: 600;
    background: rgba(48, 209, 88, .16); color: #30d158; transition: background .4s var(--ease), color .4s var(--ease); white-space: nowrap; }
  .verdict.fail { background: rgba(255, 159, 10, .16); color: #ff9f0a; }
  .gauge { position: relative; height: 56px; border-radius: 16px; background: #2c2c2e; overflow: visible; margin: 18px 0 6px; }
  .before, .after { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 16px; transition: width 1.1s var(--ease-out); }
  .before { background: repeating-linear-gradient(135deg, rgba(235,104,52,.45) 0 6px, rgba(235,104,52,.25) 6px 12px); }
  .after { background: linear-gradient(90deg, #2a78d6, #4c9bff); box-shadow: 0 0 24px rgba(76,155,255,.35); }
  .after.fail { background: linear-gradient(90deg, #eb6834, #ff9f0a); box-shadow: 0 0 24px rgba(255,159,10,.35); }
  .lim { position: absolute; top: -10px; bottom: -10px; width: 3px; border-radius: 3px; background: #fff; transform: translateX(-50%); transition: left 1.1s var(--ease-out); }
  .lt { position: absolute; bottom: calc(100% + 6px); left: 50%; transform: translateX(-50%); font-size: 13px; font-weight: 600; white-space: nowrap; }
  :global(.rv:not(.in)) .before, :global(.rv:not(.in)) .after { width: 0 !important; }
  .gl { display: flex; gap: 28px; flex-wrap: wrap; font-size: 15px; color: var(--muted); }
  .gl b { color: var(--ink); margin-left: 6px; }
  .opts { display: flex; flex-direction: column; gap: 8px; }
  .opts button { display: flex; flex-direction: column; gap: 4px; text-align: left; border: 1px solid transparent; background: #2c2c2e; border-radius: 16px; padding: 14px 16px;
    transition: background .3s var(--ease), border-color .3s var(--ease), transform .2s var(--spring); }
  .opts button:hover { background: #3a3a3c; } .opts button:active { transform: scale(.98); }
  .opts button.on { border-color: #4c9bff; background: rgba(76,155,255,.14); }
  .on1, .on2 { display: flex; justify-content: space-between; gap: 10px; }
  .ol { font-weight: 600; } .ov { font-weight: 600; }
  .on2 { font-size: 13px; color: var(--muted); }
  .pf { color: #30d158; font-weight: 600; } .pf.bad { color: #ff9f0a; }
  .foot { font-size: 14px; color: var(--muted); }
</style>
