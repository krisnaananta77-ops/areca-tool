<script lang="ts">
  import Chapter from '../lib/ui/Chapter.svelte';
  import Tile from '../lib/ui/Tile.svelte';
  import Num from '../lib/ui/Num.svelte';
  import Waterfall from '../lib/charts/Waterfall.svelte';
  import { model } from '../lib/model.svelte';
  import { usd, num, pct } from '../lib/fmt';
  const b = $derived(model.b);
  const claimsShare = $derived(b ? (b.kept + b.pcExpected) / b.premium : 0);
  const maxP = $derived(model.models ? Math.max(...model.models.map((m) => m.p)) : 1);
  const names: Record<string, string> = { M0: 'One claim per attack', IND: 'Independent hospitals', M2: 'Shared vendor (ours)' };
</script>

<Chapter id="price" eyebrow="Price" accent="var(--blue)">
  {#snippet figure()}{#if b}<Num value={b.premium} format={usd} testid="premium" />{:else}<span class="ph">USD …</span>{/if}{/snippet}
  {#snippet line()}a year for each hospital that uses clinical AI.{#if b}&nbsp;That is <b class="num">{model.ratio.toFixed(1)}×</b> its expected AI loss.{/if}{/snippet}

  {#if b}
    <Tile span={8}>
      <p class="eyebrow">Where the premium comes from</p>
      <h3>Expected claims are {pct(claimsShare, 0)} of the price.</h3>
      <div class="keys"><span><i style="background:var(--blue)"></i>Claims</span><span><i style="background:var(--orange)"></i>Reinsurance margin</span><span><i style="background:var(--green)"></i>Expenses</span></div>
      <Waterfall {b} gross={model.gross} />
    </Tile>

    <Tile span={4} delay={120}>
      <p class="eyebrow">Ignore the shared vendor</p>
      {#if model.models}
        <p class="big neg"><Num value={-model.underprice * 100} format={(v) => `${v < -0.5 ? '−' : ''}${Math.abs(v).toFixed(0)}%`} /></p>
        <p class="sub">premium if every attack counts as one claim.</p>
        <div class="bars">
          {#each model.models as m, i}
            <div class="br" class:us={m.m === 'M2'}>
              <span class="bn">{names[m.m]}</span>
              <span class="track"><span class="fill" style="width:{(m.p / maxP) * 100}%; transition-delay:{i * 90}ms"></span></span>
              <span class="bv num"><Num value={m.p} format={(v) => num(v)} /></span>
            </div>
          {/each}
        </div>
      {:else}<p class="sub">Loading…</p>{/if}
    </Tile>

    {#if model.models}
      <Tile span={4} delay={0}>
        <p class="big"><Num value={model.models[2].noClaim * 100} format={(v) => `${v.toFixed(0)}%`} /></p>
        <p class="sub">of years bring no AI claim at all.{#if model.models[2].noClaim > 0.3} The cost sits in the rare bad years.{/if}</p>
      </Tile>
      <Tile span={4} delay={100}>
        <p class="big"><Num value={model.tailMultiple} format={(v) => `${v.toFixed(1)}×`} /></p>
        <p class="sub">the 1-in-100 loss that one claim per attack would predict.</p>
      </Tile>
      <Tile span={4} delay={200}>
        <p class="big"><Num value={model.share * 100} format={(v) => `${v.toFixed(2)}%`} /></p>
        <p class="sub">of the same hospitals' ordinary malpractice loss.</p>
      </Tile>
    {/if}
  {/if}
</Chapter>

<style>
  .ph { color: var(--line); }
  .keys { display: flex; gap: 18px; flex-wrap: wrap; font-size: 14px; color: var(--ink-2); }
  .keys span { display: inline-flex; align-items: center; gap: 7px; } .keys i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }
  .neg { color: var(--orange); }
  .bars { display: flex; flex-direction: column; gap: 14px; margin-top: auto; }
  .br { display: grid; grid-template-columns: 1fr auto; gap: 6px 12px; font-size: 14px; color: var(--ink-2); }
  .bn { grid-column: 1; } .bv { grid-column: 2; grid-row: 1; font-weight: 600; color: var(--ink); }
  .track { grid-column: 1 / -1; height: 10px; border-radius: 10px; background: var(--hair); overflow: hidden; }
  .fill { display: block; height: 100%; border-radius: 10px; background: var(--grey); transition: width 1.1s var(--ease-out); }
  .br.us .fill { background: var(--navy); } .br.us .bn { color: var(--ink); font-weight: 600; }
  :global(.rv:not(.in)) .fill { width: 0 !important; }
</style>
