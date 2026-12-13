/** Every number on the page, derived once from params and the loaded data. Sections only read from here. */
import { data, ensure, scenario } from './data/store.svelte';
import { params, isDefault } from './state/params.svelte';
import {
  N_AI, ORDINARY_LOSS, premium, premiumFromMeta, expectedGrossPerHospital, varAt, tvar99,
  costPerDay, breakEvenDays, G, kappaAttack, runoffSummary, attackStats, EX, coverStats, capitalFreed, capitalWorth,
} from './domain';
import { paperCheck } from './paper';

export const COVERS = [
  { key: 'none', att: 17, lim: 0, label: 'No cover' },
  { key: '5xs17', att: 17, lim: 5, label: '5 xs 17' },
  { key: '10xs17', att: 17, lim: 10, label: '10 xs 17' },
  { key: '20xs17', att: 17, lim: 20, label: '20 xs 17' },
] as const;

const T9 = {
  M0: ['m0_premium', 'm0_no_claim', 'm0_var99', 'm0_tvar99'],
  IND: ['indep_premium', 'indep_no_claim', 'indep_var99', 'indep_tvar99'],
  M2: ['m2_premium', 'table2_m2_no_claim_share', 'table2_m2_var99', 'table2_m2_tvar99'],
} as const;

/** Keeps the last non-null value, so the page holds the old numbers (and its tiles stay mounted) while new data loads. */
function keep<T>() { let last: T | null = null; return (v: T | null | undefined): T | null => { if (v != null) last = v; return last; }; }
const kB = keep<ReturnType<typeof premium>>(), kModels = keep<{ m: 'M0' | 'IND' | 'M2'; p: number; noClaim: number; var99: number; tvar: number }[]>();
const kCover = keep<ReturnType<typeof coverStats>>(), kNone = keep<ReturnType<typeof coverStats>>(), kAttack = keep<ReturnType<typeof attackStats>>();
const kOptions = keep<{ key: string; att: number; lim: number; label: string; s: ReturnType<typeof coverStats> }[]>(), kMeta = keep<NonNullable<ReturnType<typeof scenario>>>();

class Model {
  // ids
  idP = $derived(`M2_e${params.e}_c${params.cp}`);
  idS = $derived({ M0: `M0_e${params.e}_c${params.cs}`, IND: `IND_e${params.e}_c${params.cs}`, M2: `M2_e${params.e}_c${params.cs}` });
  appetite = $derived(params.app * ORDINARY_LOSS);

