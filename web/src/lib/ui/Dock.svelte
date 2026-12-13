<!-- Floating control dock: the three big levers, a button for every other input, the paper status and the only Reset. -->
<script lang="ts">
  import { tick } from 'svelte';
  import { params, resetParams, E_OPTIONS, C_OPTIONS, COC_OPTIONS } from '../state/params.svelte';
  import { model } from '../model.svelte';
  import Seg from './Seg.svelte';
  import Slider from './Slider.svelte';
  import { eLabel } from '../fmt';
  let { visible }: { visible: boolean } = $props();
  let open = $state(false);
  let panel: HTMLElement | undefined = $state(), opener: HTMLButtonElement | undefined = $state();

  const eOpts = E_OPTIONS.map((v) => ({ v, t: eLabel(v) }));
  const cOpts = C_OPTIONS.map((v) => ({ v, t: v.toFixed(2) }));
  const PRESETS: Record<string, [number, number]> = { none: [17, 0], '5': [17, 5], '10': [17, 10], '20': [17, 20] };
  const coverKey = $derived(params.lim === 0 ? 'none' : (Object.entries(PRESETS).find(([, [a, l]]) => a === params.att && l === params.lim)?.[0] ?? 'custom'));
  const coverOpts = $derived([{ v: 'none', t: 'None' }, { v: '5', t: '5 xs 17' }, { v: '10', t: '10 xs 17' }, { v: '20', t: '20 xs 17' }, ...(coverKey === 'custom' ? [{ v: 'custom', t: 'Custom' }] : [])]);
  function setCover(k: string) { const p = PRESETS[k]; if (p) { params.att = p[0]; params.lim = p[1]; } }
  const pct = (d = 1) => (v: number) => `${+(v * 100).toFixed(d)}%`;

  async function show() { open = true; await tick(); panel?.querySelector<HTMLElement>('button, input')?.focus(); }
  function hide() { open = false; void tick().then(() => opener?.focus()); }
  function trap(e: KeyboardEvent) {
    if (!open) return;
    if (e.key === 'Escape') { hide(); return; }
    if (e.key !== 'Tab' || !panel) return;
    const f = [...panel.querySelectorAll<HTMLElement>('button:not([disabled]), input, [href]')].filter((x) => x.tabIndex >= 0);
    const a = f[0], z = f[f.length - 1];
    if (e.shiftKey && document.activeElement === a) { z.focus(); e.preventDefault(); } else if (!e.shiftKey && document.activeElement === z) { a.focus(); e.preventDefault(); }
  }
  const followC = $derived(params.cr === null);
</script>

<svelte:window onkeydown={trap} />

