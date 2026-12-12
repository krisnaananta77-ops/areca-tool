<!-- Figure: kicker, statement title, legend, chart, caption row with units and "Show as table". -->
<script lang="ts">
  import type { Snippet } from 'svelte';
  let { kicker, title, desc, caption, headers, rows, children, legend, w = 640, h = 300 }:
    { kicker: string; title: string; desc: string; caption: string; headers: string[]; rows: (string | number)[][]; children: Snippet; legend?: Snippet; w?: number; h?: number } = $props();
  let asTable = $state(false);
</script>

<figure class="fig">
  <div class="kicker">{kicker}</div>
  <h3>{title}</h3>
  {#if legend}<div class="legend">{@render legend()}</div>{/if}
  {#if asTable}
    <div class="table-scroll"><table class="tl"><thead><tr>{#each headers as hd}<th scope="col">{hd}</th>{/each}</tr></thead>
      <tbody>{#each rows as r}<tr>{#each r as c}<td>{c}</td>{/each}</tr>{/each}</tbody></table></div>
  {:else}
    <svg role="img" aria-label={desc} viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet"><title>{title}</title>{@render children()}</svg>
  {/if}
  <div class="cap"><span>{caption}</span><button class="link-btn" type="button" aria-pressed={asTable} onclick={() => (asTable = !asTable)}>{asTable ? 'Show chart' : 'Show as table'}</button></div>
</figure>

<style>
  .fig { margin: 0; min-width: 0; }
  h3 { font-size: var(--fs-15); line-height: 1.3; margin: 4px 0 8px; }
  .kicker { font-size: var(--fs-11); }
  svg { width: 100%; height: auto; display: block; font-family: var(--font-sans); font-size: 11px; }
  .legend { display: flex; gap: 16px; flex-wrap: wrap; font-size: var(--fs-12); margin-bottom: 8px; color: var(--ink-2); }
  .legend :global(i) { display: inline-block; width: 8px; height: 8px; margin-right: 6px; }
  .legend :global(u) { display: inline-block; width: 16px; height: 2px; margin-right: 6px; vertical-align: middle; text-decoration: none; }
  .cap { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-top: 12px; font-size: var(--fs-12); color: var(--muted); }
  .cap .link-btn { flex: none; min-height: 24px; }
  @media (max-width: 899px) { .cap .link-btn { min-height: 44px; } }
  .table-scroll { max-height: 320px; overflow: auto; }
  :global(.tk) { font-family: var(--font-mono); font-size: 11px; fill: var(--muted); }
  :global(.an) { font-family: var(--font-sans); font-size: 11px; fill: var(--ink); }
  :global(.an2) { font-family: var(--font-sans); font-size: 11px; fill: var(--ink-2); }
  :global(.vl) { font-family: var(--font-mono); font-size: 12px; fill: var(--ink); }
  :global(.gl) { stroke: var(--rule); stroke-width: 1; }
  :global(.zl) { stroke: var(--ink); stroke-width: 1; }
</style>
