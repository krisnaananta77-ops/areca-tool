<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { data, initData } from './lib/data/store.svelte';
  import { params, parseQuery, toQuery, applyParams } from './lib/state/params.svelte';
  import { changedList } from './lib/state/changes';
  import { COMMIT } from './lib/meta';
  import AppHeader from './lib/ui/AppHeader.svelte';
  import StatusBar from './lib/ui/StatusBar.svelte';
  import Rail from './lib/ui/Rail.svelte';
  import Pricing from './tabs/Pricing.svelte';
  import Reserve from './tabs/Reserve.svelte';
  import Reinsurance from './tabs/Reinsurance.svelte';
  import Method from './tabs/Method.svelte';

  let ready = $state(false), sheet = $state(false), copied = $state(false), phone = $state(false);
  let railEl: HTMLElement | undefined = $state(), barBtn: HTMLButtonElement | undefined = $state();
  onMount(() => {
    applyParams(parseQuery(location.search)); ready = true; void initData();
    const mq = matchMedia('(max-width: 899px)'); phone = mq.matches;
    const on = (e: MediaQueryListEvent) => { phone = e.matches; if (!e.matches) sheet = false; };
    mq.addEventListener('change', on); return () => mq.removeEventListener('change', on);
  });
  $effect(() => {
    const q = toQuery(params);
    if (!ready) return;
    history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
  });
  async function copyLink() {
    try { await navigator.clipboard.writeText(location.href); copied = true; setTimeout(() => (copied = false), 1500); } catch { prompt('Copy this link', location.href); }
  }
  async function openSheet() { sheet = true; await tick(); railEl?.querySelector<HTMLElement>('button[role="radio"], input')?.focus(); }
  function closeSheet() { sheet = false; void tick().then(() => barBtn?.focus()); }
  function trap(e: KeyboardEvent) {
    if (!sheet) return;
    if (e.key === 'Escape') { closeSheet(); return; }
    if (e.key !== 'Tab' || !railEl) return;
    const f = [...railEl.querySelectorAll<HTMLElement>('button, input, [href]')].filter((x) => !x.hasAttribute('disabled'));
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { last.focus(); e.preventDefault(); }
    else if (!e.shiftKey && document.activeElement === last) { first.focus(); e.preventDefault(); }
  }
  const summary = $derived(`e ${+(params.e * 100).toFixed(1)}% · c ${params.cp} · k ${params.k.toFixed(2)} · θ ${+(params.th * 100).toFixed(1)}%`);
  const nChanged = $derived(changedList().length);
</script>

<svelte:window onkeydown={trap} />
<a class="skip sr-only" href="#main">Skip to content</a>
<AppHeader {copied} onCopy={copyLink} />
<StatusBar />

<button class="abar" bind:this={barBtn} type="button" aria-expanded={sheet} aria-controls="assump" onclick={openSheet}>
  <span class="sum">{summary}{nChanged ? ` · ${nChanged} changed` : ''}</span><span class="lab">Assumptions ▾</span>
</button>

<div class="layout">
  <aside id="assump" bind:this={railEl} class="rail" class:open={sheet} aria-label="Assumptions"
    role={phone && sheet ? 'dialog' : undefined} aria-modal={phone && sheet ? 'true' : undefined}>
    <Rail />
    <div class="done"><button class="btn primary" type="button" onclick={closeSheet}>Done</button></div>
  </aside>

  <main id="main">
    {#if data.error}<div class="err" role="alert"><span class="sq"></span> Could not load data. Reload the page.<div class="mono">{data.error}</div></div>{/if}
    <div class="col" id={'panel-' + params.tab} role="tabpanel" aria-labelledby={'tab-' + params.tab} tabindex="-1">
      {#if params.tab === 'pricing'}<Pricing />{:else if params.tab === 'reserve'}<Reserve />{:else if params.tab === 'reinsurance'}<Reinsurance />{:else}<Method />{/if}
    </div>
  </main>
</div>

<footer>
  <p>Scenario estimates for a competition paper, not professional advice. No confirmed case of a hacked clinical AI injuring a patient has been identified.</p>
  <p class="mono">Data: {data.manifest?.paper ?? '…'} · build {COMMIT}</p>
</footer>

<style>
  .skip:focus { position: fixed; left: 8px; top: 8px; width: auto; height: auto; clip: auto; background: var(--ink); color: #fff; padding: 8px 12px; z-index: 50; }
  .layout { display: flex; align-items: flex-start; }
  .rail { flex: 0 0 var(--rail-w); width: var(--rail-w); position: sticky; top: 0; height: 100vh; overflow-y: auto; background: var(--surface); border-right: 1px solid var(--rule); padding-bottom: 24px; }
  .done { display: none; }
  main { flex: 1; min-width: 0; min-height: 100svh; padding: 32px 40px 64px; }
  .col { max-width: var(--content-max); display: flex; flex-direction: column; gap: 36px; }
  .col:focus { outline: none; }
  footer { display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; padding: 20px 28px 28px; border-top: 1px solid var(--rule); font-size: var(--fs-12); color: var(--muted); }
  footer .mono { font-size: var(--fs-11); }
  .err { border: 1px solid var(--rule); background: var(--surface); padding: 12px 16px; margin-bottom: 16px; font-size: var(--fs-13); }
  .err .sq { display: inline-block; width: 8px; height: 8px; background: var(--warn); margin-right: 6px; }
  .abar { display: none; }
  @media (max-width: 1099px) { :root { --rail-w: 260px; } main { padding: 24px 28px 48px; } }
  @media (max-width: 899px) {
    .abar { display: flex; justify-content: space-between; align-items: center; gap: 12px; width: 100%; min-height: 48px; padding: 8px 16px; background: var(--surface); border: 0; border-bottom: 1px solid var(--rule); cursor: pointer; font-size: var(--fs-12); text-align: left; }
    .sum { font-family: var(--font-mono); color: var(--ink-2); } .lab { font-weight: 600; font-size: var(--fs-13); white-space: nowrap; }
    .layout { display: block; }
    .rail { display: none; position: fixed; inset: 0; z-index: 40; width: 100%; height: 100%; border: 0; padding-bottom: 80px; }
    .rail.open { display: block; }
    .done { display: flex; position: fixed; left: 0; right: 0; bottom: 0; padding: 12px 16px; background: var(--surface); border-top: 1px solid var(--rule); }
    .done .btn { width: 100%; justify-content: center; min-height: 48px; }
    main { padding: 20px 16px 40px; }
    footer { padding: 16px; }
  }
</style>
