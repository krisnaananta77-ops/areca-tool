<script lang="ts">
  import { scaleLinear } from 'd3-scale';
  import { line, area } from 'd3-shape';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { pct } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  let { G, t }: { G: number[]; t: number | null } = $props();
  const W = $derived(vp.phone ? 340 : 500), H = 300;
  const M = { l: 40, r: 8, t: 12, b: 28 };
  const x = $derived(scaleLinear().domain([-3, 48]).range([M.l, W - M.r]));
  const y = scaleLinear().domain([0, 1.08]).range([H - M.b, M.t]);
  const pts = $derived(G.slice(0, 49).map((g, i) => [i, g] as [number, number]));
  const filled = $derived(area<[number, number]>().x((d) => x(d[0])).y0((d) => y(d[1])).y1(() => y(1))(pts) ?? '');
  const claims = $derived(line<[number, number]>().x((d) => x(d[0])).y((d) => y(d[1]))(pts) ?? '');
  const half = $derived(G.findIndex((g) => g >= 0.5));
  const tt = $derived(Math.min(Math.max(t ?? 0, 0), 48));
  const rows = $derived([0, 3, 6, 11, 12, 18, 24, 36, 48].map((m) => [m, '100.0%', pct(G[m])]));
</script>

<ChartFrame kicker="Figure 3" title="The reserve is on the books from discovery" w={W} h={H}
  desc="After discovery the Reserve at Discovery line is at 100 percent. The claims-filed-only line rises with the reporting pattern and is half filed by month {half}. The gap is IBNR."
  caption="Months after the attack is discovered." headers={['Months after discovery', 'Reserve at Discovery', 'Claims filed only']} {rows}>
  {#snippet legend()}<span><u style="background:var(--blue)"></u>Reserve at Discovery</span><span><u style="background:var(--orange)"></u>Claims filed only</span><span><i style="background:var(--green)"></i>IBNR</span>{/snippet}
  {#each [0, 0.5, 1] as g}
    <line class={g === 0 ? 'zl' : 'gl'} x1={M.l} x2={W - M.r} y1={y(g)} y2={y(g)} /><text class="tk" x={M.l - 6} y={y(g) + 4} text-anchor="end">{g * 100}%</text>
  {/each}
  {#each [0, 12, 24, 36, 48] as m}<text class="tk" x={x(m)} y={H - M.b + 16} text-anchor="middle">{m}</text>{/each}
  <rect x={x(-0.58)} y={M.t} width={x(0) - x(-0.58)} height={H - M.b - M.t} fill="var(--orange)" opacity="0.18" />
  <path d={filled} fill="var(--green)" opacity="0.16" />
  <path d="M{x(-3)},{y(0)} L{x(0)},{y(0)} L{x(0)},{y(1)} L{x(48)},{y(1)}" fill="none" stroke="var(--blue)" stroke-width="2" />
  <path d={claims} fill="none" stroke="var(--orange)" stroke-width="2" />
  <line x1={x(0)} x2={x(0)} y1={M.t} y2={H - M.b} stroke="var(--ink-2)" stroke-dasharray="3 2" />
  <text class="an" x={x(0) + 8} y={M.t + 40}>Discovery: IBNR set</text><text class="an" x={x(0) + 8} y={M.t + 53}>from logged days</text>
  <text class="an" style="fill:#0a6b46;font-weight:600" x={x(26)} y={y(0.78)} text-anchor="middle">IBNR</text>
  {#if half >= 0}<circle cx={x(half)} cy={y(G[half])} r="3" fill="var(--orange)" /><text class="an" x={x(half) + 12} y={y(G[half]) + 18}>half filed by month {half}</text>{/if}
  {#if t !== null}
    <line x1={x(tt)} x2={x(tt)} y1={M.t} y2={H - M.b} stroke="var(--ink)" stroke-width="1.5" />
    <text class="an" style="font-weight:600" x={x(tt) + (tt > 36 ? -6 : 6)} y={H - M.b - 8} text-anchor={tt > 36 ? 'end' : 'start'}>t = {t.toFixed(t % 1 ? 1 : 0)} months</text>
  {/if}
</ChartFrame>
