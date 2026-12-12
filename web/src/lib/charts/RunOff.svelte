<script lang="ts">
  import { scaleBand, scaleLinear } from 'd3-scale';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num } from '../fmt';
  import type { RunoffRow } from '../domain';
  let { rows: ro }: { rows: RunoffRow[] } = $props();
  const M = { l: 52, r: 12, t: 16, b: 40 };
  const x = $derived(scaleBand<string>().domain(ro.map((r) => String(r.year_end))).range([M.l, 640 - M.r]).padding(0.25));
  const ymax = $derived(Math.max(...ro.map((r) => r.ibnr + r.rbns)) / 1e6);
  const y = $derived(scaleLinear().domain([0, ymax * 1.1]).nice().range([300 - M.b, M.t]));
  const tbl = $derived(ro.map((r) => [r.year_end, num(r.ibnr / 1e6, 2), num(r.rbns / 1e6, 2), num(r.paid / 1e6, 2), num(r.ibnr_pct, 1) + '%']));
</script>

<ChartFrame title="Run-off of one policy year: IBNR and RBNS by year-end" desc="Stacked bars of IBNR and RBNS in USD million at each year-end after the policy year. IBNR is 58 percent at year-end 1 and zero from year-end 4. RBNS peaks at USD 0.78M at year-end 3." headers={['Year-end', 'IBNR (USD M)', 'RBNS (USD M)', 'Paid (USD M)', 'IBNR share of ultimate']} rows={tbl}>
  {#snippet legend()}<span><i style="background:var(--green)"></i> IBNR</span><span><i style="background:var(--blue)"></i> RBNS</span>{/snippet}
  {#each y.ticks(5) as t}<line x1={M.l} x2={640 - M.r} y1={y(t)} y2={y(t)} stroke="var(--grid)" /><text x={M.l - 6} y={y(t) + 4} text-anchor="end" fill="var(--muted)">{num(t, 1)}</text>{/each}
  {#each ro as r}
    {@const xx = x(String(r.year_end)) ?? 0}
    <rect x={xx} y={y(r.rbns / 1e6)} width={x.bandwidth()} height={y(0) - y(r.rbns / 1e6)} fill="var(--blue)" />
    <rect x={xx} y={y((r.rbns + r.ibnr) / 1e6)} width={x.bandwidth()} height={y(r.rbns / 1e6) - y((r.rbns + r.ibnr) / 1e6)} fill="var(--green)" />
    <text x={xx + x.bandwidth() / 2} y={300 - M.b + 16} text-anchor="middle" fill="var(--muted)">{r.year_end}</text>
  {/each}
  <text x={(M.l + 640 - M.r) / 2} y="294" text-anchor="middle" fill="var(--muted)">Year-end after the policy year</text>
  <text x="12" y="150" transform="rotate(-90 12 150)" text-anchor="middle" fill="var(--muted)">USD million</text>
</ChartFrame>
