<!-- Glass top bar: chapter links with a sliding marker, scroll progress, turns dark over the dark chapter. -->
<script lang="ts">
  import { untrack } from 'svelte';
  const links = [{ id: 'price', t: 'Price' }, { id: 'reserve', t: 'Reserve' }, { id: 'reinsure', t: 'Reinsure' }];
  let active = $state(''), scrolled = $state(false), progress = $state(0);
  let els: HTMLAnchorElement[] = $state([]);
  let mark = $state({ x: 0, w: 0 });
  $effect(() => {
    const onScroll = () => {
      scrolled = scrollY > 8;
      const max = document.documentElement.scrollHeight - innerHeight;
      progress = max > 0 ? Math.min(1, scrollY / max) : 0;
      let cur = '';
      for (const l of links) { const s = document.getElementById(l.id); if (s && s.getBoundingClientRect().top < innerHeight * 0.45) cur = l.id; }
      const end = document.getElementById('end');
      if (end && end.getBoundingClientRect().top < innerHeight * 0.45) cur = '';
      active = cur;
    };
    onScroll(); addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll);
    return () => { removeEventListener('scroll', onScroll); removeEventListener('resize', onScroll); };
  });
  $effect(() => { const i = links.findIndex((l) => l.id === active); const a = els[i]; untrack(() => { mark = a ? { x: a.offsetLeft, w: a.offsetWidth } : { x: mark.x, w: 0 }; }); });
  const dark = $derived(active === 'reinsure');
</script>
<header class="nav" class:scrolled class:dark>
  <div class="in">
    <a class="brand" href="#top">One Vendor, Many Hospitals</a>
    <nav aria-label="Chapters">
      <span class="mk" style="transform:translateX({mark.x}px);width:{mark.w}px"></span>
      {#each links as l, i}<a bind:this={els[i]} href="#{l.id}" aria-current={active === l.id ? 'true' : undefined}>{l.t}</a>{/each}
    </nav>
    <span class="sp" aria-hidden="true"></span>
  </div>
  <span class="bar" style="transform:scaleX({progress})"></span>
</header>
<style>
  .nav { position: fixed; inset: 0 0 auto; z-index: 30; height: var(--nav-h); color: #1d1d1f; transition: background-color .4s var(--ease), color .4s var(--ease), box-shadow .4s; }
  .nav.scrolled { background: rgba(251, 251, 253, 0.72); backdrop-filter: saturate(180%) blur(20px); -webkit-backdrop-filter: saturate(180%) blur(20px); box-shadow: 0 1px 0 rgba(0,0,0,.08); }
  .nav.dark.scrolled { background: rgba(22, 22, 23, 0.72); box-shadow: 0 1px 0 rgba(255,255,255,.08); color: #f5f5f7; }
  .in { max-width: 1200px; margin: 0 auto; height: 100%; padding: 0 24px; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px; }
  .brand { font-size: 15px; font-weight: 600; color: inherit; letter-spacing: -0.01em; white-space: nowrap; }
  nav { position: relative; display: flex; gap: 28px; }
  nav a { position: relative; font-size: 14px; color: inherit; opacity: .72; padding: 14px 0; transition: opacity .25s; }
  nav a:hover, nav a[aria-current] { opacity: 1; text-decoration: none; }
  .mk { position: absolute; left: 0; bottom: 8px; height: 2px; border-radius: 2px; background: currentColor; transition: transform .5s var(--spring), width .5s var(--spring); }
  .bar { position: absolute; left: 0; right: 0; bottom: 0; height: 2px; transform-origin: 0 50%; background: linear-gradient(90deg, var(--blue), var(--orange) 55%, var(--green)); opacity: .9; }
  .nav:not(.scrolled) .bar { opacity: 0; }
  @media (max-width: 767px) { .brand, .sp { display: none; } .in { grid-template-columns: 1fr; justify-items: center; padding: 0 16px; } nav { gap: 28px; } }
  @media (prefers-reduced-motion: reduce) { .mk { transition: none; } }
</style>
