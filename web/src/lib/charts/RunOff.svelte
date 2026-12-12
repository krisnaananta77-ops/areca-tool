<script lang="ts">
  import { scaleBand, scaleLinear } from 'd3-scale';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  import type { RunoffRow } from '../domain';
  let { rows: ro }: { rows: RunoffRow[] } = $props();
  const W = $derived(vp.phone ? 340 : 1040), H = 280;
  const M = { l: 40, r: 8, t: 12, b: 28 };
  const x = $derived(scaleBand<string>().domain(ro.map((r) => String(r.year_end))).range([M.l, W - M.r]).padding(0.5));
  const ymax = $derived(Math.max(...ro.map((r) => r.ibnr + r.rbns)) / 1e6);
  const y = $derived(scaleLinear().domain([0, ymax * 1.1]).nice().range([H - M.b, M.t]));
  const tbl = $derived(ro.map((r) => [r.year_end, num(r.ibnr / 1e6, 2), num(r.rbns / 1e6, 2), num(r.paid / 1e6, 2), num(r.ibnr_pct, 1) + '%']));
</script>

<ChartFrame kicker="Tool view · not a paper figure" title="IBNR turns into RBNS, then into payments" w={W} h={H}
  desc="Stacked bars of IBNR and RBNS in USD million at each year-end after the policy year. IBNR is 58 percent of incurred at year-end 1 and zero from year-end 4. RBNS peaks at USD 0.78M at year-end 3."
  caption="USD M at each year-end after the policy year, as in the paper's run-off table." headers={['Year-end', 'IBNR (USD M)', 'RBNS (USD M)', 'Paid (USD M)', 'IBNR share of ultimate']} rows={tbl}>
  {#snippet legend()}<span><i style="background:var(--blue)"></i>IBNR</span><span><i style="background:var(--orange)"></i>RBNS</span>{/snippet}
  {#each y.ticks(4) as t}<line class={t === 0 ? 'zl' : 'gl'} x1={M.l} x2={W - M.r} y1={y(t)} y2={y(t)} /><text class="tk" x={M.l - 6} y={y(t) + 4} text-anchor="end">{num(t, 1)}</text>{/each}
  {#each ro as r}
    {@const xx = x(String(r.year_end)) ?? 0}
    <rect x={xx} y={y(r.rbns / 1e6)} width={x.bandwidth()} height={y(0) - y(r.rbns / 1e6)} fill="var(--orange)" />
    <rect x={xx} y={y((r.rbns + r.ibnr) / 1e6)} width={x.bandwidth()} height={y(r.rbns / 1e6) - y((r.rbns + r.ibnr) / 1e6)} fill="var(--blue)" />
    <text class="tk" x={xx + x.bandwidth() / 2} y={H - M.b + 16} text-anchor="middle">{r.year_end}</text>
  {/each}
</ChartFrame>
