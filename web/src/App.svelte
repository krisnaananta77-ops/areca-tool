<script lang="ts">
  import { onMount } from 'svelte';
  import { data, initData } from './lib/data/store.svelte';
  import { params, parseQuery, toQuery, applyParams, resetParams, E_OPTIONS, C_OPTIONS, COC_OPTIONS, type TabId } from './lib/state/params.svelte';
  import { ORDINARY_LOSS } from './lib/domain';
  import { COMMIT, PAPER_URL } from './lib/meta';
  import Tabs from './lib/ui/Tabs.svelte';
  import Segmented from './lib/ui/Segmented.svelte';
  import Slider from './lib/ui/Slider.svelte';
  import Pricing from './tabs/Pricing.svelte';
  import Reserve from './tabs/Reserve.svelte';
  import Reinsurance from './tabs/Reinsurance.svelte';
  import Method from './tabs/Method.svelte';
  import { pct, num } from './lib/fmt';

  let ready = $state(false), drawer = $state(false), copied = $state(false);
  onMount(() => { applyParams(parseQuery(location.search)); ready = true; void initData(); });
  $effect(() => {
    const q = toQuery(params);
    if (!ready) return;
    history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
  });
  async function copyLink() {
    try { await navigator.clipboard.writeText(location.href); copied = true; setTimeout(() => (copied = false), 1500); } catch { prompt('Copy this link', location.href); }
  }
  const tabs: { id: TabId; t: string }[] = [{ id: 'pricing', t: 'Pricing' }, { id: 'reserve', t: 'Reserve' }, { id: 'reinsurance', t: 'Reinsurance' }, { id: 'method', t: 'Method & sources' }];
  const opt = (a: number[], f: (v: number) => string) => a.map((v) => ({ v, t: f(v) }));
</script>

<header class="top">
  <div class="inner">
    <div>
      <h1>Reserve at Discovery: interactive check</h1>
      <div class="muted sub">ARECA Case Competition 2026 · companion to the paper</div>
    </div>
    <div class="actions">
      <button class="btn menu" type="button" aria-expanded={drawer} aria-controls="assump" onclick={() => (drawer = !drawer)}>Assumptions</button>
      <button class="btn" type="button" onclick={resetParams}>Reset to paper defaults</button>
      <button class="btn primary" type="button" onclick={copyLink}>{copied ? 'Link copied' : 'Copy link to this scenario'}</button>
      <a class="btn" href={PAPER_URL} target="_blank" rel="noopener">Paper (PDF)</a>
    </div>
  </div>
</header>

<div class="layout">
  <aside id="assump" class="panel" class:open={drawer} aria-label="Assumptions">
    <h2>Assumptions</h2>
    <Segmented id="e" label="Clinical eligibility e" options={opt(E_OPTIONS, (v) => `${v * 100}%`)} bind:value={params.e} />
    <Segmented id="cp" label="Claim multiplier c for pricing" options={opt(C_OPTIONS, String)} bind:value={params.cp} />
    <Segmented id="cs" label="Claim multiplier c for stress tests" options={opt(C_OPTIONS, String)} bind:value={params.cs} />
    <Slider id="k" label="Reinsurer margin k (share of SD)" min={0} max={0.6} step={0.01} bind:value={params.k} fmt={(v) => v.toFixed(2)} />
    <Slider id="th" label="Expense ratio θ" min={0.2} max={0.3} step={0.001} bind:value={params.th} fmt={(v) => pct(v, 1)} />
    <Slider id="att" label="Aggregate cover attachment" min={0} max={40} step={0.5} bind:value={params.att} withNumber unit="USD M" />
    <Slider id="lim" label="Aggregate cover limit" min={0} max={100} step={0.5} bind:value={params.lim} withNumber unit="USD M" />
    <Slider id="app" label="Risk appetite (share of ordinary loss)" min={0.01} max={0.05} step={0.001} bind:value={params.app} fmt={(v) => pct(v, 1)} />
    <div class="note" style="margin-top:-6px">= USD {num((params.app * ORDINARY_LOSS) / 1e6, 2)}M</div>
    <Segmented id="coc" label="Cost of capital" options={opt(COC_OPTIONS, (v) => `${v * 100}%`)} bind:value={params.coc} />
  </aside>

  <main>
    {#if data.error}<div class="card err" role="alert">Data error: {data.error}</div>{/if}
    {#if data.pending > 0}<div class="spin" role="status"><span class="dot"></span> Loading data…</div>{/if}
    <Tabs {tabs} bind:value={params.tab} />
    <div id={'panel-' + params.tab} role="tabpanel" aria-labelledby={'tab-' + params.tab} tabindex="-1">
      {#if params.tab === 'pricing'}<Pricing />{:else if params.tab === 'reserve'}<Reserve />{:else if params.tab === 'reinsurance'}<Reinsurance />{:else}<Method />{/if}
    </div>
  </main>
</div>

<footer>
  <p>Scenario estimates for a competition paper; not professional advice. No confirmed case of a hacked clinical AI injuring a patient has been identified.</p>
  <p class="muted">Data: {data.manifest?.paper ?? '…'} · tool build {COMMIT}</p>
</footer>

<style>
  .top { border-bottom: 1px solid var(--line); background: #fff; }
  .inner { max-width: 1200px; margin: 0 auto; padding: 16px 20px; display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; align-items: center; }
  .sub { font-size: 0.85rem; }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  a.btn { text-decoration: none; color: var(--ink); display: inline-block; }
  .menu { display: none; }
  .layout { max-width: 1200px; margin: 0 auto; padding: 20px; display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 24px; align-items: start; }
  .panel { position: sticky; top: 12px; background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius-card); padding: 16px; display: flex; flex-direction: column; gap: 14px; max-height: calc(100vh - 24px); overflow: auto; }
  main { min-width: 0; }
  footer { max-width: 1200px; margin: 24px auto 0; padding: 16px 20px 32px; border-top: 1px solid var(--line); font-size: 0.82rem; }
  .err { border-color: #b3361a; color: #b3361a; margin-bottom: 8px; }
  .spin { font-size: 0.82rem; color: var(--muted); padding: 4px 0; display: flex; align-items: center; gap: 6px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; border: 2px solid var(--grid); border-top-color: var(--navy); animation: spin 0.8s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  @media (prefers-reduced-motion: reduce) { .dot { animation: none; } }
  @media (max-width: 900px) {
    .layout { grid-template-columns: 1fr; padding: 12px; }
    .menu { display: inline-block; }
    .panel { display: none; position: static; max-height: none; }
    .panel.open { display: flex; }
  }
</style>
