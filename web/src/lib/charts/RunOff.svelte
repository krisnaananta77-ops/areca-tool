<script lang="ts">
  import { scaleBand, scaleLinear } from 'd3-scale';
  import ChartBox from '../ui/ChartBox.svelte';
  import { Glide } from './tw.svelte';
  import { num } from '../fmt';
  import { vp } from '../state/viewport.svelte';
  import type { RunoffRow } from '../domain';
  let { rows: ro }: { rows: RunoffRow[] } = $props();
  const W = $derived(vp.phone ? 360 : 420), H = 260, M = { l: 6, r: 6, t: 10, b: 32 };
  const n = $derived(Math.min(ro.length, 8));
  const g = new Glide(16);
  $effect(() => { g.set(ro.slice(0, 8).flatMap((r) => [r.ibnr / 1e6, r.rbns / 1e6])); });
  const x = $derived(scaleBand<number>().domain([...Array(n).keys()]).range([M.l, W - M.r]).padding(0.3));
  const ymax = $derived(Math.max(...ro.slice(0, 8).map((r) => (r.ibnr + r.rbns) / 1e6)) * 1.08);
  const y = $derived(scaleLinear().domain([0, ymax]).range([H - M.b, M.t]));
  const tbl = $derived(ro.map((r) => [r.year_end, num(r.ibnr / 1e6, 2), num(r.rbns / 1e6, 2)]));
</script>
<ChartBox w={W} h={H} label="IBNR and RBNS in USD million at each year-end after the policy year. IBNR shrinks to zero by year-end 4 while RBNS peaks at year-end 3." headers={['Year-end', 'IBNR (USD M)', 'RBNS (USD M)']} rows={tbl}>
  <line class="zl" x1={M.l} x2={W - M.r} y1={y(0)} y2={y(0)} />
  {#each Array(n) as _, i}
    {@const bx = x(i) ?? 0}
    {@const ib = g.v[2 * i] ?? 0}{@const rb = g.v[2 * i + 1] ?? 0}
    <g class="grow" style="--d:{150 + i * 90}ms">
      <rect x={bx} y={y(rb)} width={x.bandwidth()} height={Math.max(0, y(0) - y(rb))} rx="4" fill="var(--orange)" />
      <rect x={bx} y={y(rb + ib)} width={x.bandwidth()} height={Math.max(0, y(rb) - y(rb + ib) - (ib > 0.004 ? 2 : 0))} rx="4" fill="var(--blue)" />
    </g>
    <text class="tk" x={bx + x.bandwidth() / 2} y={H - M.b + 20} text-anchor="middle">Y{ro[i].year_end}</text>
  {/each}
</ChartBox>
