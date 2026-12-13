<!-- Native range input, Apple-style track and thumb, value read-out on the right. -->
<script lang="ts">
  let { value = $bindable(), min, max, step, label, format }: { value: number; min: number; max: number; step: number; label: string; format: (v: number) => string } = $props();
  const pct = $derived(((value - min) / (max - min)) * 100);
</script>
<label class="sl">
  <span class="top"><span class="lab">{label}</span><span class="val num">{format(value)}</span></span>
  <input type="range" {min} {max} {step} bind:value aria-label={label} aria-valuetext={format(value)} style="--p:{pct}%" />
</label>
<style>
  .sl { display: flex; flex-direction: column; gap: 10px; }
  .top { display: flex; justify-content: space-between; gap: 12px; font-size: 15px; }
  .lab { color: var(--ink-2); } .val { font-weight: 600; }
  input { -webkit-appearance: none; appearance: none; width: 100%; height: 28px; background: transparent; margin: 0; cursor: pointer; }
  input::-webkit-slider-runnable-track { height: 4px; border-radius: 4px; background: linear-gradient(90deg, var(--ink) var(--p), var(--line) var(--p)); }
  input::-moz-range-track { height: 4px; border-radius: 4px; background: var(--line); }
  input::-moz-range-progress { height: 4px; border-radius: 4px; background: var(--ink); }
  input::-webkit-slider-thumb { -webkit-appearance: none; width: 24px; height: 24px; margin-top: -10px; border-radius: 50%; background: #fff;
    box-shadow: 0 0.5px 4px rgba(0,0,0,.12), 0 6px 13px rgba(0,0,0,.12); transition: transform .2s var(--spring); }
  input::-moz-range-thumb { width: 24px; height: 24px; border: 0; border-radius: 50%; background: #fff; box-shadow: 0 0.5px 4px rgba(0,0,0,.12), 0 6px 13px rgba(0,0,0,.12); }
  input:active::-webkit-slider-thumb { transform: scale(1.12); }
</style>
