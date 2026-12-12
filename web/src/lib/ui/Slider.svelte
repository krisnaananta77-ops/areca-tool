<script lang="ts">
  let { label, min, max, step, value = $bindable(), id, fmt = (v: number) => String(v), withNumber = false, unit = '' }:
    { label: string; min: number; max: number; step: number; value: number; id: string; fmt?: (v: number) => string; withNumber?: boolean; unit?: string } = $props();
  let local = $state(0), timer: ReturnType<typeof setTimeout> | undefined;
  $effect(() => { local = value; });
  function commit(v: number) { local = v; clearTimeout(timer); timer = setTimeout(() => (value = v), 50); }
  function clamp(v: number) { return Math.min(max, Math.max(min, v)); }
</script>

<div class="sl">
  <label for={id}>{label}</label>
  <div class="row">
    <input {id} type="range" {min} {max} {step} value={local} oninput={(e) => commit(+e.currentTarget.value)} />
    {#if withNumber}
      <input class="num" type="number" {min} {max} {step} value={local} aria-label={label + ' (number)'}
        onchange={(e) => { const v = +e.currentTarget.value; if (Number.isFinite(v)) { value = clamp(v); local = value; } }} />
      <span class="u">{unit}</span>
    {:else}
      <output for={id}>{fmt(local)}</output>
    {/if}
  </div>
</div>

<style>
  .sl { display: flex; flex-direction: column; gap: 2px; }
  label { font-size: 0.82rem; color: var(--muted); }
  .row { display: flex; align-items: center; gap: 8px; }
  input[type='range'] { flex: 1; min-width: 0; accent-color: var(--navy); height: 28px; }
  output { min-width: 3.4em; text-align: right; font-weight: 600; font-size: 0.9rem; }
  .num { width: 4.6em; padding: 4px 6px; border: 1px solid var(--line); border-radius: 6px; background: #fff; text-align: right; }
  .u { font-size: 0.8rem; color: var(--muted); }
</style>
