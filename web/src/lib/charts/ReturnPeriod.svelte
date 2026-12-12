<script lang="ts">
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num } from '../fmt';
  import { varAt } from '../domain';
  let { series, appetiteM }: { series: { name: string; color: string; dash?: string; sorted: ArrayLike<number> }[]; appetiteM: number } = $props();
  const M = { l: 52, r: 14, t: 16, b: 40 };
  const RP = Array.from({ length: 61 }, (_, i) => 2 * Math.pow(250, i / 60)); // 2 to 500 years
  const data = $derived(series.map((s) => ({ ...s, pts: RP.map((r) => [r, varAt(s.sorted, 1 - 1 / r) / 1e6] as [number, number]) })));
  const ymax = $derived(Math.max(appetiteM * 1.3, ...data.map((d) => d.pts[d.pts.length - 1][1])) * 1.05);
  const x = scaleLog().domain([2, 500]).range([M.l, 640 - M.r]);
  const y = $derived(scaleLinear().domain([0, ymax]).nice().range([300 - M.b, M.t]));
  const path = $derived(line<[number, number]>().x((d) => x(d[0])).y((d) => y(d[1])));
  const tableRps = [2, 5, 10, 20, 50, 100, 200, 500];
  const rows = $derived(tableRps.map((r) => [`${r}`, ...series.map((s) => num(varAt(s.sorted, 1 - 1 / r) / 1e6, 2))]));
</script>

<ChartFrame title="Yearly loss after the per-claim layer, by return period" desc="Loss kept after the per-claim layer, in USD million, against return period on a log axis, for M0, Independent and M2 before and after the current aggregate cover, with the risk appetite and the 100-year marker." headers={['Return period (years)', ...series.map((s) => s.name + ' (USD M)')]} {rows}>
  {#snippet legend()}{#each series as s}<span><i style="background:{s.color}"></i> {s.name}</span>{/each}{/snippet}
  {#each y.ticks(5) as t}
    <line x1={M.l} x2={640 - M.r} y1={y(t)} y2={y(t)} stroke="var(--grid)" /><text x={M.l - 6} y={y(t) + 4} text-anchor="end" fill="var(--muted)">{num(t)}</text>
  {/each}
  {#each [2, 5, 10, 20, 50, 100, 200, 500] as t}
    <text x={x(t)} y={300 - M.b + 16} text-anchor="middle" fill="var(--muted)">{t}</text>
  {/each}
  <line x1={x(100)} x2={x(100)} y1={M.t} y2={300 - M.b} stroke="#999" stroke-dasharray="2 3" />
  <text x={x(100) + 4} y={M.t + 10} fill="var(--muted)">100 years</text>
  <line x1={M.l} x2={640 - M.r} y1={y(appetiteM)} y2={y(appetiteM)} stroke="#555" stroke-dasharray="4 3" />
  <text x={M.l + 6} y={y(appetiteM) - 5} fill="var(--ink)">Risk appetite USD {num(appetiteM, 2)}M</text>
  {#each data as d}<path d={path(d.pts) ?? ''} fill="none" stroke={d.color} stroke-width="1.8" stroke-dasharray={d.dash ?? 'none'} />{/each}
  <text x={(M.l + 640 - M.r) / 2} y="294" text-anchor="middle" fill="var(--muted)">Return period (years, log scale)</text>
  <text x="12" y="150" transform="rotate(-90 12 150)" text-anchor="middle" fill="var(--muted)">USD million</text>
</ChartFrame>
