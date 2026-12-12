<script lang="ts">
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num, pct } from '../fmt';
  let { days, rate, m0 }: { days: ArrayLike<number>; rate: number; m0: number } = $props();
  const M = { l: 52, r: 14, t: 16, b: 44 };
  const cum = $derived.by(() => { const c = new Float64Array(days.length + 1); for (let i = 0; i < days.length; i++) c[i + 1] = c[i] + days[i]; return c; });
  /** number of attacks with IBNR <= xM (days ascending). */
  function count(xM: number) {
    const d = (xM * 1e6) / rate; let lo = 0, hi = days.length;
    while (lo < hi) { const mid = (lo + hi) >> 1; if (days[mid] <= d) lo = mid + 1; else hi = mid; }
    return lo;
  }
  const grid = Array.from({ length: 121 }, (_, i) => 1e-3 * Math.pow(30000, i / 120));
  const sa = (xM: number) => count(xM) / days.length, sd = (xM: number) => cum[count(xM)] / cum[days.length];
  const x = scaleLog().domain([1e-3, 30]).range([M.l, 640 - M.r]);
  const y = scaleLinear().domain([0, 1.03]).range([300 - M.b, M.t]);
  const la = $derived(line<number>().x((g) => x(g)).y((g) => y(sa(g)))(grid) ?? '');
  const ld = $derived(line<number>().x((g) => x(g)).y((g) => y(sd(g)))(grid) ?? '');
  const aM0 = $derived(sa(m0)), dM0 = $derived(sd(m0));
  const rows = $derived([0.01, 0.1, m0, 1, 10].map((g) => [num(g, 3), pct(sa(g), 0), pct(sd(g), 0)]));
</script>

<ChartFrame title="IBNR for one attack at year-end (paper Figure 4)" desc="Cumulative share of attacks and of harmful hospital-days against the IBNR of one attack, log axis, with a dashed line at the M0 reserve for one claim." headers={['IBNR per attack (USD M)', 'Share of attacks', 'Share of harmful days']} {rows}>
  {#snippet legend()}<span><i style="background:var(--blue)"></i> Share of attacks</span><span><i style="background:var(--orange)"></i> Share of harmful days</span>{/snippet}
  {#each [0, 0.5, 1] as t}
    <line x1={M.l} x2={640 - M.r} y1={y(t)} y2={y(t)} stroke="var(--grid)" /><text x={M.l - 6} y={y(t) + 4} text-anchor="end" fill="var(--muted)">{t}</text>
  {/each}
  {#each [0.001, 0.01, 0.1, 1, 10] as t}<text x={x(t)} y={300 - M.b + 16} text-anchor="middle" fill="var(--muted)">{t}</text>{/each}
  <path d={la} fill="none" stroke="var(--blue)" stroke-width="1.8" /><path d={ld} fill="none" stroke="var(--orange)" stroke-width="1.8" />
  <line x1={x(m0)} x2={x(m0)} y1={M.t} y2={300 - M.b} stroke="#555" stroke-dasharray="4 3" />
  <text x={x(m0) * 1 + 6} y={y(0.3)} fill="var(--ink)">M0: USD {num(m0, 2)}M per attack</text>
  <circle cx={x(m0)} cy={y(aM0)} r="3.5" fill="var(--blue)" /><circle cx={x(m0)} cy={y(dM0)} r="3.5" fill="var(--orange)" />
  <text x={x(m0) - 8} y={y(aM0) - 6} text-anchor="end" fill="var(--ink)">{pct(aM0, 0)} of attacks below</text>
  <text x={x(m0) - 8} y={y(dM0) - 8} text-anchor="end" fill="var(--ink)">but only {pct(dM0, 0)} of days</text>
  <text x={(M.l + 640 - M.r) / 2} y="294" text-anchor="middle" fill="var(--muted)">IBNR for one attack at year-end (USD million, log scale)</text>
</ChartFrame>
