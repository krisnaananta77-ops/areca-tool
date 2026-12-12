<script lang="ts">
  let { label, value = $bindable(), min, max, step = 1, id, width = 84 }: { label: string; value: number; min: number; max: number; step?: number; id: string; width?: number } = $props();
</script>

<input {id} class="nf" type="number" {min} {max} {step} {value} aria-label={label} style="width:{width}px"
  onchange={(e) => { const v = +e.currentTarget.value; if (Number.isFinite(v)) { value = Math.min(max, Math.max(min, v)); e.currentTarget.value = String(value); } }} />

<style>
  .nf { color: var(--ink); font-family: var(--font-mono); font-size: var(--fs-12); text-align: right; padding: 5px 6px; border: 1px solid var(--rule-2); border-radius: var(--r); background: var(--surface); min-height: 32px; }
  @media (max-width: 899px) { .nf { min-height: 44px; } }
</style>
