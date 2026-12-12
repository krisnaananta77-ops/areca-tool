<script lang="ts">
  import { scaleLinear } from 'd3-scale';
  import { line, area } from 'd3-shape';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { pct } from '../fmt';
  let { G, t }: { G: number[]; t: number | null } = $props();
  const M = { l: 52, r: 14, t: 16, b: 40 };
  const x = scaleLinear().domain([-3, 48]).range([M.l, 640 - M.r]);
  const y = scaleLinear().domain([0, 1.08]).range([300 - M.b, M.t]);
  const pts = $derived(G.slice(0, 49).map((g, i) => [i, g] as [number, number]));
  const filled = $derived(area<[number, number]>().x((d) => x(d[0])).y0((d) => y(d[1])).y1(() => y(1))(pts) ?? '');
  const claims = $derived(line<[number, number]>().x((d) => x(d[0])).y((d) => y(d[1]))(pts) ?? '');
  const half = $derived(G.findIndex((g) => g >= 0.5));
  const tt = $derived(Math.min(Math.max(t ?? 0, 0), 48));
  const rows = $derived([0, 3, 6, 11, 12, 18, 24, 36, 48].map((m) => [m, '100.0%', pct(G[m])]));
</script>

<ChartFrame title="Share of an attack's expected AI cost on the books (paper Figure 3)" desc="After discovery the Reserve at Discovery line is at 100 percent. The claims-filed-only line rises with the reporting pattern. The gap is IBNR. A vertical marker shows the chosen time since discovery." headers={['Months after discovery', 'Reserve at Discovery', 'Claims filed only']} {rows}>
  {#snippet legend()}<span><i style="background:var(--blue)"></i> Reserve at Discovery</span><span><i style="background:var(--orange)"></i> Claims filed only</span><span><i style="background:var(--green);opacity:.4"></i> IBNR</span>{/snippet}
  {#each [0, 0.5, 1] as t}
    <line x1={M.l} x2={640 - M.r} y1={y(t)} y2={y(t)} stroke="var(--grid)" /><text x={M.l - 6} y={y(t) + 4} text-anchor="end" fill="var(--muted)">{t * 100}%</text>
  {/each}
  {#each [0, 12, 24, 36, 48] as m}<text x={x(m)} y={300 - M.b + 16} text-anchor="middle" fill="var(--muted)">{m}</text>{/each}
  <rect x={x(-0.58)} y={M.t} width={x(0) - x(-0.58)} height={300 - M.b - M.t} fill="var(--orange)" opacity="0.15" />
  <path d={filled} fill="var(--green)" opacity="0.2" />
  <path d="M{x(-3)},{y(0)} L{x(0)},{y(0)} L{x(0)},{y(1)} L{x(48)},{y(1)}" fill="none" stroke="var(--blue)" stroke-width="1.8" />
  <path d={claims} fill="none" stroke="var(--orange)" stroke-width="1.8" />
  <line x1={x(0)} x2={x(0)} y1={M.t} y2={300 - M.b} stroke="#555" stroke-dasharray="4 3" />
  <text x={x(0) + 6} y={M.t + 12} fill="var(--ink)">Discovery: IBNR set from logged days</text>
  {#if half >= 0}<circle cx={x(half)} cy={y(G[half])} r="3.5" fill="var(--orange)" /><text x={x(half) + 8} y={y(G[half]) + 16} fill="var(--ink)">half filed by month {half}</text>{/if}
  {#if t !== null}
    <line x1={x(tt)} x2={x(tt)} y1={M.t} y2={300 - M.b} stroke="var(--navy)" stroke-width="1.4" />
    <text x={x(tt) + (tt > 36 ? -6 : 6)} y={300 - M.b - 8} text-anchor={tt > 36 ? 'end' : 'start'} fill="var(--navy)" font-weight="600">t = {t.toFixed(t % 1 ? 1 : 0)} months</text>
  {/if}
  <text x={(M.l + 640 - M.r) / 2} y="294" text-anchor="middle" fill="var(--muted)">Months after the attack is discovered</text>
</ChartFrame>
