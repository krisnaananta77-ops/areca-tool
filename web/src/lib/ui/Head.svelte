<script lang="ts">
  let { kicker, headline, lede }: { kicker: string; headline: string; lede?: string } = $props();
</script>

<header class="head">
  <div class="kicker">{kicker}</div>
  <h1>{headline}</h1>
  {#if lede}<p class="lede">{lede}</p>{/if}
</header>

<style>
  .head { display: flex; flex-direction: column; gap: 12px; }
  h1 { font-size: var(--fs-30); line-height: 1.2; font-weight: 600; letter-spacing: -0.012em; max-width: 820px; text-wrap: balance; }
  .lede { font-size: var(--fs-15); line-height: 1.55; color: var(--ink-2); max-width: 720px; }
  @media (max-width: 899px) { h1 { font-size: 1.375rem; } .lede { font-size: var(--fs-14); } }
</style>
