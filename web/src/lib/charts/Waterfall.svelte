<script lang="ts">
  import { scaleBand, scaleLinear } from 'd3-scale';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num } from '../fmt';
  import type { PremiumBreakdown } from '../domain';
  let { b, expectedGross }: { b: PremiumBreakdown; expectedGross: number } = $props();
  const M = { l: 58, r: 12, t: 16, b: 46 };
  const bars = $derived([
    { k: 'Loss kept', v: b.kept, c: 'var(--blue)' }, { k: 'Layer expected', v: b.pcExpected, c: 'var(--blue)' },
    { k: 'Layer margin', v: b.pcMargin, c: 'var(--orange)' }, { k: 'Agg. cover', v: b.aggregate, c: 'var(--orange)' },
    { k: 'Expenses', v: b.expenses, c: 'var(--green)' },
  ]);
  const x = scaleBand<string>().domain(['Loss kept', 'Layer expected', 'Layer margin', 'Agg. cover', 'Expenses', 'Premium']).range([M.l, 640 - M.r]).padding(0.28);
  const y = $derived(scaleLinear().domain([0, Math.max(b.premium, expectedGross) * 1.12]).nice().range([300 - M.b, M.t]));
  const steps = $derived.by(() => { let base = 0; return bars.map((q) => { const s = { ...q, y0: base, y1: base + q.v }; base += q.v; return s; }); });
  const rows = $derived([...bars.map((q) => [q.k, num(q.v)]), ['Premium', num(b.premium)], ['Expected gross loss', num(expectedGross)]]);
</script>

<ChartFrame title="Premium per AI hospital, build-up (paper Figure 2)" desc="Waterfall of loss kept, per-claim layer expected claims, per-claim layer margin, aggregate cover and expenses, adding to the premium, with a dashed line at the expected gross loss." headers={['Item', 'USD per AI hospital']} {rows}>
  {#snippet legend()}
    <span><i style="background:var(--blue)"></i> Expected claims</span><span><i style="background:var(--orange)"></i> Reinsurance margin</span><span><i style="background:var(--green)"></i> Expenses</span>
  {/snippet}
  {#each y.ticks(5) as t}
    <line x1={M.l} x2={640 - M.r} y1={y(t)} y2={y(t)} stroke="var(--grid)" />
    <text x={M.l - 6} y={y(t) + 4} text-anchor="end" fill="var(--muted)">{num(t)}</text>
  {/each}
  {#each steps as s, i}
    <rect x={x(s.k)} y={y(s.y1)} width={x.bandwidth()} height={Math.max(0, y(s.y0) - y(s.y1))} fill={s.c} />
    <text x={(x(s.k) ?? 0) + x.bandwidth() / 2} y={y(s.y1) - 5} text-anchor="middle" fill="var(--ink)">{num(s.v)}</text>
    {#if i < 4}<line x1={(x(s.k) ?? 0) + x.bandwidth()} x2={x(steps[i + 1].k) ?? 0} y1={y(s.y1)} y2={y(s.y1)} stroke="#999" stroke-width="0.7" />{/if}
  {/each}
  <rect x={x('Premium')} y={y(b.premium)} width={x.bandwidth()} height={y(0) - y(b.premium)} fill="var(--navy)" />
  <text x={(x('Premium') ?? 0) + x.bandwidth() / 2} y={y(b.premium) - 5} text-anchor="middle" font-weight="700">{num(b.premium)}</text>
  <line x1={M.l} x2={640 - M.r} y1={y(expectedGross)} y2={y(expectedGross)} stroke="#555" stroke-dasharray="4 3" />
  <text x={(x('Layer margin') ?? 0)} y={y(expectedGross) + 15} fill="var(--ink)">Expected gross loss {num(expectedGross)}</text>
  {#each [...x.domain()] as k}
    <text x={(x(k) ?? 0) + x.bandwidth() / 2} y={300 - M.b + 16} text-anchor="middle" fill="var(--ink)">{k}</text>
  {/each}
  <text x="12" y="150" transform="rotate(-90 12 150)" text-anchor="middle" fill="var(--muted)">USD per AI hospital</text>
</ChartFrame>

<style>
  :global(.legend i) { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; }
</style>
