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
      class:on={value === t.id} onclick={() => (value = t.id)} onkeydown={(e) => key(e, i)}>{t.t}</button>
  {/each}
</div>

<style>
  .tabs { display: flex; gap: 4px; border-bottom: 1px solid var(--line); overflow-x: auto; }
  button { border: 0; background: transparent; padding: 10px 14px; cursor: pointer; border-bottom: 2px solid transparent; white-space: nowrap; color: var(--muted); transition: color 150ms var(--ease); }
  button:hover { color: var(--ink); }
  button.on { color: var(--ink); border-bottom-color: var(--navy); font-weight: 600; }
</style>
