<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { data, initData } from './lib/data/store.svelte';
  import { params, parseQuery, toQuery, applyParams } from './lib/state/params.svelte';
  import { model, loadFor } from './lib/model.svelte';
  import Nav from './lib/ui/Nav.svelte';
  import Dock from './lib/ui/Dock.svelte';
  import Hero from './sections/Hero.svelte';
  import Price from './sections/Price.svelte';
  import Reserve from './sections/Reserve.svelte';
  import Reinsure from './sections/Reinsure.svelte';
  import Closing from './sections/Closing.svelte';

  let ready = $state(false), past = $state(false);
  const TAB_TO_ID: Record<string, string> = { reserve: 'reserve', reinsurance: 'reinsure' };

  onMount(() => {
    const p = parseQuery(location.search);
    const jump = TAB_TO_ID[p.tab];
    applyParams({ ...p, tab: 'pricing' }); // the page is one story now; old ?tab= links jump to the chapter
    ready = true; void initData();
    if (jump && !location.hash) void tick().then(() => setTimeout(() => document.getElementById(jump)?.scrollIntoView({ behavior: 'instant' as ScrollBehavior }), 60));
    const onScroll = () => (past = scrollY > innerHeight * 0.55);
    onScroll(); addEventListener('scroll', onScroll, { passive: true });
    return () => removeEventListener('scroll', onScroll);
  });
  $effect(() => { if (ready && data.manifest) loadFor(); });
  $effect(() => {
    const q = toQuery(params);
    if (!ready) return;
    history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
  });
</script>

<a class="skip sr-only" href="#price">Skip to the numbers</a>
<Nav />
<main>
  {#if data.error}<div class="err" role="alert">Could not load the simulation data. Reload the page.<span>{data.error}</span></div>{/if}
  <Hero />
  <Price />
  <Reserve />
  <Reinsure />
  <Closing />
</main>
<Dock visible={past || model.status === 'custom'} />

<style>
  .skip:focus { position: fixed; left: 12px; top: 12px; width: auto; height: auto; clip: auto; z-index: 60; background: #1d1d1f; color: #fff; padding: 10px 16px; border-radius: 999px; }
  .err { position: fixed; top: calc(var(--nav-h) + 12px); left: 50%; transform: translateX(-50%); z-index: 50; background: #fff; color: #1d1d1f; border-radius: 16px; padding: 12px 18px;
    box-shadow: 0 12px 40px rgba(0,0,0,.16); font-size: 15px; display: flex; flex-direction: column; gap: 4px; }
  .err span { font-size: 12px; color: #6e6e73; }
</style>
