<script lang="ts">
  import { data, ensure, scenario } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { coverStats, premium, N_AI, ORDINARY_LOSS, capitalFreed, capitalWorth } from '../lib/domain';
  import OutputCard from '../lib/ui/OutputCard.svelte';
  import PaperBadge from '../lib/ui/PaperBadge.svelte';
  import ReturnPeriod from '../lib/charts/ReturnPeriod.svelte';
  import { usdM, pct, num, eLabel } from '../lib/fmt';

  const ids = $derived({ m2: `M2_e${params.e}_c${params.cs}`, m0: `M0_e${params.e}_c${params.cs}`, ind: `IND_e${params.e}_c${params.cs}`, p: `M2_e${params.e}_c${params.cp}` });
  $effect(() => { void ensure([ids.m2, ids.m0, ids.ind, ids.p]); });
  const appetite = $derived(params.app * ORDINARY_LOSS);
  const R = $derived(data.arrays[ids.m2]);
  const att = $derived(params.att * 1e6), lim = $derived(params.lim * 1e6);
  const cur = $derived(R ? coverStats(R, att, lim, params.k, appetite) : null);
  const none = $derived(R ? coverStats(R, 1e18, 0, params.k, appetite) : null);
  const rows = $derived(R ? [
    { key: 'none', label: 'None', s: none! }, { key: 'cur', label: `Current: ${params.lim} xs ${params.att} aggregate`, s: cur! },
    { key: '5xs17', label: '5 xs 17 aggregate', s: coverStats(R, 17e6, 5e6, params.k, appetite) },
    { key: '10xs17', label: '10 xs 17 aggregate', s: coverStats(R, 17e6, 10e6, params.k, appetite) },
    { key: '20xs17', label: '20 xs 17 aggregate', s: coverStats(R, 17e6, 20e6, params.k, appetite) },
  ] : []);
  const freed = $derived(cur && none ? capitalFreed(none.var99, cur.var99) : 0);
  const worth = $derived(capitalWorth(freed, params.coc));
  const pr = $derived(data.arrays[ids.p] && scenario(ids.p) ? premium(data.arrays[ids.p], scenario(ids.p)!, att, lim, params.k, params.th, true, N_AI).premium : 0);
  const passes = $derived(cur ? cur.var99 <= appetite : false);
  const series = $derived(data.arrays[ids.m0] && data.arrays[ids.ind] && R && cur ? [
    { name: 'M0', color: '#999999', sorted: data.arrays[ids.m0] },
    { name: 'Independent', color: 'var(--green)', sorted: data.arrays[ids.ind] },
    { name: 'M2 before cover', color: 'var(--orange)', sorted: R },
    { name: 'M2 after current cover', color: 'var(--navy)', sorted: cur.net },
  ] : null);
  const isPaperCover = $derived(params.att === 17 && params.lim === 5);
</script>

<section aria-labelledby="h-re">
  <h2 id="h-re">Reinsurance at the stress case, e = {eLabel(params.e)}, c = {params.cs}</h2>
  {#if cur && none}
    <div class="grid4 section">
      <OutputCard label="Net VaR₉₉ vs risk appetite" value={usdM(cur.var99, 1)} status={passes ? 'pass' : 'fail'}
        sub={`${passes ? 'Within' : 'Above'} the appetite of ${usdM(appetite, 2)}`} check="table3_5xs17_var99" paperValue={cur.var99 / 1e6} />
      <OutputCard label="TVaR₉₉ (net)" value={usdM(cur.tvar99, 1)} check="table3_5xs17_tvar99" paperValue={cur.tvar99 / 1e6} />
      <OutputCard label="1-in-200 net loss" value={usdM(cur.var995, 1)} check="var995_5xs17" paperValue={cur.var995 / 1e6} />
      <OutputCard label="Years over appetite" value={pct(cur.over, 2)} check="table3_5xs17_over" paperValue={cur.over} />
      <OutputCard label="Cover price a year" value={usdM(cur.price, 2)} sub="expected recovery + k × SD" check="cover_price_c136" paperValue={cur.price / 1e6} />
      <OutputCard label="Reinsurer margin a year" value={usdM(cur.margin, 3)} check="table3_5xs17_margin" paperValue={cur.margin / 1e6} />
      <OutputCard label="Cover pays one year in" value={cur.paysOneIn > 1e6 ? 'never' : num(cur.paysOneIn, 0)} check="cover_pays_1_in" paperValue={cur.paysOneIn} />
      <OutputCard label="Capital freed (VaR₉₉ held)" value={usdM(freed, 1)} sub="worth {usdM(worth, 2)} a year at {pct(params.coc, 0)}" check="capital_freed" paperValue={freed / 1e6} />
    </div>
    {#if !isPaperCover}<p class="note">The paper's badges refer to the 5 xs 17 cover; they read “changed” for other settings.</p>{/if}
    {#if pr}<p class="note">Premium per AI hospital with this cover, c = {params.cp}: USD {num(pr)}. Margin share of premium: {pct((cur.margin * 1) / (pr * N_AI), 1)} <PaperBadge check="margin_share_of_premium" value={cur.margin / (pr * N_AI)} /></p>{/if}

    <div class="section">
      <h2>Table 3: reinsurance options (USD M)</h2>
      <div class="card" style="overflow-x:auto">
        <table><thead><tr><th scope="col">Cover added</th><th scope="col">Margin</th><th scope="col">VaR₉₉</th><th scope="col">TVaR₉₉</th><th scope="col">Over</th></tr></thead>
          <tbody>
            {#each rows as r}
              {@const tag = r.key === 'cur' ? '' : r.key}
              <tr class:cur={r.key === 'cur'}>
                <td>{r.label}</td>
                <td>{num(r.s.margin / 1e6, 3)} {#if tag}<br /><PaperBadge check={`table3_${tag}_margin`} value={r.s.margin / 1e6} />{/if}</td>
                <td>{num(r.s.var99 / 1e6, 1)} {#if tag}<br /><PaperBadge check={`table3_${tag}_var99`} value={r.s.var99 / 1e6} />{/if}</td>
                <td>{num(r.s.tvar99 / 1e6, 1)} {#if tag}<br /><PaperBadge check={`table3_${tag}_tvar99`} value={r.s.tvar99 / 1e6} />{/if}</td>
                <td>{pct(r.s.over, 2)} {#if tag}<br /><PaperBadge check={`table3_${tag}_over`} value={r.s.over} />{/if}</td>
              </tr>
            {/each}
            <tr class="static"><td>10 xs 15 per attack <span class="note">(from the paper; per-attack covers need attack-level data and are not recomputed here)</span></td><td>0.274</td><td>15.9</td><td>25.6</td><td>0.65%</td></tr>
          </tbody></table>
        <p class="note" style="margin-top:8px">Over: share of years above the appetite. Margin: reinsurer's margin a year (k × SD of the recovery).</p>
      </div>
    </div>
    <div class="section">
      {#if series}<ReturnPeriod {series} appetiteM={appetite / 1e6} />{:else}<p class="muted" role="status">Loading comparison models…</p>{/if}
    </div>
    <p class="note section">At e = 25% the cheapest cover that passes in the paper is USD 100M xs 17.5M (margin USD 3.3M a year).</p>
  {:else}
    <p class="muted section" role="status">Loading the simulation outputs…</p>
  {/if}
</section>

<style>
  tr.cur td { background: #eef3fb; }
  tr.static td { color: var(--muted); }
</style>
