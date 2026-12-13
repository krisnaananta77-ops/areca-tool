<!-- Segmented control with a sliding thumb (radiogroup semantics). -->
<script lang="ts" generics="T extends string | number">
  import { untrack } from 'svelte';
  let { options, value = $bindable(), label, size = 'md', onchange }:
    { options: { v: T; t: string }[]; value: T; label: string; size?: 'sm' | 'md'; onchange?: (v: T) => void } = $props();
  let btns: HTMLButtonElement[] = $state([]);
  let box = $state({ x: 0, w: 0, ok: false });
  const idx = $derived(options.findIndex((o) => o.v === value));
  function measure() {
    const b = btns[idx];
    untrack(() => { if (b) box = { x: b.offsetLeft, w: b.offsetWidth, ok: true }; else box = { ...box, ok: false }; });
  }
  $effect(() => { void idx; void options.length; measure(); });
  $effect(() => {
    if (typeof ResizeObserver === 'undefined' || !btns[0]?.parentElement) return;
    const ro = new ResizeObserver(measure); ro.observe(btns[0].parentElement); return () => ro.disconnect();
  });
  function pick(v: T) { value = v; onchange?.(v); }
  function key(e: KeyboardEvent, i: number) {
    const d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    const j = (i + d + options.length) % options.length;
    pick(options[j].v); btns[j]?.focus();
  }
</script>

<div class="seg {size}" role="radiogroup" aria-label={label}>
  <span class="thumb" class:ok={box.ok} style="transform: translateX({box.x}px); width: {box.w}px" aria-hidden="true"></span>
  {#each options as o, i (o.v)}
    <button bind:this={btns[i]} type="button" role="radio" aria-checked={o.v === value} tabindex={o.v === value || (idx < 0 && i === 0) ? 0 : -1}
      class:on={o.v === value} onclick={() => pick(o.v)} onkeydown={(e) => key(e, i)}>{o.t}</button>
  {/each}
</div>

<style>
  .seg { position: relative; display: inline-flex; padding: 3px; border-radius: 999px; background: rgba(118, 118, 128, 0.12); isolation: isolate; }
  .thumb { position: absolute; top: 3px; bottom: 3px; left: 0; border-radius: 999px; background: var(--tile); opacity: 0;
    box-shadow: 0 1px 2px rgba(0,0,0,.08), 0 3px 10px rgba(0,0,0,.08); z-index: -1;
    transition: transform .45s var(--spring), width .45s var(--spring), opacity .2s; }
  .thumb.ok { opacity: 1; }
  :global(.dark) .thumb { background: #636366; box-shadow: none; }
  button { position: relative; border: 0; background: none; padding: 0 14px; min-height: 32px; border-radius: 999px; font-size: 14px; font-weight: 500;
    color: var(--ink-2); white-space: nowrap; transition: color .25s var(--ease); }
  button.on { color: var(--ink); font-weight: 600; }
  button:focus-visible { outline-offset: 0; }
  .sm button { padding: 0 11px; min-height: 28px; font-size: 13px; }
  @media (max-width: 899px) { button { min-height: 40px; padding: 0 16px; } .sm button { min-height: 36px; } }
  @media (prefers-reduced-motion: reduce) { .thumb { transition: none; } }
</style>