<div class="dock" class:visible aria-hidden={!visible && !open ? 'true' : undefined} inert={!visible && !open}>
  <div class="grp wide"><span class="lab">Eligible attacks</span><Seg size="sm" label="Clinical eligibility e" options={eOpts} bind:value={params.e} /></div>
  <div class="grp wide"><span class="lab">Claim multiplier</span><Seg size="sm" label="Claim multiplier c for pricing" options={cOpts} bind:value={params.cp} /></div>
  <div class="grp wide"><span class="lab">Cover</span><Seg size="sm" label="Aggregate cover" options={coverOpts} value={coverKey} onchange={setCover} /></div>
  <button class="more" type="button" bind:this={opener} aria-haspopup="dialog" aria-expanded={open} onclick={show}>
    <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M3 6h9M16 6h1M3 14h1M8 14h9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="14" cy="6" r="2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="6" cy="14" r="2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>
    <span>Assumptions</span>
  </button>
  <div class="status" role="status" data-testid="status" data-status={model.status} data-mismatch={model.mismatches.join(' ')}>
    {#if model.status === 'custom'}
      <span class="dot warn"></span><span class="st">Your scenario</span>
      <button class="reset" type="button" onclick={resetParams} aria-label="Reset to paper defaults">Reset</button>
    {:else if model.status === 'paper'}
      <span class="dot ok"></span><span class="st">Paper values</span>
    {:else if model.status === 'check'}
      <span class="dot warn"></span><span class="st">Check data</span>
    {:else}
      <span class="dot spin"></span><span class="st">Loading</span>
    {/if}
  </div>
</div>

{#if open}
  <div class="scrim" role="presentation" onclick={hide}></div>
  <div class="sheet" role="dialog" aria-modal="true" aria-labelledby="sheet-h" bind:this={panel}>
    <div class="sh-head"><h2 id="sheet-h">Assumptions</h2><button class="done" type="button" onclick={hide}>Done</button></div>
    <div class="sh-body">
      <section><h3>Claims</h3>
        <div class="row"><span>Eligible attacks <i>e</i></span><Seg label="Clinical eligibility e" options={eOpts} bind:value={params.e} /></div>
        <div class="row"><span>Claim multiplier <i>c</i>, pricing</span><Seg label="Claim multiplier c for pricing" options={cOpts} bind:value={params.cp} /></div>
        <div class="row"><span>Claim multiplier <i>c</i>, stress test</span><Seg label="Claim multiplier c for stress tests" options={cOpts} bind:value={params.cs} /></div>
      </section>
      <section><h3>Reinsurance</h3>
        <Slider label="Aggregate cover limit, USD M" min={0} max={100} step={1} bind:value={params.lim} format={(v) => `${v}M`} />
        <Slider label="Aggregate cover attachment, USD M" min={0} max={40} step={0.5} bind:value={params.att} format={(v) => `${v}M`} />
        <Slider label="Reinsurer margin k, share of SD" min={0} max={0.6} step={0.01} bind:value={params.k} format={(v) => v.toFixed(2)} />
      </section>
      <section><h3>Costs and capital</h3>
        <Slider label="Expense ratio θ" min={0.2} max={0.3} step={0.005} bind:value={params.th} format={pct(1)} />
        <Slider label="Risk appetite, share of ordinary loss" min={0.01} max={0.05} step={0.001} bind:value={params.app} format={pct(1)} />
        <div class="row"><span>Cost of capital</span><Seg label="Cost of capital" options={COC_OPTIONS.map((v) => ({ v, t: `${v * 100}%` }))} bind:value={params.coc} /></div>
      </section>
      <section><h3>Reserving</h3>
        <div class="row"><span>Claim multiplier for the reserve</span><Seg label="Reserve claim multiplier" options={[{ v: 'f', t: 'Same as pricing' }, { v: 'o', t: 'Own value' }]} value={followC ? 'f' : 'o'} onchange={(v) => (params.cr = v === 'f' ? null : params.cp)} /></div>
        {#if !followC}<Slider label="Reserve claim multiplier c" min={1.05} max={1.5} step={0.01} bind:value={() => params.cr ?? params.cp, (v) => (params.cr = v)} format={(v) => v.toFixed(2)} />{/if}
      </section>
    </div>
  </div>
{/if}

<style>
  .dock { position: fixed; left: 50%; bottom: 20px; z-index: 35; display: flex; align-items: center; gap: 6px; padding: 8px 8px 8px 16px; max-width: calc(100vw - 24px);
    border-radius: 999px; background: rgba(250, 250, 252, 0.78); backdrop-filter: saturate(180%) blur(24px); -webkit-backdrop-filter: saturate(180%) blur(24px);
    box-shadow: 0 0 0 0.5px rgba(0,0,0,.12), 0 12px 40px rgba(0,0,0,.14); color: #1d1d1f;
    transform: translate(-50%, 140%); opacity: 0; transition: transform .7s var(--spring), opacity .4s var(--ease); }
  .dock.visible { transform: translate(-50%, 0); opacity: 1; }
  .grp { display: flex; align-items: center; gap: 8px; padding-right: 10px; border-right: 1px solid rgba(0,0,0,.08); }
  .lab { font-size: 12px; color: #6e6e73; white-space: nowrap; }
  .more { display: inline-flex; align-items: center; gap: 6px; border: 0; background: none; color: #1d1d1f; font-size: 13px; font-weight: 500; padding: 0 10px; min-height: 34px; border-radius: 999px; transition: background .2s; }
  .more:hover { background: rgba(0,0,0,.05); }
  .status { display: flex; align-items: center; gap: 8px; padding: 0 6px 0 10px; min-height: 34px; border-radius: 999px; background: rgba(118,118,128,.1); font-size: 13px; font-weight: 500; white-space: nowrap; }
  .dot { width: 8px; height: 8px; border-radius: 50%; } .dot.ok { background: #1baf7a; box-shadow: 0 0 0 3px rgba(27,175,122,.2); }
  .dot.warn { background: #eb6834; box-shadow: 0 0 0 3px rgba(235,104,52,.2); animation: pop .5s var(--spring); }
  .dot.spin { border: 2px solid #c7c7cc; border-top-color: #1d1d1f; width: 12px; height: 12px; animation: spin .8s linear infinite; }
  .st { padding-right: 4px; }
  .reset { border: 0; border-radius: 999px; background: #1d1d1f; color: #fff; font-size: 12px; font-weight: 600; padding: 0 12px; min-height: 26px; animation: pop .45s var(--spring); }
  @keyframes pop { from { transform: scale(.6); opacity: 0; } }
  @keyframes spin { to { transform: rotate(360deg); } }
  @media (max-width: 1180px) { .lab { display: none; } }
  @media (max-width: 899px) { .wide { display: none; } .dock { padding: 6px; gap: 4px; } .more, .status { min-height: 44px; } .reset { min-height: 32px; } }

  .scrim { position: fixed; inset: 0; z-index: 40; background: rgba(0,0,0,.32); animation: fade .3s var(--ease); }
  .sheet { position: fixed; z-index: 41; left: 50%; bottom: 16px; width: min(560px, calc(100vw - 24px)); max-height: min(78vh, 760px); display: flex; flex-direction: column;
    background: #fff; color: #1d1d1f; border-radius: 28px; box-shadow: 0 24px 80px rgba(0,0,0,.28); transform: translateX(-50%); animation: up .55s var(--spring); overflow: hidden; }
  @keyframes up { from { transform: translate(-50%, 40px); opacity: 0; } }
  @keyframes fade { from { opacity: 0; } }
  .sh-head { display: flex; justify-content: space-between; align-items: center; padding: 20px 20px 12px 28px; }
  .sh-head h2 { font-size: 21px; }
  .done { border: 0; background: #0071e3; color: #fff; border-radius: 999px; font-size: 14px; font-weight: 600; padding: 0 18px; min-height: 36px; }
  .sh-body { overflow-y: auto; padding: 0 28px 28px; display: flex; flex-direction: column; gap: 28px; }
  section { display: flex; flex-direction: column; gap: 18px; }
  h3 { font-size: 13px; font-weight: 600; color: #6e6e73; text-transform: uppercase; letter-spacing: .04em; }
  .row { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; font-size: 15px; color: #424245; }
  i { font-style: italic; font-family: Georgia, serif; }
  @media (max-width: 599px) { .sheet { bottom: 0; width: 100vw; border-radius: 24px 24px 0 0; max-height: 88vh; } }
  @media (prefers-reduced-motion: reduce) { .dock, .sheet, .scrim, .reset, .dot { transition: none; animation: none; } }
</style>
