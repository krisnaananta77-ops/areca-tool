<script lang="ts">
  let { label, value = $bindable(), min, max, step = 1, id, hint = '' }: { label: string; value: number; min: number; max: number; step?: number; id: string; hint?: string } = $props();
</script>

<div class="nf">
  <label for={id}>{label}</label>
  <input {id} type="number" {min} {max} {step} {value}
    onchange={(e) => { const v = +e.currentTarget.value; if (Number.isFinite(v)) { value = Math.min(max, Math.max(min, v)); e.currentTarget.value = String(value); } }} />
  {#if hint}<span class="note">{hint}</span>{/if}
</div>

<style>
  .nf { display: flex; flex-direction: column; gap: 2px; }
  label { font-size: 0.82rem; color: var(--muted); }
  input { padding: 7px 8px; border: 1px solid var(--line); border-radius: var(--radius); background: #fff; min-height: 36px; width: 100%; }
</style>
