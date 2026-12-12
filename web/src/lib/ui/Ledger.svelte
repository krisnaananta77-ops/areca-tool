<script lang="ts">
  import { num } from '../fmt';
  import PaperBadge from './PaperBadge.svelte';
  import Mark from './Mark.svelte';
  import { allMatch } from '../paper';
  let { rows, total }: { rows: { label: string; v: number; check: string; sym?: string }[]; total: { label: string; v: number; check: string } } = $props();
  const all = $derived(allMatch([...rows, total].map((r) => [r.check, r.v])));
</script>

<div class="ledger">
  <h2>Build-up</h2>
  <ul>
    {#each rows as r}
      <li><span>{r.label}</span><span class="v">{num(r.v)}</span>{#if !all}<span class="m"><PaperBadge check={r.check} value={r.v} /></span>{/if}</li>
    {/each}
    <li class="tot"><span>{total.label}</span><span class="v">{num(total.v)}</span>{#if !all}<span class="m"><PaperBadge check={total.check} value={total.v} /></span>{/if}</li>
  </ul>
  <div class="mk">{#if all}<Mark ok label="Fig 2, all six" />{/if}</div>
</div>

<style>
  .ledger h2 { font-size: var(--fs-15); margin: 0 0 12px; }
  ul { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--rule); }
  li { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 8px; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid var(--rule); font-size: var(--fs-13); }
  .v { font-family: var(--font-mono); font-variant-numeric: tabular-nums; margin-left: auto; }
  .m { flex-basis: 100%; text-align: right; }
  li.tot { border-top: 3px double var(--ink); border-bottom: 0; margin-top: -1px; padding-top: 12px; font-size: var(--fs-15); font-weight: 600; }
  .mk { text-align: right; margin-top: 12px; }
</style>
