<!-- PaperMark: tiny mono mark. ✓ when the value matches the paper, Δ when it differs. No pill, no background. -->
<script lang="ts">
  import { paperCheck } from '../paper';
  let { check, value }: { check: string; value: number } = $props();
  const r = $derived(paperCheck(check, value));
  const paperText = $derived(Number.isInteger(r.paper) ? r.paper.toLocaleString('en-US') : String(r.paper));
</script>

{#if r.found}
  <span class="badge" class:ok={r.ok} title={r.ok ? `Matches the paper value ${r.paper} (${r.where})` : `Paper value: ${r.paper} (${r.where})`}>
    {#if r.ok}<span class="tick" aria-hidden="true">✓</span> {r.short}<span class="sr-only"> matches the paper</span>{:else}Δ paper {paperText}<span class="sr-only"> differs from the paper</span>{/if}
  </span>
{/if}

<style>
  .badge { font-family: var(--font-mono); font-size: var(--fs-11); color: var(--warn); white-space: nowrap; }
  .badge.ok { color: var(--muted); }
  .tick { color: var(--ok); }
</style>
