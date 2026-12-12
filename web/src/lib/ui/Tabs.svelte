<script lang="ts">
  import type { TabId } from '../state/params.svelte';
  let { tabs, value = $bindable() }: { tabs: { id: TabId; t: string }[]; value: TabId } = $props();
  function key(e: KeyboardEvent, i: number) {
    const n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : -1;
    if (n < 0) return;
    const t = tabs[(n + tabs.length) % tabs.length]; value = t.id; e.preventDefault();
    document.getElementById('tab-' + t.id)?.focus();
  }
</script>

<div class="tabs" role="tablist" aria-label="Sections">
  {#each tabs as t, i}
    <button role="tab" id={'tab-' + t.id} aria-selected={value === t.id} aria-controls={'panel-' + t.id} tabindex={value === t.id ? 0 : -1}
      class:on={value === t.id} onclick={() => (value = t.id)} onkeydown={(e) => key(e, i)}><span class="n" aria-hidden="true">0{i + 1}</span>{t.t}</button>
  {/each}
</div>

<style>
  .tabs { display: flex; gap: 28px; overflow-x: auto; scroll-snap-type: x proximity; scrollbar-width: none; }
  .tabs::-webkit-scrollbar { display: none; }
  button { display: inline-flex; gap: 8px; align-items: baseline; border: 0; background: transparent; padding: 16px 0 14px; cursor: pointer; border-bottom: 2px solid transparent; white-space: nowrap; color: var(--muted); font-size: var(--fs-14); scroll-snap-align: start; transition: color var(--t-fast) var(--ease); }
  button:hover { color: var(--ink); }
  button.on { color: var(--ink); border-bottom-color: var(--ink); font-weight: 600; }
  .n { font-family: var(--font-mono); font-size: var(--fs-11); color: var(--muted); }
  @media (max-width: 899px) { .tabs { gap: 20px; } .n { display: none; } button { padding: 12px 0 10px; min-height: 44px; } }
</style>
