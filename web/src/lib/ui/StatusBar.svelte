<script lang="ts">
  import { changedList } from '../state/changes';
  import { resetParams, params } from '../state/params.svelte';
  import { COMMIT } from '../meta';
  const list = $derived(changedList());
</script>

<div class="bar" role="status">
  {#if params.tab === 'method'}
    <span class="sq" style="background:var(--muted)"></span><span>Method and sources. Values below are the paper's inputs.</span>
  {:else if list.length === 0}
    <span class="sq ok"></span><span>Paper defaults. Every figure on this page matches the paper.</span>
  {:else}
    <span class="sq warn"></span>
    <span>Scenario: {list.map((c) => `${c.label} = ${c.value} (paper ${c.paper})`).join(', ')}. Figures marked Δ differ from the paper.</span>
    <button class="link-btn desk" type="button" onclick={resetParams}>Reset</button>
    <button class="link-btn ph" type="button" aria-label="Reset to paper defaults" onclick={resetParams}>Reset</button>
  {/if}
  <span class="right">100,000 simulated years per scenario · build {COMMIT}</span>
</div>

<style>
  .bar { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; padding: 8px 28px; background: var(--surface); border-bottom: 1px solid var(--rule); font-size: var(--fs-12); color: var(--ink-2); }
  .sq { width: 8px; height: 8px; display: inline-block; flex: none; } .sq.ok { background: var(--ok); } .sq.warn { background: var(--warn); }
  .right { margin-left: auto; font-family: var(--font-mono); color: var(--muted); }
  .ph { display: none; }
  @media (max-width: 899px) { .right { display: none; } .bar { padding: 8px 16px; } .desk { display: none; } .ph { display: inline; min-height: 44px; } }
</style>
