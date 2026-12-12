<script lang="ts">
  import PaperBadge from './PaperBadge.svelte';
  export interface Cell { label: string; value: string; sub?: string; check?: string; pv?: number; status?: '' | 'pass' | 'fail'; primary?: boolean; short?: string; mark?: { ok: boolean; text: string } }
  let { cells, equal = false }: { cells: Cell[]; equal?: boolean } = $props();
</script>

<div class="strip" class:equal role="group" aria-label="Key figures">
  {#each cells as c}
    <div class="out cell" class:primary={c.primary}>
      <div class="label">{#if c.short}<span class="lg">{c.label}</span><span class="sh">{c.short}</span>{:else}{c.label}{/if}</div>
      <div class="val" aria-live="polite" class:pass={c.status === 'pass'} class:fail={c.status === 'fail'}>{c.value}</div>
      <div class="foot">
        <span class="sub">{c.sub ?? ''}</span>
        {#if c.check}<PaperBadge check={c.check} value={c.pv ?? 0} />{:else if c.mark}<span class="badge" class:ok={c.mark.ok}>{#if c.mark.ok}<span class="tick" aria-hidden="true">✓</span> {c.mark.text}{:else}Δ paper {c.mark.text}{/if}</span>{/if}
      </div>
    </div>
  {/each}
</div>

<style>
  .strip { display: grid; grid-template-columns: 1.25fr repeat(3, 1fr); border-top: 1.5px solid var(--ink); border-bottom: 1px solid var(--rule); }
  .strip.equal { grid-template-columns: repeat(4, 1fr); }
  .cell { display: flex; flex-direction: column; gap: 4px; padding: 16px 20px 14px; border-left: 1px solid var(--rule); min-width: 0; }
  .cell:first-child { border-left: 0; padding-left: 0; }
  .label { font-size: var(--fs-12); color: var(--muted); }
  .sh { display: none; }
  @media (max-width: 899px) { .lg { display: none; } .sh { display: inline; } }
  .val { font-family: var(--font-mono); font-weight: 500; font-size: var(--fs-24); line-height: 1.15; letter-spacing: -0.01em; overflow-wrap: anywhere; }
  .primary .val { font-size: var(--fs-40); font-weight: 600; letter-spacing: -0.02em; }
  .val.pass { color: var(--ok); } .val.fail { color: var(--warn); }
  .foot { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 8px; margin-top: auto; padding-top: 4px; font-size: var(--fs-12); color: var(--muted); }
  .foot :global(.badge) { margin-left: auto; }
  .foot > .badge { margin-left: auto; font-family: var(--font-mono); font-size: var(--fs-11); color: var(--warn); white-space: nowrap; }
  .foot > .badge.ok { color: var(--muted); } .tick { color: var(--ok); }
  @media (max-width: 1099px) { .strip { grid-template-columns: 1fr 1fr; } .cell:nth-child(odd) { border-left: 0; padding-left: 0; } .cell:nth-child(n+3) { border-top: 1px solid var(--rule); } }
  @media (max-width: 899px) {
    .strip { grid-template-columns: repeat(3, 1fr); }
    .cell, .cell:nth-child(odd) { border-left: 1px solid var(--rule); padding: 12px 12px 10px; }
    .cell.primary { grid-column: 1 / -1; border-left: 0; padding: 16px 0 12px; }
    .cell:nth-child(n+3) { border-top: 0; } .cell:nth-child(2) { border-top: 1px solid var(--rule); } .cell:nth-child(3), .cell:nth-child(4) { border-top: 1px solid var(--rule); }
    .cell:nth-child(2) { border-left: 0; padding-left: 0; }
    .val { font-size: var(--fs-18); } .primary .val { font-size: var(--fs-40); }
    .strip.equal { grid-template-columns: 1fr 1fr; }
    .strip.equal .cell { border-left: 0; border-top: 1px solid var(--rule); padding: 12px 12px 10px 0; }
    .strip.equal .cell:nth-child(even) { border-left: 1px solid var(--rule); padding-left: 12px; padding-right: 0; }
    .strip.equal .cell:nth-child(-n+2) { border-top: 0; }
  }
</style>
