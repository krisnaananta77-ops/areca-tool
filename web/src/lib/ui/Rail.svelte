<script lang="ts">
  import Segmented from './Segmented.svelte';
  import Slider from './Slider.svelte';
  import NumberField from './NumberField.svelte';
  import { params, DEFAULTS, resetParams, E_OPTIONS, C_OPTIONS, COC_OPTIONS } from '../state/params.svelte';
  import { changedList, isChanged } from '../state/changes';
  import { ORDINARY_LOSS } from '../domain';
  const n = $derived(changedList().length);
  const opt = (a: number[], f: (v: number) => string) => a.map((v) => ({ v, t: f(v) }));
  const pc = (v: number) => `${+(v * 100).toFixed(1)}%`;
</script>

{#snippet row(k: 'e' | 'cp' | 'cs' | 'k' | 'th' | 'att' | 'lim' | 'app' | 'coc', paper: string, changed: boolean)}
  <div class="rh">
    <span class="rl"><span class="chg" class:on={changed} aria-hidden="true"></span><span>{@render labelOf(k)}</span></span>
    <span class="paper" class:on={changed}>paper {paper}</span>
  </div>
{/snippet}
{#snippet labelOf(k: string)}
  {#if k === 'e'}Clinical eligibility <i class="sym">e</i>
  {:else if k === 'cp'}Claim multiplier <i class="sym">c</i>, pricing
  {:else if k === 'cs'}Claim multiplier <i class="sym">c</i>, stress
  {:else if k === 'k'}Reinsurer margin <i class="sym">k</i> (× SD)
  {:else if k === 'th'}Expense ratio <i class="sym">θ</i>
  {:else if k === 'att'}Aggregate cover, USD M
  {:else if k === 'app'}Risk appetite, share of ordinary loss
  {:else}Cost of capital{/if}
{/snippet}

<div class="head">
  <h2>Assumptions</h2>
  <button class="link-btn" type="button" aria-label="Reset to paper defaults" onclick={resetParams}>Reset to paper</button>
</div>
<p class="lead">{n === 0 ? "All values are the paper's. Change any to test it." : `${n} ${n === 1 ? 'change' : 'changes'} from the paper.`}</p>

<div class="grp">Exposure</div>
<div class="item">
  {@render row('e', pc(DEFAULTS.e), isChanged('e'))}
  <Segmented id="e" label="Clinical eligibility e" options={opt(E_OPTIONS, pc)} bind:value={params.e} />
  <span class="note">Share of eligible attacks that reach clinical AI.</span>
</div>

<div class="grp">Claims</div>
<div class="item">
  {@render row('cp', String(DEFAULTS.cp), isChanged('cp'))}
  <Segmented id="cp" label="Claim multiplier c for pricing" options={opt(C_OPTIONS, String)} bind:value={params.cp} />
</div>
<div class="item">
  {@render row('cs', String(DEFAULTS.cs), isChanged('cs'))}
  <Segmented id="cs" label="Claim multiplier c for stress tests" options={opt(C_OPTIONS, String)} bind:value={params.cs} />
  <span class="note">Used for capital and reinsurance tests.</span>
</div>

<div class="grp">Reinsurance</div>
<div class="item">
  {@render row('k', DEFAULTS.k.toFixed(2), isChanged('k'))}
  <Slider id="k" label="Reinsurer margin k" min={0} max={0.6} step={0.01} bind:value={params.k} decimals={2} />
</div>
<div class="item">
  <div class="rh">
    <span class="rl"><span class="chg" class:on={isChanged('att') || isChanged('lim')} aria-hidden="true"></span>Aggregate cover, USD M</span>
    <span class="paper" class:on={isChanged('att') || isChanged('lim')}>paper {DEFAULTS.lim} xs {DEFAULTS.att}</span>
  </div>
  <div class="xs"><NumberField id="lim" label="Cover limit" min={0} max={100} step={0.5} width={56} bind:value={params.lim} /> <span>xs</span> <NumberField id="att" label="Cover attachment" min={0} max={40} step={0.5} width={56} bind:value={params.att} /></div>
</div>

<div class="grp">Costs and capital</div>
<div class="item">
  {@render row('th', pc(DEFAULTS.th), isChanged('th'))}
  <Slider id="th" label="Expense ratio theta" min={0.2} max={0.3} step={0.001} bind:value={params.th} scale={100} decimals={1} suffix="%" />
</div>
<div class="item">
  {@render row('app', pc(DEFAULTS.app), isChanged('app'))}
  <Slider id="app" label="Risk appetite" min={0.01} max={0.05} step={0.001} bind:value={params.app} scale={100} decimals={1} suffix="%" />
  <span class="note">= USD {((params.app * ORDINARY_LOSS) / 1e6).toFixed(2)}M net VaR<sub>99</sub> limit</span>
</div>
<div class="item">
  {@render row('coc', pc(DEFAULTS.coc).replace('.0', ''), isChanged('coc'))}
  <Segmented id="coc" label="Cost of capital" options={opt(COC_OPTIONS, (v) => `${v * 100}%`)} bind:value={params.coc} />
</div>

<style>
  .head { display: flex; justify-content: space-between; align-items: center; padding: 18px 20px 4px; }
  h2 { font-size: var(--fs-15); }
  .head .link-btn { color: var(--muted); padding: 8px 0; font-size: var(--fs-12); }
  .lead { padding: 0 20px 8px; font-size: var(--fs-12); color: var(--muted); line-height: 1.45; }
  .grp { padding: 18px 20px 6px; font-size: var(--fs-11); font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
  .item { display: flex; flex-direction: column; gap: 7px; padding: 12px 20px; border-top: 1px solid var(--rule); }
  .rh { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
  .rl { font-size: var(--fs-13); display: inline-flex; gap: 6px; align-items: baseline; }
  .chg { width: 8px; height: 8px; background: transparent; flex: none; align-self: center; } .chg.on { background: var(--warn); }
  .paper { font-family: var(--font-mono); font-size: var(--fs-11); color: var(--muted); text-align: right; flex: none; } .paper.on { color: var(--warn); }
  .xs { display: flex; gap: 8px; align-items: center; font-size: var(--fs-12); color: var(--muted); }
  .note { font-size: var(--fs-11); line-height: 1.4; }
  @media (max-width: 899px) { .head, .lead, .grp, .item { padding-left: 16px; padding-right: 16px; } }
</style>
