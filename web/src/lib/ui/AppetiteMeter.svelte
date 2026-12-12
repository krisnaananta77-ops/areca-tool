<script lang="ts">
  import { usdM } from '../fmt';
  import PaperBadge from './PaperBadge.svelte';
  let { var99, before, appetite, pass }: { var99: number; before: number; appetite: number; pass: boolean } = $props();
  const max = $derived(Math.ceil(Math.max(25, 1.2 * (before / 1e6)) / 5) * 5);
  const pos = (v: number) => `${Math.min(100, (v / 1e6 / max) * 100)}%`;
  const diff = $derived(Math.abs(var99 - appetite));
</script>

<div class="out meter">
  <div class="head">
    <h2>Net VaR<sub>99</sub> against the appetite</h2>
    <span class="label sr-only">Net VaR₉₉ vs risk appetite</span>
    <div class="state"><span class="val" class:pass class:fail={!pass}>{(var99 / 1e6).toFixed(1)}</span> <span class="muted">/ {(appetite / 1e6).toFixed(2)} USD M</span> · <span class="verdict" class:pass class:fail={!pass}>{pass ? `within appetite, ${usdM(diff, 1).replace('USD ', '')} headroom` : `over appetite by ${usdM(diff, 1).replace('USD ', '')}`}</span> <PaperBadge check="table3_5xs17_var99" value={var99 / 1e6} /></div>
  </div>
  <div class="bar" role="img" aria-label="Net VaR99 {(var99 / 1e6).toFixed(1)} million against an appetite of {(appetite / 1e6).toFixed(2)} million; before cover {(before / 1e6).toFixed(1)} million">
    <div class="fill" style="width:{pos(var99)}"></div>
    <div class="tick warn" style="left:{pos(appetite)}"></div>
    <div class="tick before" style="left:{pos(before)}"></div>
  </div>
  <div class="scale">
    <span style="left:0">0</span>
    <span class="a" style="left:{pos(appetite)}">appetite {(appetite / 1e6).toFixed(2)}</span>
    <span class="b" style="left:{pos(before)}">before cover {(before / 1e6).toFixed(1)}</span>
    <span class="mx" style="right:0">{max}</span>
  </div>
</div>

<style>
  .meter { background: var(--surface); border: 1px solid var(--rule); padding: 16px 20px; }
  .head { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 8px 16px; margin-bottom: 12px; }
  h2 { font-size: var(--fs-13); }
  .state { font-family: var(--font-mono); font-size: var(--fs-13); }
  .state .val { font-weight: 600; font-size: inherit; }
  .val.pass, .verdict.pass { color: var(--ok); } .val.fail, .verdict.fail { color: var(--warn); }
  .bar { position: relative; height: 10px; background: var(--bg); }
  .fill { position: absolute; inset: 0 auto 0 0; background: var(--ink); }
  .tick { position: absolute; top: -4px; bottom: -4px; width: 2px; margin-left: -1px; }
  .tick.warn { background: var(--warn); } .tick.before { background: var(--orange); }
  .scale { position: relative; height: 18px; margin-top: 8px; font-family: var(--font-mono); font-size: var(--fs-11); color: var(--muted); }
  .scale span { position: absolute; white-space: nowrap; }
  .scale .a { color: var(--warn); transform: translateX(-100%); padding-right: 6px; }
  .scale .b { color: var(--ink-2); padding-left: 6px; }
  @media (max-width: 899px) { .meter { padding: 16px; } .scale { height: auto; display: flex; flex-wrap: wrap; gap: 4px 16px; } .scale span { position: static; transform: none !important; padding: 0 !important; } .scale .mx { display: none; } }
</style>
