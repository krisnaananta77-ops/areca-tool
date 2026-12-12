<script lang="ts">
  import type { Snippet } from 'svelte';
  let { title, desc, headers, rows, children, legend }: { title: string; desc: string; headers: string[]; rows: (string | number)[][]; children: Snippet; legend?: Snippet } = $props();
  let asTable = $state(false);
</script>

<figure class="card fig">
  <figcaption><h3>{title}</h3><button class="btn" type="button" aria-pressed={asTable} onclick={() => (asTable = !asTable)}>{asTable ? 'Show chart' : 'Show as table'}</button></figcaption>
  {#if legend && !asTable}<div class="legend">{@render legend()}</div>{/if}
  {#if asTable}
    <div class="tw"><table><thead><tr>{#each headers as h}<th scope="col">{h}</th>{/each}</tr></thead>
      <tbody>{#each rows as r}<tr>{#each r as c}<td>{c}</td>{/each}</tr>{/each}</tbody></table></div>
  {:else}
    <svg role="img" aria-label={title} viewBox="0 0 640 300" preserveAspectRatio="xMidYMid meet"><title>{title}</title><desc>{desc}</desc>{@render children()}</svg>
  {/if}
</figure>

<style>
  .fig { margin: 0; background: #fff; }
  figcaption { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
  figcaption .btn { padding: 4px 10px; font-size: 0.8rem; }
  svg { width: 100%; height: auto; display: block; font-family: var(--font); font-size: 11px; }
  .legend { display: flex; gap: 14px; flex-wrap: wrap; font-size: 0.8rem; margin-bottom: 4px; }
  .tw { max-height: 320px; overflow: auto; }
</style>
