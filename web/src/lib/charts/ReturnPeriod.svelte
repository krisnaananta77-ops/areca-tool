<script lang="ts">
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num } from '../fmt';
  import { varAt } from '../domain';
  import { vp } from '../state/viewport.svelte';
  let { series, appetiteM, netLabel }: { series: { name: string; color: string; width: number; sorted: ArrayLike<number>; strong?: boolean }[]; appetiteM: number; netLabel: string } = $props();
  const W = $derived(vp.phone ? 340 : 1040), H = $derived(vp.phone ? 300 : 340);
  const M = $derived({ l: 28, r: vp.phone ? 8 : 150, t: 16, b: 28 });
  const RP = Array.from({ length: 61 }, (_, i) => 2 * Math.pow(250, i / 60));
  const data = $derived(series.map((s) => ({ ...s, pts: RP.map((r) => [r, varAt(s.sorted, 1 - 1 / r) / 1e6] as [number, number]) })));
  const ymax = $derived(Math.max(appetiteM * 1.3, ...data.map((d) => d.pts[d.pts.length - 1][1])) * 1.05);
  const x = $derived(scaleLog().domain([2, 500]).range([M.l, W - M.r]));
  const y = $derived(scaleLinear().domain([0, ymax]).nice().range([H - M.b, M.t]));
  const path = $derived(line<[number, number]>().x((d) => x(d[0])).y((d) => y(d[1])));
  const rows = $derived([2, 5, 10, 20, 50, 100, 200, 500].map((r) => [`${r}`, ...series.map((s) => num(varAt(s.sorted, 1 - 1 / r) / 1e6, 2))]));
  // direct labels at the right end, pushed apart so they do not overlap
  const labels = $derived.by(() => {
    const L = data.map((d) => ({ d, y: y(d.pts[d.pts.length - 1][1]) })).sort((a, b) => a.y - b.y);
    for (let i = 1; i < L.length; i++) if (L[i].y - L[i - 1].y < 15) L[i].y = L[i - 1].y + 15;
    return L;
  });
</script>

<ChartFrame kicker="Tool view · not a paper figure" title="The cover cuts the tail where the clustered model breaks the appetite" w={W} h={H}
  desc="Yearly AI loss after the per-claim layer in USD million against return period on a log axis, for M0, Independent, M2 before cover and M2 after the current cover. The risk appetite is {num(appetiteM, 2)} million."
  caption="Yearly AI loss after the USD 20M xs 5M per-claim layer, USD M. Return period in years, log scale." headers={['Return period (years)', ...series.map((s) => s.name + ' (USD M)')]} {rows}>
  {#snippet legend()}{#if vp.phone}{#each series as s}<span><u style="background:{s.color}"></u>{s.name}</span>{/each}{/if}{/snippet}
  {#each y.ticks(4) as t}
    <line class={t === 0 ? 'zl' : 'gl'} x1={M.l} x2={W - M.r} y1={y(t)} y2={y(t)} />
    <text class="tk" x={M.l - 6} y={y(t) + 4} text-anchor="end">{num(t)}</text>
  {/each}
  {#each [2, 5, 10, 20, 50, 100, 200, 500] as t}<text class="tk" x={x(t)} y={H - M.b + 16} text-anchor="middle">{t}</text>{/each}
  <line x1={x(100)} x2={x(100)} y1={M.t} y2={H - M.b} stroke="var(--rule-2)" />
  <text class="tk" x={x(100) + 5} y={M.t + 8}>1 in 100</text>
  <line x1={M.l} x2={W - M.r} y1={y(appetiteM)} y2={y(appetiteM)} stroke="var(--warn)" stroke-dasharray="3 2" />
  <text class="tk" style="fill:var(--warn)" x={M.l + 6} y={y(appetiteM) - 5}>risk appetite {num(appetiteM, 2)}</text>
  {#each data as d}<path d={path(d.pts) ?? ''} fill="none" stroke={d.color} stroke-width={d.width} />{/each}
  {#if !vp.phone}
    {#each labels as l}
      <line x1={W - M.r + 8} x2={W - M.r + 22} y1={l.y} y2={l.y} stroke={l.d.color} stroke-width={l.d.width} />
      <text class="an2" style={l.d.strong ? 'fill:var(--ink);font-weight:600' : ''} x={W - M.r + 28} y={l.y + 4}>{l.d.strong ? netLabel : l.d.name}</text>
    {/each}
  {/if}
</ChartFrame>
