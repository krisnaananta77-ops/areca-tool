<script lang="ts">
  import type { Snippet } from 'svelte';
  import { reveal } from '../motion';
  let { span = 4, delay = 0, tone = '', children }: { span?: 4 | 5 | 6 | 7 | 8 | 12; delay?: number; tone?: string; children: Snippet } = $props();
</script>
<article class="tile s{span} {tone}" use:reveal={delay}>{@render children()}</article>
<style>
  .tile { background: var(--tile); border-radius: var(--r-tile); padding: 32px; min-width: 0; display: flex; flex-direction: column; gap: 16px;
    box-shadow: var(--shadow); position: relative; overflow: hidden; }
  .tile.rv.in { transition: opacity .9s var(--ease-out), transform .9s var(--ease-out), filter .9s var(--ease-out), box-shadow .35s var(--ease); transition-delay: var(--d, 0ms), var(--d, 0ms), var(--d, 0ms), 0ms; }
  .s4 { grid-column: span 4; } .s5 { grid-column: span 5; } .s6 { grid-column: span 6; } .s7 { grid-column: span 7; } .s8 { grid-column: span 8; } .s12 { grid-column: span 12; }
  @media (max-width: 1099px) { .s4, .s5 { grid-column: span 6; } .s7, .s8 { grid-column: span 12; } }
  @media (max-width: 767px) { .tile { grid-column: span 12; padding: 24px; border-radius: 24px; } }
  :global(.tile .eyebrow) { font-size: 14px; font-weight: 600; color: var(--muted); letter-spacing: -0.005em; }
  :global(.tile h3) { font-size: 24px; line-height: 1.17; letter-spacing: -0.022em; }
  :global(.tile .big) { font-size: clamp(40px, 5vw, 56px); font-weight: 700; letter-spacing: -0.035em; line-height: 1.02; }
  :global(.tile .sub) { font-size: 17px; color: var(--ink-2); line-height: 1.4; }
</style>
