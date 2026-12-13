<!-- Inline number with minus / plus, sized to sit inside a sentence. -->
<script lang="ts">
  let { value = $bindable(), min, max, step = 1, label }: { value: number; min: number; max: number; step?: number; label: string } = $props();
  let text = $state('');
  $effect(() => { text = String(value); });
  const clamp = (v: number) => Math.min(max, Math.max(min, v));
  function commit() { const v = Number(text); if (Number.isFinite(v)) value = clamp(Math.round(v / step) * step); text = String(value); }
</script>
<span class="st">
  <button type="button" aria-label="Decrease {label}" disabled={value <= min} onclick={() => (value = clamp(value - step))}>−</button>
  <input inputmode="numeric" aria-label={label} bind:value={text} onblur={commit} onkeydown={(e) => e.key === 'Enter' && commit()} style="width:{Math.max(2, text.length) + 0.6}ch" />
  <button type="button" aria-label="Increase {label}" disabled={value >= max} onclick={() => (value = clamp(value + step))}>+</button>
</span>
<style>
  .st { display: inline-flex; align-items: center; gap: 2px; padding: 2px; border-radius: 999px; background: rgba(118,118,128,.12); vertical-align: baseline; }
  input { border: 0; background: transparent; text-align: center; font-weight: 600; font-variant-numeric: tabular-nums; padding: 0; min-width: 2ch; }
  input:focus { outline: none; }
  .st:focus-within { box-shadow: 0 0 0 2px var(--link); }
  button { width: 1.6em; height: 1.6em; border: 0; border-radius: 50%; background: var(--tile); color: var(--ink); font-size: 0.7em; line-height: 1;
    display: inline-flex; align-items: center; justify-content: center; transition: transform .2s var(--spring), opacity .2s; box-shadow: 0 1px 3px rgba(0,0,0,.08); }
  button:active { transform: scale(.88); } button:disabled { opacity: .35; cursor: default; }
</style>
