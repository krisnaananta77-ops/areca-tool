<!-- A chapter: eyebrow, one big animated figure, one sentence, then a bento grid of tiles. -->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import { reveal } from '../motion';
  let { id, eyebrow, accent, dark = false, figure, line, children }:
    { id: string; eyebrow: string; accent: string; dark?: boolean; figure: Snippet; line: Snippet; children: Snippet } = $props();
</script>
<section {id} class="ch" class:dark aria-labelledby="{id}-h">
  <div class="wrap">
    <header>
      <p class="eb" use:reveal style="--a:{accent}"><span class="dot"></span>{eyebrow}</p>
      <h2 id="{id}-h" class="fig" use:reveal={80}>{@render figure()}</h2>
      <p class="line" use:reveal={160}>{@render line()}</p>
    </header>
    <div class="bento">{@render children()}</div>
  </div>
</section>
<style>
  .ch { padding: 140px 24px 120px; background: var(--bg); color: var(--ink); }
  .wrap { max-width: var(--max); margin: 0 auto; }
  header { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 14px; margin-bottom: 64px; }
  .eb { display: inline-flex; align-items: center; gap: 10px; font-size: 19px; font-weight: 600; color: var(--ink); }
  .dot { width: 10px; height: 10px; border-radius: 50%; background: var(--a); box-shadow: 0 0 0 4px color-mix(in srgb, var(--a) 20%, transparent); }
  .fig { font-size: clamp(56px, 10vw, 128px); font-weight: 700; letter-spacing: -0.045em; line-height: 1; }
  .line { font-size: clamp(19px, 2.2vw, 24px); color: var(--ink-2); max-width: 760px; line-height: 1.35; letter-spacing: -0.015em; }
  .bento { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 20px; }
  @media (max-width: 767px) { .ch { padding: 96px 16px 88px; } header { margin-bottom: 40px; } .bento { gap: 14px; } }
</style>
