<script lang="ts">
  import { scaleBand, scaleLinear } from 'd3-scale';
  import ChartBox from '../ui/ChartBox.svelte';
  import { Glide } from './tw.svelte';
  import { num } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  import type { PremiumBreakdown } from '../domain';
  let { b, gross }: { b: PremiumBreakdown; gross: number } = $props();
  const W = $derived(vp.phone ? 360 : 680), H = 340, M = { l: 8, r: 8, t: 30, b: 44 };
  const names = $derived(vp.phone ? ['Kept', 'Layer', 'Margin', 'Cover', 'Costs', 'Price'] : ['Loss kept', 'Layer loss', 'Layer margin', 'Agg. cover', 'Expenses', 'Premium']);
  const colors = ['var(--blue)', 'var(--blue)', 'var(--orange)', 'var(--orange)', 'var(--green)', 'var(--navy)'];
  const g = new Glide(8);
  $effect(() => { g.set([b.kept, b.pcExpected, b.pcMargin, b.aggregate, b.expenses, b.premium, gross, Math.max(b.premium, gross) * 1.12]); });
  const x = $derived(scaleBand<number>().domain([0, 1, 2, 3, 4, 5]).range([M.l, W - M.r]).padding(0.28));
  const y = $derived(scaleLinear().domain([0, g.v[7] || 1]).range([H - M.b, M.t]));
  const steps = $derived.by(() => { let base = 0; return [0, 1, 2, 3, 4].map((i) => { const s = { y0: base, y1: base + g.v[i] }; base += g.v[i]; return s; }).concat([{ y0: 0, y1: g.v[5] }]); });
  const rows = $derived(names.map((n, i) => [n, num([b.kept, b.pcExpected, b.pcMargin, b.aggregate, b.expenses, b.premium][i])]));
</script>
<ChartBox w={W} h={H} label="Premium build-up per AI hospital, USD: loss kept {num(b.kept)}, per-claim layer loss {num(b.pcExpected)}, layer margin {num(b.pcMargin)}, aggregate cover {num(b.aggregate)}, expenses {num(b.expenses)}, premium {num(b.premium)}; expected gross loss {num(gross)}." headers={['Part', 'USD per AI hospital']} {rows}>
  <line class="zl" x1={M.l} x2={W - M.r} y1={y(0)} y2={y(0)} />
  {#each steps as s, i}
    {@const bx = x(i) ?? 0}
    <rect class="grow" style="--d:{120 + i * 110}ms" x={bx} y={y(s.y1)} width={x.bandwidth()} height={Math.max(2, y(s.y0) - y(s.y1))} rx="6" fill={colors[i]} />
    <text class="vl fade" style="--d:{500 + i * 110}ms" x={bx + x.bandwidth() / 2} y={y(s.y1) - 9} text-anchor="middle">{num(i === 5 ? g.v[5] : g.v[i])}</text>
    <text class="tk fade" style="--d:{300 + i * 60}ms" x={bx + x.bandwidth() / 2} y={H - M.b + 22} text-anchor="middle">{names[i]}</text>
  {/each}
  <g class="fade" style="--d:1100ms">
    <line x1={M.l} x2={(x(5) ?? 0) - 6} y1={y(g.v[6])} y2={y(g.v[6])} stroke="var(--c-ink)" stroke-width="1.5" stroke-dasharray="2 5" stroke-linecap="round" />
    <text class="lb" x={(x(5) ?? 0) - 8} y={y(g.v[6]) + 20} text-anchor="end">{vp.phone ? "exp. loss" : "expected loss"} {num(g.v[6])}</text>
  </g>
</ChartBox>
