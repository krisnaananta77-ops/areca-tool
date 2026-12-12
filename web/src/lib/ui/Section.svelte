<script lang="ts">
  import type { Snippet } from 'svelte';
  let { kicker, title, sub, children }: { kicker: string; title: string; sub?: string; children: Snippet } = $props();
</script>

<section class="sec">
  <div class="kicker">{kicker}</div>
  <h2>{title}</h2>
  {#if sub}<p class="sub">{sub}</p>{/if}
  <div class="body">{@render children()}</div>
</section>

<style>
  .sec { display: flex; flex-direction: column; gap: 6px; min-width: 0; }
  h2 { font-size: var(--fs-18); line-height: 1.25; }
  .sub { font-size: var(--fs-13); color: var(--ink-2); max-width: 760px; }
  .body { margin-top: 10px; }
  .kicker { font-size: var(--fs-11); }
</style>
