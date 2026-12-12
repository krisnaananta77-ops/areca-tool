<script lang="ts">
  /** Native range input underneath (styled), plus a number box. value is in model units; scale/decimals/suffix control the box. */
  let { label, min, max, step, value = $bindable(), id, scale = 1, decimals = 2, suffix = '' }:
    { label: string; min: number; max: number; step: number; value: number; id: string; scale?: number; decimals?: number; suffix?: string } = $props();
  let local = $state(0), box = $state(''), timer: ReturnType<typeof setTimeout> | undefined;
  $effect(() => { local = value; box = (value * scale).toFixed(decimals) + suffix; });
  function commit(v: number) { local = v; box = (v * scale).toFixed(decimals) + suffix; clearTimeout(timer); timer = setTimeout(() => (value = v), 50); }
  function fromBox(e: Event) {
    const t = (e.currentTarget as HTMLInputElement).value.replace(/[^0-9.\-]/g, '');
    const v = parseFloat(t) / scale;
    if (Number.isFinite(v)) { value = Math.round(Math.min(max, Math.max(min, v)) / step) * step; value = +value.toFixed(6); }
    box = (value * scale).toFixed(decimals) + suffix;
  }
  const pctFill = $derived(((local - min) / (max - min)) * 100);
</script>

<div class="sl">
  <input {id} class="range" type="range" {min} {max} {step} value={local} aria-label={label} style="--fill:{pctFill}%" oninput={(e) => commit(+e.currentTarget.value)} />
  <input class="box" type="text" inputmode="decimal" value={box} aria-label={label + ' (value)'} onchange={fromBox} />
</div>

<style>
  .sl { display: flex; align-items: center; gap: 12px; }
  .range { flex: 1; min-width: 0; -webkit-appearance: none; appearance: none; height: 28px; background: transparent; margin: 0; cursor: pointer; }
  .range::-webkit-slider-runnable-track { height: 2px; background: linear-gradient(to right, var(--ink) var(--fill), var(--rule-2) var(--fill)); }
  .range::-moz-range-track { height: 2px; background: var(--rule-2); }
  .range::-moz-range-progress { height: 2px; background: var(--ink); }
  .range::-webkit-slider-thumb { -webkit-appearance: none; width: 12px; height: 14px; margin-top: -6px; background: #fff; border: 1.5px solid var(--ink); border-radius: 0; box-sizing: border-box; }
  .range::-moz-range-thumb { width: 12px; height: 14px; background: #fff; border: 1.5px solid var(--ink); border-radius: 0; box-sizing: border-box; }
  .box { width: 64px; font-family: var(--font-mono); font-size: var(--fs-12); text-align: right; padding: 5px 6px; border: 1px solid var(--rule-2); border-radius: var(--r); background: var(--surface); }
  @media (max-width: 899px) { .box { min-height: 44px; width: 76px; } .range { height: 44px; } }
</style>
