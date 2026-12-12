<script lang="ts">
  import { data, ensure, scenario } from '../lib/data/store.svelte';
  import { params } from '../lib/state/params.svelte';
  import { N_AI, ORDINARY_LOSS, premium, premiumFromMeta, expectedGrossPerHospital, varAt, tvar99 } from '../lib/domain';
  import OutputCard from '../lib/ui/OutputCard.svelte';
  import PaperBadge from '../lib/ui/PaperBadge.svelte';
  import Disclosure from '../lib/ui/Disclosure.svelte';
  import Waterfall from '../lib/charts/Waterfall.svelte';
  import { usd, pct, num, eLabel } from '../lib/fmt';

  const idP = $derived(`M2_e${params.e}_c${params.cp}`);
  const idS = (m: string) => `${m}_e${params.e}_c${params.cs}`;
  $effect(() => { void ensure([idP, idS('M0'), idS('IND'), idS('M2')]); });

  const R = $derived(data.arrays[idP]);
  const meta = $derived(scenario(idP));
  const b = $derived(R && meta ? premium(R, meta, params.att * 1e6, params.lim * 1e6, params.k, params.th, true, N_AI) : null);
  const gross = $derived(meta ? expectedGrossPerHospital(meta, N_AI) : 0);
  const appetite = $derived(params.app * ORDINARY_LOSS);

  const t2 = $derived.by(() => {
    return (['M0', 'IND', 'M2'] as const).map((m) => {
      const mp = scenario(`${m}_e${params.e}_c${params.cp}`), Rs = data.arrays[idS(m)];
      if (!mp || !Rs || !b) return null;
      const p = m === 'M2' ? b.premium : premiumFromMeta(mp, params.k, params.th, N_AI);
      const v = varAt(Rs, 0.99);
      return { m, p, nc: mp.p_no_claim, v: v / 1e6, t: tvar99(Rs) / 1e6, need: v > appetite };
    });
  });
  const name = { M0: 'M0', IND: 'Independent', M2: 'M2' } as const;
  const T9 = { M0: ['m0_premium', 'm0_no_claim', 'm0_var99', 'm0_tvar99'], IND: ['indep_premium', 'indep_no_claim', 'indep_var99', 'indep_tvar99'], M2: ['m2_premium', '', 'table2_m2_var99', 'table2_m2_tvar99'] } as const;
  const parts = $derived(b ? [
    ['Loss kept', b.kept, 'fig2_kept'], ['Layer expected', b.pcExpected, 'fig2_perclaim_expected'], ['Layer margin', b.pcMargin, 'fig2_perclaim_margin'],
    ['Aggregate cover', b.aggregate, 'fig2_aggregate_cover'], ['Expenses', b.expenses, 'fig2_expenses'], ['Premium', b.premium, 'premium_e2_c118'],
  ] as [string, number, string][] : []);
</script>

<section aria-labelledby="h-pricing">
  <h2 id="h-pricing">Premium per AI hospital, e = {eLabel(params.e)}, c = {params.cp}</h2>
  {#if b && meta}
    <div class="grid4 section">
      <OutputCard label="Premium per AI hospital" value={usd(b.premium)} check="premium_e2_c118" paperValue={b.premium} sub="Eq. (22), both covers costed at c = {params.cp}" />
      <OutputCard label="Expected gross loss per AI hospital" value={usd(gross)} check="expected_gross_per_hosp_e2" paperValue={gross} />
      <OutputCard label="Premium as share of ordinary malpractice loss" value={pct((b.premium * N_AI) / ORDINARY_LOSS, 2)} sub="Paper: 0.34% at the defaults" />
      <OutputCard label="Premium over expected gross loss" value={`${(b.premium / gross).toFixed(1)}×`} sub="Paper: 2.3× at the defaults" />
    </div>
    <div class="section"><Waterfall {b} expectedGross={gross} /></div>
    <div class="section card">
      <h3>Build-up (USD per AI hospital)</h3>
      <table><thead><tr><th scope="col">Part</th><th scope="col">Value</th><th scope="col">Check</th></tr></thead>
        <tbody>{#each parts as [n, v, c]}<tr><td>{n}</td><td>{num(v)}</td><td><PaperBadge check={c} value={v} /></td></tr>{/each}</tbody></table>
    </div>
    <div class="section"><Disclosure summary="Show formula">
      <p>P = ( E[A<sub>ret</sub>] + Σ<sub>ℓ</sub> ( E[R<sub>ℓ</sub>] + k · SD[R<sub>ℓ</sub>] ) ) / ( n<sub>AI</sub> · (1 − θ) )   (Eq. 22)</p>
      <p>A<sub>ret</sub> is the loss kept after both covers. R<sub>ℓ</sub> is the recovery from layer ℓ: the USD 20M xs 5M per-claim layer and the annual aggregate cover. n<sub>AI</sub> = 499, θ = {pct(params.th)} expenses, k = {pct(params.k, 0)} reinsurer margin (share of the SD of the recovery).</p>
    </Disclosure></div>
    <div class="section">
      <h2>Table 2: conventional and clustered models, e = {eLabel(params.e)}</h2>
      <div class="card" style="overflow-x:auto">
        <table><thead><tr><th scope="col">Measure</th>{#each t2 as r}{#if r}<th scope="col">{name[r.m]}</th>{/if}{/each}</tr></thead>
          <tbody>
            <tr><td>Premium per AI hospital (USD, c = {params.cp})</td>{#each t2 as r}{#if r}<td>{num(r.p)} <br /><PaperBadge check={T9[r.m][0]} value={r.p} /></td>{/if}{/each}</tr>
            <tr><td>Years with no AI claim</td>{#each t2 as r}{#if r}<td>{pct(r.nc, 0)} <br />{#if T9[r.m][1]}<PaperBadge check={T9[r.m][1]} value={r.nc} />{:else}<PaperBadge check="table2_m2_no_claim_share" value={r.nc} />{/if}</td>{/if}{/each}</tr>
            <tr><td>VaR<sub>99</sub> after per-claim layer, c = {params.cs} (USD M)</td>{#each t2 as r}{#if r}<td>{num(r.v, 1)} <br /><PaperBadge check={T9[r.m][2]} value={r.v} /></td>{/if}{/each}</tr>
            <tr><td>TVaR<sub>99</sub> (USD M)</td>{#each t2 as r}{#if r}<td>{num(r.t, 1)} <br /><PaperBadge check={T9[r.m][3]} value={r.t} /></td>{/if}{/each}</tr>
            <tr><td>Aggregate cover needed (VaR<sub>99</sub> above USD {num(appetite / 1e6, 2)}M)</td>{#each t2 as r}{#if r}<td>{r.need ? 'Yes' : 'No'}</td>{/if}{/each}</tr>
          </tbody></table>
        <p class="note" style="margin-top:8px">M0 books every eligible US attack as one claim on this insurer, its most favorable reading. M0 and Independent are priced without the aggregate cover; M2 with it.</p>
      </div>
    </div>
  {:else}
    <p class="muted section" role="status">Loading the simulation outputs…</p>
  {/if}
</section>
