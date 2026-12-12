<script lang="ts">
  import PaperBadge from './PaperBadge.svelte';
  let { label, value, sub = '', check = '', paperValue = 0, status = '' }:
    { label: string; value: string; sub?: string; check?: string; paperValue?: number; status?: '' | 'pass' | 'fail' } = $props();
</script>

<div class="card out">
  <div class="label">{label}</div>
  <div class="val" aria-live="polite" class:pass={status === 'pass'} class:fail={status === 'fail'}>{value}</div>
  {#if sub}<div class="sub">{sub}</div>{/if}
  {#if check}<div class="badge-row"><PaperBadge {check} value={paperValue} /></div>{/if}
</div>

<style>
  .out { display: flex; flex-direction: column; gap: 4px; min-height: 108px; }
  .label { font-size: 0.82rem; color: var(--muted); }
  .val { font-size: 1.45rem; font-weight: 600; line-height: 1.2; }
  .val.pass { color: var(--ok-ink); } .val.fail { color: #b3361a; }
  .sub { font-size: 0.8rem; color: var(--muted); }
  .badge-row { margin-top: auto; padding-top: 4px; }
</style>
