<script lang="ts">
  let { label, options, value = $bindable(), id }: { label: string; options: { v: number | string; t: string }[]; value: number | string; id: string } = $props();
</script>

<div class="seg-wrap">
  <div class="lab" id={id + '-l'}>{label}</div>
  <div class="seg" role="radiogroup" aria-labelledby={id + '-l'}>
    {#each options as o}
      <button type="button" role="radio" aria-checked={value === o.v} class:on={value === o.v} onclick={() => (value = o.v)}>{o.t}</button>
    {/each}
  </div>
</div>

<style>
  .seg-wrap { display: flex; flex-direction: column; gap: 4px; }
  .lab { font-size: 0.82rem; color: var(--muted); }
  .seg { display: flex; border: 1px solid var(--line); border-radius: var(--radius); overflow: hidden; background: #fff; }
  button { flex: 1; border: 0; background: transparent; padding: 7px 8px; cursor: pointer; min-height: 36px; transition: background-color 150ms var(--ease), color 150ms var(--ease); }
  button + button { border-left: 1px solid var(--line); }
  button:hover:not(.on) { background: var(--chg-bg); }
  button.on { background: var(--navy); color: #fff; }
  button:focus-visible { outline-offset: -2px; }
</style>
