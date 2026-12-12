<!-- Summary mark under a table: ✓ when all values match, otherwise Δ with the count of differing values. -->
<script lang="ts">
  let { ok, label, diff = 0 }: { ok: boolean; label: string; diff?: number } = $props();
</script>
<span class="badge" class:ok>{#if ok}<span class="tick" aria-hidden="true">✓</span> {label}{:else}Δ {diff} {diff === 1 ? 'value differs' : 'values differ'} from the paper{/if}</span>

<style>
  .badge { font-family: var(--font-mono); font-size: var(--fs-11); color: var(--warn); }
  .badge.ok { color: var(--muted); } .tick { color: var(--ok); }
</style>
