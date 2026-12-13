<script lang="ts">
  import { scaleLinear } from 'd3-scale';
  import { line, area, curveMonotoneX } from 'd3-shape';
  import ChartBox from '../ui/ChartBox.svelte';
  import { Glide } from './tw.svelte';
  import { pct } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  let { G, t }: { G: number[]; t: number | null } = $props();
  const W = $derived(vp.phone ? 360 : 620), H = 320, M = { l: 40, r: 12, t: 16, b: 36 };
  const g = new Glide(50);
  $effect(() => { g.set([...G.slice(0, 49), Math.min(Math.max(t ?? 0, 0), 48)]); });
  const x = $derived(scaleLinear().domain([-3, 48]).range([M.l, W - M.r]));
  const y = scaleLinear().domain([0, 1.06]).range([H - M.b, M.t]);
  const pts = $derived(g.v.slice(0, 49).map((v, i) => [i, v] as [number, number]));
  const claims = $derived(line<[number, number]>().x((d) => x(d[0])).y((d) => y(d[1])).curve(curveMonotoneX)(pts) ?? '');
  const gap = $derived(area<[number, number]>().x((d) => x(d[0])).y0((d) => y(d[1])).y1(() => y(1)).curve(curveMonotoneX)(pts) ?? '');
  const half = $derived(G.findIndex((v) => v >= 0.5));
  const rows = $derived([0, 6, 12, 24, 36, 48].map((m) => [m, '100%', pct(G[m])]));
</script>
<ChartBox w={W} h={H} label="Share of an attack's expected AI cost on the books by month after discovery. Reserve at Discovery books all of it at month 0; filed claims reach half by month {half}. The gap is IBNR." headers={['Month', 'Reserve at Discovery', 'Claims filed']} {rows}>
  {#each [0, 0.5, 1] as v}<line class={v ? 'gl' : 'zl'} x1={M.l} x2={W - M.r} y1={y(v)} y2={y(v)} /><text class="tk" x={M.l - 8} y={y(v) + 4} text-anchor="end">{v * 100}%</text>{/each}
  {#each [0, 12, 24, 36, 48] as m}<text class="tk" x={x(m)} y={H - M.b + 22} text-anchor="middle">{m === 0 ? 'Discovery' : `${m} mo`}</text>{/each}
  <path class="fade" style="--d:900ms" d={gap} fill="var(--green)" fill-opacity="0.18" />
  <path class="draw" pathLength="1" d="M{x(-3)},{y(0)} L{x(0)},{y(0)} L{x(0)},{y(1)} L{x(48)},{y(1)}" fill="none" stroke="var(--blue)" stroke-width="3" stroke-linejoin="round" />
  <path class="draw" style="--d:250ms" pathLength="1" d={claims} fill="none" stroke="var(--orange)" stroke-width="3" stroke-linecap="round" />
  <g class="fade" style="--d:1300ms">
    <text class="lb" x={x(30)} y={y(1) - 10} text-anchor="middle" style="fill:var(--blue)">Reserve at Discovery</text>
    <text class="lb" x={x(23)} y={y(0.82)} text-anchor="middle" style="fill:#0a7a52;font-weight:700">IBNR</text>
    {#if half > 0}<circle cx={x(half)} cy={y(G[half])} r="5" fill="var(--orange)" stroke="var(--tile)" stroke-width="2" />
      <text class="lb" x={x(half) + 10} y={y(G[half]) + 20}>Claims filed: half by month {half}</text>{/if}
  </g>
  {#if t !== null}
    <line x1={x(g.v[49])} x2={x(g.v[49])} y1={M.t} y2={H - M.b} stroke="var(--c-ink)" stroke-width="2" />
    <text class="lb" style="font-weight:600" x={x(g.v[49]) + (g.v[49] > 36 ? -8 : 8)} y={M.t + 14} text-anchor={g.v[49] > 36 ? 'end' : 'start'}>month {(t ?? 0).toFixed((t ?? 0) % 1 ? 1 : 0)}</text>
  {/if}
</ChartBox>
