<script lang="ts">
  import type { Snippet } from 'svelte';
  let { summary, children }: { summary: string; children: Snippet } = $props();
</script>

<details><summary>{summary}</summary><div class="body">{@render children()}</div></details>

<style>
  details { border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); }
  summary { cursor: pointer; padding: 12px 0; font-size: var(--fs-13); font-weight: 500; list-style: none; display: flex; gap: 8px; }
  summary::-webkit-details-marker { display: none; }
  summary::before { content: '▸'; font-size: 11px; line-height: 20px; }
  details[open] > summary::before { content: '▾'; }
  .body { padding: 4px 0 20px; font-size: var(--fs-13); color: var(--ink-2); }
</style>
