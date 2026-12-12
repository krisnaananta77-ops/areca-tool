<script lang="ts">
  import type { Snippet } from 'svelte';
  let { summary, children }: { summary: string; children: Snippet } = $props();
</script>

<details><summary>{summary}</summary><div class="body">{@render children()}</div></details>

<style>
  details { border: 1px solid var(--line); border-radius: var(--radius); padding: 0 12px; background: #fff; }
  summary { cursor: pointer; padding: 8px 0; font-size: 0.9rem; color: var(--link); }
  .body { padding: 4px 0 12px; font-size: 0.9rem; }
</style>
