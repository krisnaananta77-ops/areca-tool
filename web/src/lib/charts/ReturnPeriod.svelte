<script lang="ts">
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line, curveMonotoneX } from 'd3-shape';
  import ChartBox from '../ui/ChartBox.svelte';
  import { Glide } from './tw.svelte';
  import { num } from '../fmt';
  import { varAt } from '../domain';
  import { vp } from '../state/viewport.svelte';
  type S = { name: string; color: string; width: number; sorted: ArrayLike<number>; strong?: boolean };
  let { series, appetiteM }: { series: S[]; appetiteM: number } = $props();
  const W = $derived(vp.phone ? 360 : 760), H = $derived(vp.phone ? 320 : 380);
  const M = $derived({ l: 34, r: vp.phone ? 10 : 150, t: 16, b: 36 });
  const N = 41, RP = Array.from({ length: N }, (_, i) => 2 * Math.pow(250, i / (N - 1)));
  const g = new Glide(4 * N + 2);
  $effect(() => {
    const flat = series.flatMap((s) => RP.map((r) => varAt(s.sorted, 1 - 1 / r) / 1e6));
    const top = Math.max(appetiteM * 1.35, ...series.map((s) => varAt(s.sorted, 1 - 1 / 500) / 1e6)) * 1.06;
    g.set([...flat, appetiteM, top]);
  });
  const x = $derived(scaleLog().domain([2, 500]).range([M.l, W - M.r]));
  const y = $derived(scaleLinear().domain([0, g.v[4 * N + 1] || 1]).range([H - M.b, M.t]));
  const path = (k: number) => line<number>().x((_, i) => x(RP[i])).y((_, i) => y(g.v[k * N + i])).curve(curveMonotoneX)(RP) ?? '';
  const labels = $derived.by(() => {
    const L = series.map((s, k) => ({ s, y: y(g.v[k * N + N - 1]) })).sort((a, b) => a.y - b.y);
    for (let i = 1; i < L.length; i++) if (L[i].y - L[i - 1].y < 18) L[i].y = L[i - 1].y + 18;
    return L;
  });
  const ticks = $derived(y.ticks(4));
  const rows = $derived([10, 100, 200].map((r) => [`1 in ${r}`, ...series.map((s) => num(varAt(s.sorted, 1 - 1 / r) / 1e6, 1))]));
</script>
<ChartBox w={W} h={H} label="Yearly AI loss after the per-claim layer against return period, log scale, for each model and for M2 after the cover. The risk appetite is USD {num(appetiteM, 2)} million." headers={['Return period', ...series.map((s) => `${s.name} (USD M)`)]} {rows}>
  {#each ticks as t}<line class={t ? 'gl' : 'zl'} x1={M.l} x2={W - M.r} y1={y(t)} y2={y(t)} /><text class="tk" x={M.l - 8} y={y(t) + 4} text-anchor="end">{num(t)}</text>{/each}
  {#each [2, 10, 100, 500] as t}<text class="tk" x={x(t)} y={H - M.b + 22} text-anchor="middle">1 in {t}</text>{/each}
  <rect x={M.l} y={y(g.v[4 * N])} width={W - M.r - M.l} height={Math.max(0, y(0) - y(g.v[4 * N]))} fill="var(--ok)" opacity="0.07" />
  <line x1={M.l} x2={W - M.r} y1={y(g.v[4 * N])} y2={y(g.v[4 * N])} stroke="var(--warn)" stroke-width="1.5" stroke-dasharray="6 5" />
  <text class="lb" style="fill:var(--warn)" x={M.l + 8} y={y(g.v[4 * N]) - 8}>Risk appetite {num(g.v[4 * N], 1)}</text>
  {#each series as s, k}<path class="draw" style="--d:{k * 180}ms" pathLength="1" d={path(k)} fill="none" stroke={s.color} stroke-width={s.width} stroke-linecap="round" />{/each}
  {#if !vp.phone}
    {#each labels as l}
      <circle cx={W - M.r + 12} cy={l.y} r="4" fill={l.s.color} />
      <text class="lb" style={l.s.strong ? 'fill:var(--c-ink);font-weight:700' : ''} x={W - M.r + 22} y={l.y + 4}>{l.s.name}</text>
    {/each}
  {/if}
</ChartBox>
