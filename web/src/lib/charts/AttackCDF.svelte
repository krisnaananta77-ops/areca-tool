<script lang="ts">
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line, curveMonotoneX } from 'd3-shape';
  import ChartBox from '../ui/ChartBox.svelte';
  import { Glide } from './tw.svelte';
  import { num, pct } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  let { days, rate, m0 }: { days: ArrayLike<number>; rate: number; m0: number } = $props();
  const W = $derived(vp.phone ? 360 : 620), H = 320, M = { l: 40, r: 14, t: 16, b: 36 };
  const N = 90, grid = Array.from({ length: N }, (_, i) => 1e-3 * Math.pow(30000, i / (N - 1)));
  const cum = $derived.by(() => { const c = new Float64Array(days.length + 1); for (let i = 0; i < days.length; i++) c[i + 1] = c[i] + days[i]; return c; });
  function count(xM: number) { const d = (xM * 1e6) / rate; let lo = 0, hi = days.length; while (lo < hi) { const m = (lo + hi) >> 1; if (days[m] <= d) lo = m + 1; else hi = m; } return lo; }
  const sa = (xM: number) => count(xM) / days.length, sd = (xM: number) => cum[count(xM)] / cum[days.length];
  const g = new Glide(2 * N + 3);
  $effect(() => { g.set([...grid.map(sa), ...grid.map(sd), sa(m0), sd(m0), m0]); });
  const x = $derived(scaleLog().domain([1e-3, 30]).range([M.l, W - M.r]));
  const y = scaleLinear().domain([0, 1.04]).range([H - M.b, M.t]);
  const mk = (o: number) => line<number>().x((_, i) => x(grid[i])).y((_, i) => y(g.v[o + i])).curve(curveMonotoneX)(grid) ?? '';
  const la = $derived(mk(0)), ld = $derived(mk(N));
  const aM0 = $derived(g.v[2 * N]), dM0 = $derived(g.v[2 * N + 1]), xm = $derived(x(Math.max(g.v[2 * N + 2], 1e-3)));
  const rows = $derived([0.01, 0.1, m0, 1, 10].map((v) => [num(v, 3), pct(sa(v), 0), pct(sd(v), 0)]));
</script>
<ChartBox w={W} h={H} label="Cumulative share of attacks and of harmful days against the IBNR of one attack, log scale. {pct(sa(m0), 0)} of attacks are below the one-claim reserve of USD {num(m0, 2)}M but they hold only {pct(sd(m0), 0)} of harmful days." headers={['IBNR per attack (USD M)', 'Share of attacks', 'Share of harmful days']} {rows}>
  {#each [0, 0.5, 1] as v}<line class={v ? 'gl' : 'zl'} x1={M.l} x2={W - M.r} y1={y(v)} y2={y(v)} /><text class="tk" x={M.l - 8} y={y(v) + 4} text-anchor="end">{v * 100}%</text>{/each}
  {#each [0.001, 0.01, 0.1, 1, 10] as v}<text class="tk" x={x(v)} y={H - M.b + 22} text-anchor="middle">{v < 1 ? `$${v * 1000}k` : `$${v}M`}</text>{/each}
  <line class="fade" style="--d:600ms" x1={xm} x2={xm} y1={M.t} y2={H - M.b} stroke="var(--c-muted)" stroke-dasharray="2 5" stroke-linecap="round" stroke-width="1.5" />
  <path class="draw" pathLength="1" d={la} fill="none" stroke="var(--blue)" stroke-width="3" stroke-linecap="round" />
  <path class="draw" style="--d:300ms" pathLength="1" d={ld} fill="none" stroke="var(--orange)" stroke-width="3" stroke-linecap="round" />
  <g class="fade" style="--d:1300ms">
    <circle cx={xm} cy={y(aM0)} r="5.5" fill="var(--blue)" stroke="var(--tile)" stroke-width="2" />
    <circle cx={xm} cy={y(dM0)} r="5.5" fill="var(--orange)" stroke="var(--tile)" stroke-width="2" />
    <text class="lb" x={xm - 12} y={y(aM0) - 10} text-anchor="end"><tspan style="font-weight:700">{pct(aM0, 0)}</tspan> of attacks</text>
    <text class="lb" x={xm + 12} y={y(dM0) - 8}><tspan style="font-weight:700">{pct(dM0, 0)}</tspan> of harmful days</text>
    <text class="tk" x={xm + 8} y={M.t + 12}>one-claim reserve</text>
  </g>
</ChartBox>
