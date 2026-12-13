<!-- Hero animation: four vendors, each serving a cluster of hospitals. One vendor at a time is breached and the harm
     spreads to every hospital it serves at once. Positions are seeded, so the picture is the same on every load. -->
<script lang="ts">
  const W = 1100, H = 440;
  function rng(seed: number) { return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const r = rng(20261209);
  const vendors = [
    { x: 250, y: 210, n: 46, s: 1.0 }, { x: 520, y: 250, n: 36, s: 0.85 },
    { x: 760, y: 190, n: 28, s: 0.72 }, { x: 940, y: 270, n: 18, s: 0.6 },
  ];
  const CYCLE = 12; // seconds for all four vendors
  const step = CYCLE / vendors.length;
  const hospitals = vendors.flatMap((v, vi) => Array.from({ length: v.n }, () => {
    const a = r() * Math.PI * 2, d = 40 + Math.sqrt(r()) * 120 * v.s;
    const x = Math.min(W - 12, Math.max(12, v.x + Math.cos(a) * d * 1.35)), y = Math.min(H - 12, Math.max(12, v.y + Math.sin(a) * d * 0.85));
    return { x, y, vi, delay: vi * step + 0.35 + (Math.hypot(x - v.x, y - v.y) / 180) * 0.9, sz: 3 + r() * 2.5 };
  }));
</script>

<svg class="net" viewBox="0 0 {W} {H}" role="img" aria-label="Animation: four software vendors, each linked to its hospitals. When one vendor is breached, all of its hospitals turn orange together." style="--cycle:{CYCLE}s">
  <defs>
    <radialGradient id="glow"><stop offset="0%" stop-color="#eb6834" stop-opacity=".55" /><stop offset="100%" stop-color="#eb6834" stop-opacity="0" /></radialGradient>
  </defs>
  {#each hospitals as h}
    <line class="edge" x1={vendors[h.vi].x} y1={vendors[h.vi].y} x2={h.x} y2={h.y} pathLength="1" style="--d:{h.vi * step + 0.1}s" />
  {/each}
  {#each vendors as v, i}
    <circle class="ring" cx={v.x} cy={v.y} r="120" fill="url(#glow)" style="--d:{i * step}s" />
  {/each}
  {#each hospitals as h}
    <circle class="hosp" cx={h.x} cy={h.y} r={h.sz} style="--d:{h.delay}s" />
  {/each}
  {#each vendors as v, i}
    <g class="vend" style="--d:{i * step}s; transform-origin:{v.x}px {v.y}px">
      <rect x={v.x - 15} y={v.y - 15} width="30" height="30" rx="9" />
      <path d="M{v.x - 6},{v.y - 1} h12 M{v.x - 6},{v.y + 4} h8 M{v.x - 6},{v.y - 6} h12" stroke="#fff" stroke-width="2" stroke-linecap="round" />
    </g>
  {/each}
</svg>

<style>
  .net { width: 100%; height: auto; display: block; }
  .edge { stroke: #c7c7cc; stroke-width: 1; opacity: .55; stroke-dasharray: 1; stroke-dashoffset: 0; }
  .hosp { fill: #b0b0b8; }
  .vend rect { fill: #1d1d1f; }
  .ring { opacity: 0; transform-box: fill-box; transform-origin: center; }
  @media (prefers-reduced-motion: no-preference) {
    .edge { animation: edge var(--cycle) var(--d) infinite both; }
    .hosp { animation: hosp var(--cycle) var(--d) infinite both; }
    .vend { animation: vend var(--cycle) var(--d) infinite both; }
    .vend rect { animation: vfill var(--cycle) var(--d) infinite both; }
    .ring { animation: ring var(--cycle) var(--d) infinite both; }
  }
  @keyframes edge { 0% { stroke: #c7c7cc; stroke-dashoffset: 0; opacity: .55; } 1% { stroke: #eb6834; stroke-dashoffset: 1; opacity: .9; }
    8% { stroke-dashoffset: 0; } 20% { stroke: #eb6834; opacity: .8; } 26%, 100% { stroke: #c7c7cc; opacity: .55; } }
  @keyframes hosp { 0% { fill: #b0b0b8; transform: none; } 2% { fill: #eb6834; } 3% { transform: scale(1.5); } 6% { transform: none; } 20% { fill: #eb6834; } 27%, 100% { fill: #b0b0b8; } }
  .hosp { transform-box: fill-box; transform-origin: center; }
  @keyframes vend { 0% { transform: scale(1); } 2% { transform: scale(1.25); } 6% { transform: scale(1); } 100% { transform: scale(1); } }
  @keyframes vfill { 0% { fill: #1d1d1f; } 1% { fill: #eb6834; } 22% { fill: #eb6834; } 26%, 100% { fill: #1d1d1f; } }
  @keyframes ring { 0% { opacity: 0; transform: scale(.2); } 2% { opacity: 1; } 14% { opacity: 0; transform: scale(1.6); } 100% { opacity: 0; } }
  @media (prefers-reduced-motion: reduce) { .hosp:nth-child(n) { fill: #b0b0b8; } }
</style>
