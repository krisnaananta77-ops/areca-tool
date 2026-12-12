<script lang="ts">
  let { label, options, value = $bindable(), id }: { label: string; options: { v: number | string; t: string }[]; value: number | string; id: string } = $props();
</script>

<div class="seg" role="radiogroup" aria-label={label} {id}>
  {#each options as o}
    <button type="button" role="radio" aria-checked={value === o.v} class:on={value === o.v} onclick={() => (value = o.v)}>{o.t}</button>
  {/each}
</div>

<style>
  .seg { display: inline-flex; align-self: flex-start; border: 1px solid var(--rule-2); border-radius: var(--r); overflow: hidden; background: var(--surface); }
  button { border: 0; background: var(--surface); color: var(--ink-2); font-family: var(--font-mono); font-size: var(--fs-12); padding: 6px 10px; min-height: 32px; cursor: pointer; transition: background-color var(--t-fast) var(--ease), color var(--t-fast) var(--ease); }
  button + button { border-left: 1px solid var(--rule-2); }
  button:hover:not(.on) { background: var(--bg); }
  button.on { background: var(--ink); color: #fff; font-weight: 500; }
  button:focus-visible { outline-offset: -2px; }
  @media (max-width: 899px) { button { min-height: 44px; padding: 8px 14px; } }
</style>
