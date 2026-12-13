<script lang="ts">
  import Network from './Network.svelte';
</script>
<section class="hero" id="top">
  <p class="eb">ARECA Case Competition 2026</p>
  <h1>One vendor.<br /><span class="grad">Many hospitals.</span></h1>
  <p class="sub">When a clinical AI vendor is hacked, every hospital it serves is exposed at once. Here is how we price, reserve and reinsure that risk.</p>
  <div class="cta">
    <a class="pill blue" href="#price">Explore the numbers</a>
  </div>
  <div class="viz"><Network /></div>
  <div class="legend" aria-hidden="true"><span><i class="v"></i>Vendor</span><span><i class="h"></i>Hospital</span><span><i class="x"></i>Breached</span></div>
</section>
<style>
  .hero { min-height: 100svh; padding: calc(var(--nav-h) + 72px) 24px 40px; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 22px; overflow: hidden;
    background: radial-gradient(1200px 500px at 50% 110%, rgba(42,120,214,.10), transparent 60%), var(--bg); }
  .eb { font-size: 17px; font-weight: 600; color: var(--muted); animation: rise 1s var(--ease-out) both; }
  h1 { font-size: clamp(52px, 9vw, 112px); font-weight: 700; letter-spacing: -0.05em; line-height: 0.98; animation: rise 1.1s .08s var(--ease-out) both; }
  .grad { background: linear-gradient(92deg, #2a78d6 0%, #7b5cd6 40%, #eb6834 80%); -webkit-background-clip: text; background-clip: text; color: transparent; background-size: 200% 100%; animation: sheen 8s ease-in-out infinite alternate; }
  .sub { font-size: clamp(19px, 2.3vw, 24px); color: var(--ink-2); max-width: 680px; line-height: 1.35; animation: rise 1.1s .18s var(--ease-out) both; }
  .cta { display: flex; gap: 12px; flex-wrap: wrap; justify-content: center; animation: rise 1.1s .28s var(--ease-out) both; }
  .viz { width: min(1100px, 100%); margin-top: 8px; animation: rise 1.4s .4s var(--ease-out) both; }
  .legend { display: flex; gap: 22px; font-size: 13px; color: var(--muted); animation: rise 1s .6s var(--ease-out) both; }
  .legend span { display: inline-flex; align-items: center; gap: 7px; }
  .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; }
  .legend .v { background: #1d1d1f; border-radius: 3px; } .legend .h { background: #b0b0b8; } .legend .x { background: #eb6834; }
  @keyframes rise { from { opacity: 0; transform: translateY(24px); filter: blur(8px); } }
  @keyframes sheen { to { background-position: 100% 0; } }
  @media (prefers-reduced-motion: reduce) { .eb, h1, .sub, .cta, .viz, .legend, .grad { animation: none; } }
  @media (max-width: 767px) { .viz { width: 170%; max-width: none; } .hero { padding-top: calc(var(--nav-h) + 48px); min-height: auto; padding-bottom: 72px; } }
</style>
