<script lang="ts">
  import { data } from '../data/store.svelte';
  let { check, value }: { check: string; value: number } = $props();
  const item = $derived(data.golden?.checks.find((c) => c.id === check) ?? data.golden?.task9_checks.find((c) => c.id === check));
  const same = $derived(item !== undefined && Math.abs(value - item.paper) <= item.tol);
</script>

{#if item}
  <span class="badge" class:ok={same} title={same ? `Matches the paper value ${item.paper} (${item.where})` : `Paper value: ${item.paper} (${item.where})`}>
    {same ? `= paper (${item.where.split(';')[0]})` : 'changed'}
  </span>
{/if}

<style>
  .badge { display: inline-block; white-space: nowrap; font-size: 0.72rem; line-height: 1.4; padding: 1px 8px; border-radius: 999px; background: var(--chg-bg); color: #4a4f57; }
  .badge.ok { background: var(--ok-bg); color: var(--ok-ink); }
</style>
