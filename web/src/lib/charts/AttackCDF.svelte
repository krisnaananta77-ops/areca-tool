<script lang="ts">
  import { scaleLinear, scaleLog } from 'd3-scale';
  import { line } from 'd3-shape';
  import ChartFrame from '../ui/ChartFrame.svelte';
  import { num, pct } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  let { days, rate, m0 }: { days: ArrayLike<number>; rate: number; m0: number } = $props();
  const W = $derived(vp.phone ? 340 : 500), H = 300;
  const M = { l: 40, r: 10, t: 12, b: 28 };
  const cum = $derived.by(() => { const c = new Float64Array(days.length + 1); for (let i = 0; i < days.length; i++) c[i + 1] = c[i] + days[i]; return c; });
  function count(xM: number) {
    const d = (xM * 1e6) / rate; let lo = 0, hi = days.length;
    while (lo < hi) { const mid = (lo + hi) >> 1; if (days[mid] <= d) lo = mid + 1; else hi = mid; }
    return lo;
  }
  const grid = Array.from({ length: 121 }, (_, i) => 1e-3 * Math.pow(30000, i / 120));
  const sa = (xM: number) => count(xM) / days.length, sd = (xM: number) => cum[count(xM)] / cum[days.length];
  const x = $derived(scaleLog().domain([1e-3, 30]).range([M.l, W - M.r]));
  const y = scaleLinear().domain([0, 1.03]).range([H - M.b, M.t]);
  const la = $derived(line<number>().x((g) => x(g)).y((g) => y(sa(g)))(grid) ?? '');
  const ld = $derived(line<number>().x((g) => x(g)).y((g) => y(sd(g)))(grid) ?? '');
  const aM0 = $derived(sa(m0)), dM0 = $derived(sd(m0));
  const rows = $derived([0.01, 0.1, m0, 1, 10].map((g) => [num(g, 3), pct(sa(g), 0), pct(sd(g), 0)]));
  const lx = $derived(Math.max(M.l + 4, x(m0) - 8));
</script>

<ChartFrame kicker="Figure 4" title="Most attacks are small, a few hold the harm" w={W} h={H}
  desc="Cumulative share of attacks and of harmful hospital-days against the IBNR of one attack, log axis. {pct(aM0, 0)} of attacks fall below the M0 reserve of USD {num(m0, 2)}M but only {pct(dM0, 0)} of harmful days."
  caption="IBNR for one attack at year-end, USD M, log scale. {num(days.length)} simulated attacks, e = 2%." headers={['IBNR per attack (USD M)', 'Share of attacks', 'Share of harmful days']} {rows}>
  {#snippet legend()}<span><u style="background:var(--blue)"></u>Share of attacks</span><span><u style="background:var(--orange)"></u>Share of harmful days</span>{/snippet}
  {#each [0, 0.5, 1] as g}
    <line class={g === 0 ? 'zl' : 'gl'} x1={M.l} x2={W - M.r} y1={y(g)} y2={y(g)} /><text class="tk" x={M.l - 6} y={y(g) + 4} text-anchor="end">{g * 100}%</text>
  {/each}
  {#each [0.001, 0.01, 0.1, 1, 10] as t}<text class="tk" x={x(t)} y={H - M.b + 16} text-anchor="middle">{t}</text>{/each}
  <path d={la} fill="none" stroke="var(--blue)" stroke-width="2" /><path d={ld} fill="none" stroke="var(--orange)" stroke-width="2" />
  <line x1={x(m0)} x2={x(m0)} y1={M.t} y2={H - M.b} stroke="var(--ink-2)" stroke-dasharray="3 2" />
  <circle cx={x(m0)} cy={y(aM0)} r="3" fill="var(--blue)" /><circle cx={x(m0)} cy={y(dM0)} r="3" fill="var(--orange)" />
  <text class="an" x={x(m0) - 6} y={y(aM0) - 8} text-anchor="end">{pct(aM0, 0)} of attacks below</text>
  <text class="an" x={x(m0) + 6} y={y(0.28)}>M0: USD {num(m0, 2)}M</text><text class="an" x={x(m0) + 6} y={y(0.28) + 13}>per attack</text>
  <text class="an" x={lx} y={y(dM0) - 8} text-anchor="end">but only {pct(dM0, 0)} of days</text>
</ChartFrame>