  // ---- Price (Eq. 22, Figure 2, Table 2)
  meta = $derived(kMeta(data.arrays[this.idP] ? scenario(this.idP) : null));
  b = $derived(kB(data.arrays[this.idP] && scenario(this.idP)
    ? premium(data.arrays[this.idP], scenario(this.idP)!, params.att * 1e6, params.lim * 1e6, params.k, params.th, true, N_AI) : null));
  gross = $derived(this.meta ? expectedGrossPerHospital(this.meta, N_AI) : 0);
  ratio = $derived(this.b && this.gross ? this.b.premium / this.gross : 0);
  share = $derived(this.b ? (this.b.premium * N_AI) / ORDINARY_LOSS : 0);
  #models = $derived.by(() => {
    if (!this.b) return null;
    const out = (['M0', 'IND', 'M2'] as const).map((m) => {
      const mp = scenario(`${m}_e${params.e}_c${params.cp}`), Rs = data.arrays[this.idS[m]], ms = scenario(this.idS[m]);
      if (!mp || !Rs || !ms) return null;
      const p = m === 'M2' ? this.b!.premium : premiumFromMeta(mp, params.k, params.th, N_AI);
      return { m, p, noClaim: mp.p_no_claim, var99: varAt(Rs, 0.99), tvar: tvar99(Rs) };
    });
    return out.every((x) => x !== null) ? (out as NonNullable<(typeof out)[number]>[]) : null;
  });
  models = $derived(kModels(this.#models));
  underprice = $derived(this.models ? 1 - this.models[0].p / this.models[2].p : 0);
  tailMultiple = $derived(this.models ? this.models[2].var99 / this.models[0].var99 : 0);

  // ---- Reserve (Eq. 24, Figures 3 and 4)
  cRes = $derived(params.cr ?? params.cp);
  D = $derived(params.nh * params.dd);
  single = $derived(params.mode === 'single');
  py = $derived(data.curves?.policy_year[params.pat]);
  kappa = $derived(data.curves && this.py ? (this.single ? kappaAttack(data.curves, params.w, params.pat) : this.py.kappa) : 0);
  gT = $derived(data.curves && this.py ? (this.single ? G(data.curves, params.pat, Math.min(params.t, params.w + 36)) : this.py.G_ye) : 0);
  cost = $derived(this.D * costPerDay(this.cRes));
  ibnr = $derived(Math.max(0, this.cost * (this.kappa - this.gT)));
  m0 = $derived(EX * (this.kappa - this.gT));
  m0Fixed = $derived(this.py ? EX * (this.py.kappa - this.py.G_ye) : 0);
  breakEven = $derived(breakEvenDays(this.cRes));
  attack = $derived(kAttack(data.curves && this.py && data.arrays['attacks'] ? attackStats(data.arrays['attacks'], this.cRes, this.py.kappa, this.py.G_ye) : null));
  runoff = $derived(data.curves ? runoffSummary(data.curves.runoff[params.pat]) : null);

  // ---- Reinsure (Table 3, Section 4.3)
  Rs = $derived(data.arrays[this.idS.M2]);
  cover = $derived(kCover(this.Rs ? coverStats(this.Rs, params.att * 1e6, params.lim * 1e6, params.k, this.appetite) : null));
  none = $derived(kNone(this.Rs ? coverStats(this.Rs, 1e18, 0, params.k, this.appetite) : null));
  options = $derived(kOptions(this.Rs ? COVERS.map((c) => ({ ...c, s: coverStats(this.Rs!, c.lim ? c.att * 1e6 : 1e18, c.lim * 1e6, params.k, this.appetite) })) : null));
  passes = $derived(this.cover ? this.cover.var99 <= this.appetite : false);
  freed = $derived(this.cover && this.none ? capitalFreed(this.none.var99, this.cover.var99) : 0);
  worth = $derived(capitalWorth(this.freed, params.coc));

  // ---- paper reconciliation (meaningful at the paper's defaults)
  checks = $derived.by(() => {
    const c: [string, number][] = [];
    const b = this.b;
    if (b) c.push(['premium_e2_c118', b.premium], ['expected_gross_per_hosp_e2', this.gross], ['fig2_kept', b.kept], ['fig2_perclaim_expected', b.pcExpected],
      ['fig2_perclaim_margin', b.pcMargin], ['fig2_aggregate_cover', b.aggregate], ['fig2_expenses', b.expenses]);
    if (this.models) for (const r of this.models) { const ids = T9[r.m]; [r.p, r.noClaim, r.var99 / 1e6, r.tvar / 1e6].forEach((v, i) => c.push([ids[i], v])); }
    if (data.curves) c.push(['ibnr_example', this.ibnr / 1e6], ['cost_per_day_c118', costPerDay(this.cRes)], ['kappa_avg', this.kappa], ['G_yearend', this.gT],
      ['m0_reserve', this.m0 / 1e6], ['breakeven_days', this.breakEven]);
    if (this.runoff) c.push(['runoff_ibnr_share_ye1', this.runoff.ibnrShareYe1], ['runoff_rbns_peak', this.runoff.rbnsPeak / 1e6]);
    const a = this.attack;
    if (a) c.push(['attacks_below_breakeven', a.shareAttacksBelow], ['days_below_breakeven', a.shareDaysBelow], ['ibnr_median_attack', a.ibnrMedian / 1e6], ['ibnr_mean_attack', a.ibnrMean / 1e6]);
    if (this.options) for (const o of this.options) c.push([`table3_${o.key}_margin`, o.s.margin / 1e6], [`table3_${o.key}_var99`, o.s.var99 / 1e6], [`table3_${o.key}_tvar99`, o.s.tvar99 / 1e6], [`table3_${o.key}_over`, o.s.over]);
    if (this.cover && this.none) c.push(['var995_5xs17', this.cover.var995 / 1e6], ['capital_freed', this.freed / 1e6], ['cover_price_c136', this.cover.price / 1e6], ['cover_pays_1_in', this.cover.paysOneIn]);
    return c;
  });
  ready = $derived(!!(data.arrays[this.idP] && this.#models && this.Rs && data.curves && this.attack && this.options && this.cover));
  mismatches = $derived(this.checks.filter(([id, v]) => { const r = paperCheck(id, v); return r.found && !r.ok; }).map(([id]) => id));
  /** 'paper' = defaults and every figure matches; 'custom' = user changed an input; 'check' = defaults but something differs (a bug). */
  status = $derived<'loading' | 'paper' | 'custom' | 'check'>(!this.ready ? 'loading' : !isDefault() ? 'custom' : this.mismatches.length ? 'check' : 'paper');
}

export const model = new Model();

/** Load what the first screen needs first, then the rest. */
export function loadFor() {
  const p = model.idP, s = model.idS;
  void ensure([p]).then(() => ensure([s.M2])).then(() => ensure([s.M0, s.IND, 'attacks']));
}
