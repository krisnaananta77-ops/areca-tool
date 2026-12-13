<!-- SVG chart wrapper: draws on first view (adds .drawn), keeps a screen-reader table. -->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import { onSeen } from '../motion';
  let { w, h, label, headers, rows, children }: { w: number; h: number; label: string; headers: string[]; rows: (string | number)[][]; children: Snippet } = $props();
  let el: SVGSVGElement | undefined = $state();
  let drawn = $state(false);
  $effect(() => { if (el) return onSeen(el, () => (drawn = true), 0.35); });
</script>
<svg bind:this={el} class="chart" class:drawn viewBox="0 0 {w} {h}" role="img" aria-label={label}>{@render children()}</svg>
<table class="sr-only"><caption>{label}</caption><thead><tr>{#each headers as x}<th scope="col">{x}</th>{/each}</tr></thead>
  <tbody>{#each rows as r}<tr>{#each r as c}<td>{c}</td>{/each}</tr>{/each}</tbody></table>
<style>
  .chart { width: 100%; height: auto; display: block; overflow: visible; font-family: var(--font); }
  :global(.chart .tk) { font-size: 12px; fill: var(--c-muted); font-variant-numeric: tabular-nums; }
  :global(.chart .lb) { font-size: 13px; fill: var(--c-text); font-weight: 500; }
  :global(.chart .vl) { font-size: 14px; fill: var(--c-ink); font-weight: 600; font-variant-numeric: tabular-nums; }
  :global(.chart .gl) { stroke: var(--c-grid); stroke-width: 1; }
  :global(.chart .zl) { stroke: var(--c-zero); stroke-width: 1; }
  /* line draw */
  :global(.chart .draw) { stroke-dasharray: 1; stroke-dashoffset: 1; transition: stroke-dashoffset 1.6s var(--ease-out); transition-delay: var(--d, 0ms); }
  :global(.chart.drawn .draw) { stroke-dashoffset: 0; }
  /* fades and grows */
  :global(.chart .fade) { opacity: 0; transition: opacity .8s var(--ease-out); transition-delay: var(--d, 0ms); }
  :global(.chart.drawn .fade) { opacity: 1; }
  :global(.chart .grow) { transform: scaleY(0); transform-box: fill-box; transform-origin: 50% 100%; transition: transform 1s var(--spring); transition-delay: var(--d, 0ms); }
  :global(.chart.drawn .grow) { transform: scaleY(1); }
  @media (prefers-reduced-motion: reduce) { :global(.chart .draw), :global(.chart .fade), :global(.chart .grow) { transition: none; } }
</style>
