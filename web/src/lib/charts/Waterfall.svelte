<script lang="ts">
  import { scaleBand, scaleLinear } from 'd3-scale';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  import type { PremiumBreakdown } from '../domain';
  let { b, expectedGross }: { b: PremiumBreakdown; expectedGross: number } = $props();
  const W = $derived(vp.phone ? 340 : 720), H = 300;
  const M = $derived({ l: vp.phone ? 40 : 44, r: 8, t: 20, b: 32 });
  const names = $derived(vp.phone ? ['Kept', 'Layer', 'Margin', 'Agg.', 'Exp.', 'Total'] : ['Loss kept', 'Layer exp.', 'Layer margin', 'Agg. cover', 'Expenses', 'Premium']);
  const bars = $derived([
    { v: b.kept, c: 'var(--blue)' }, { v: b.pcExpected, c: 'var(--blue)' }, { v: b.pcMargin, c: 'var(--orange)' },
    { v: b.aggregate, c: 'var(--orange)' }, { v: b.expenses, c: 'var(--green)' },
  ]);
  const x = $derived(scaleBand<number>().domain([0, 1, 2, 3, 4, 5]).range([M.l, W - M.r]).padding(0.5));
  const ymax = $derived(Math.ceil((Math.max(b.premium, expectedGross) * 1.1) / 2000) * 2000);
  const y = $derived(scaleLinear().domain([0, ymax]).range([H - M.b, M.t]));
  const steps = $derived.by(() => { let base = 0; return bars.map((q) => { const s = { ...q, y0: base, y1: base + q.v }; base += q.v; return s; }); });
  const rows = $derived([...names.slice(0, 5).map((n, i) => [n, num(bars[i].v)]), ['Premium', num(b.premium)], ['Expected gross loss', num(expectedGross)]]);
  const tl = $derived(y.ticks(3));
</script>

<ChartFrame kicker="Figure 2" title="Where the {num(b.premium).replace(/^/, 'USD ')} comes from" w={W} h={H}
  desc="Waterfall: loss kept, per-claim layer expected claims, layer margin, aggregate cover and expenses add up to the premium per AI hospital, with a dotted line at the expected gross loss of {num(expectedGross)}."
  caption="USD per AI hospital a year." headers={['Item', 'USD per AI hospital']} {rows}>
  {#snippet legend()}
    <span><i style="background:var(--blue)"></i>{vp.phone ? 'Claims' : 'Expected claims'}</span><span><i style="background:var(--orange)"></i>{vp.phone ? 'Margin and cover' : 'Reinsurance margin and cover'}</span><span><i style="background:var(--green)"></i>Expenses</span>
  {/snippet}
  {#each tl as t}
    <line class={t === 0 ? 'zl' : 'gl'} x1={M.l} x2={W - M.r} y1={y(t)} y2={y(t)} />
    <text class="tk" x={M.l - 6} y={y(t) + 4} text-anchor="end">{num(t)}</text>
  {/each}
  {#each steps as s, i}
    <rect x={x(i)} y={y(s.y1)} width={x.bandwidth()} height={Math.max(0, y(s.y0) - y(s.y1))} fill={s.c} />
    <text class="vl" x={(x(i) ?? 0) + x.bandwidth() / 2} y={y(s.y1) - 5} text-anchor="middle">{num(s.v)}</text>
    {#if i < 4}<line x1={(x(i) ?? 0) + x.bandwidth()} x2={x(i + 1) ?? 0} y1={y(s.y1)} y2={y(s.y1)} stroke="var(--muted)" stroke-width="0.8" />{/if}
  {/each}
  <rect x={x(5)} y={y(b.premium)} width={x.bandwidth()} height={y(0) - y(b.premium)} fill="var(--paper-navy)" />
  <text class="vl" x={(x(5) ?? 0) + x.bandwidth() / 2} y={y(b.premium) - 5} text-anchor="middle" font-weight="600">{num(b.premium)}</text>
  <line x1={M.l} x2={W - M.r} y1={y(expectedGross)} y2={y(expectedGross)} stroke="var(--ink)" stroke-dasharray="1 3" stroke-width="1.2" />
  <text class="tk" style="fill:var(--ink-2)" x={(x(5) ?? 0) - 6} y={y(expectedGross) + 14} text-anchor="end">{vp.phone ? 'exp. loss' : 'expected gross loss'} {num(expectedGross)}</text>
  {#each names as n, i}
    <text class="tk" style="font-family:var(--font-sans)" x={(x(i) ?? 0) + x.bandwidth() / 2} y={H - M.b + 18} text-anchor="middle">{n}</text>
  {/each}
</ChartFrame>
