<script lang="ts">
  import { reveal } from '../lib/motion';
  let copied = $state(false);
  async function copy() {
    try { await navigator.clipboard.writeText(location.href); copied = true; setTimeout(() => (copied = false), 1600); } catch { prompt('Copy this link', location.href); }
  }
</script>
<section class="end" id="end">
  <h2 use:reveal>Try your own scenario.</h2>
  <p use:reveal={80}>Every number here is computed in your browser from 100,000 simulated years.</p>
  <div class="cta" use:reveal={160}>
    <button class="pill blue" type="button" onclick={copy}>{copied ? 'Link copied' : 'Copy link to this scenario'}</button>
  </div>
</section>
<style>
  .end { padding: 140px 24px 200px; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 18px; background: var(--bg); }
  h2 { font-size: clamp(40px, 6vw, 72px); font-weight: 700; letter-spacing: -0.045em; }
  p { font-size: 21px; color: var(--ink-2); max-width: 620px; }
  .cta { display: flex; gap: 12px; flex-wrap: wrap; justify-content: center; margin-top: 8px; }
</style>
