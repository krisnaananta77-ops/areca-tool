<script lang="ts">
  import Tabs from './Tabs.svelte';
  import { params, type TabId } from '../state/params.svelte';
  import { PAPER_URL, PAPER_LABEL } from '../meta';
  let { copied, onCopy }: { copied: boolean; onCopy: () => void } = $props();
  const tabs: { id: TabId; t: string }[] = [{ id: 'pricing', t: 'Pricing' }, { id: 'reserve', t: 'Reserving' }, { id: 'reinsurance', t: 'Reinsurance' }, { id: 'method', t: 'Method' }];
</script>

<header>
  <div class="row">
    <div class="id">
      <span class="t">One Vendor, Many Hospitals</span>
      <span class="s">Pricing and containing cyber-triggered clinical AI accumulation · ARECA 2026</span>
    </div>
    <div class="nav"><Tabs {tabs} bind:value={params.tab} /></div>
    <div class="act">
      <button class="btn copy" type="button" onclick={onCopy}>{copied ? 'Link copied' : 'Copy link'}</button>
      <a class="btn primary" href={PAPER_URL} target="_blank" rel="noopener">{PAPER_LABEL} ↗</a>
    </div>
  </div>
</header>

<style>
  header { background: var(--surface); border-bottom: 1px solid var(--rule); }
  .row { display: flex; flex-wrap: wrap; align-items: center; gap: 0 32px; padding: 0 28px; }
  .id { display: flex; flex-direction: column; padding: 12px 0; min-width: 240px; }
  .t { font-size: var(--fs-15); font-weight: 600; letter-spacing: -0.005em; }
  .s { font-size: var(--fs-12); color: var(--muted); }
  .nav { margin-left: auto; min-width: 0; }
  .act { display: flex; gap: 8px; align-items: center; }
  @media (max-width: 899px) {
    .row { padding: 0 16px; gap: 0 12px; }
    .id { min-width: 0; flex: 1; padding: 12px 0 8px; } .s { display: none; }
    .nav { order: 3; flex-basis: 100%; margin-left: 0; }
    .act { order: 2; } .copy { display: none; }
  }
</style>
