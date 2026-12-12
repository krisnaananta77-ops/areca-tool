/** One store for every input. Serialised to the URL query; unknown or out-of-range values fall back to defaults. */
export type TabId = 'pricing' | 'reserve' | 'reinsurance' | 'method';
export type Pattern = 'Milliman' | 'Florida';
export interface Params {
  e: number; cp: number; cs: number; k: number; th: number; att: number; lim: number; app: number; coc: number;
  tab: TabId; mode: 'paper' | 'single'; nh: number; dd: number; t: number; w: number; pat: Pattern; cr: number | null;
}
export const DEFAULTS: Params = {
  e: 0.02, cp: 1.18, cs: 1.36, k: 0.3, th: 0.25, att: 17, lim: 5, app: 0.025, coc: 0.06,
  tab: 'pricing', mode: 'paper', nh: 40, dd: 25, t: 6, w: 6, pat: 'Milliman', cr: null,
};
export const E_OPTIONS = [0.004, 0.02, 0.25];
export const C_OPTIONS = [1.18, 1.36];
export const COC_OPTIONS = [0.04, 0.06];
const TABS: TabId[] = ['pricing', 'reserve', 'reinsurance', 'method'];

export const params: Params = $state({ ...DEFAULTS });

const KEYS: Record<keyof Params, string> = {
  e: 'e', cp: 'cp', cs: 'cs', k: 'k', th: 'th', att: 'att', lim: 'lim', app: 'app', coc: 'coc',
  tab: 'tab', mode: 'mode', nh: 'nh', dd: 'dd', t: 't', w: 'w', pat: 'pat', cr: 'cr',
};
const num = (s: string | null) => (s === null || s.trim() === '' ? NaN : Number(s));
const near = (a: number, b: number) => Math.abs(a - b) < 1e-9;
const pickOpt = (s: string | null, opts: number[], d: number) => { const v = num(s); return opts.find((o) => near(o, v)) ?? d; };
const rng = (s: string | null, lo: number, hi: number, d: number) => { const v = num(s); return Number.isFinite(v) && v >= lo && v <= hi ? v : d; };

export function parseQuery(q: string): Params {
  const u = new URLSearchParams(q), g = (k: keyof Params) => u.get(KEYS[k]);
  const tab = g('tab') as TabId | null, mode = g('mode'), pat = g('pat');
  const cr = num(g('cr'));
  return {
    e: pickOpt(g('e'), E_OPTIONS, DEFAULTS.e), cp: pickOpt(g('cp'), C_OPTIONS, DEFAULTS.cp), cs: pickOpt(g('cs'), C_OPTIONS, DEFAULTS.cs),
    k: rng(g('k'), 0, 0.6, DEFAULTS.k), th: rng(g('th'), 0.2, 0.3, DEFAULTS.th), att: rng(g('att'), 0, 40, DEFAULTS.att),
    lim: rng(g('lim'), 0, 100, DEFAULTS.lim), app: rng(g('app'), 0.01, 0.05, DEFAULTS.app), coc: pickOpt(g('coc'), COC_OPTIONS, DEFAULTS.coc),
    tab: tab && TABS.includes(tab) ? tab : DEFAULTS.tab, mode: mode === 'single' ? 'single' : 'paper',
    nh: rng(g('nh'), 1, 5000, DEFAULTS.nh), dd: rng(g('dd'), 0, 365, DEFAULTS.dd), t: rng(g('t'), 0, 120, DEFAULTS.t), w: rng(g('w'), 0, 12, DEFAULTS.w),
    pat: pat === 'Florida' ? 'Florida' : 'Milliman', cr: Number.isFinite(cr) && cr >= 1.05 && cr <= 1.5 ? cr : null,
  };
}
export function toQuery(p: Params): string {
  const u = new URLSearchParams();
  for (const k of Object.keys(DEFAULTS) as (keyof Params)[]) {
    const v = p[k], d = DEFAULTS[k];
    if (v === d || (typeof v === 'number' && typeof d === 'number' && near(v, d))) continue;
    if (v === null) continue;
    u.set(KEYS[k], String(typeof v === 'number' ? Math.round(v * 1e6) / 1e6 : v));
  }
  return u.toString();
}
export function applyParams(p: Params) { Object.assign(params, p); }
export function resetParams() { Object.assign(params, DEFAULTS); }
export const isDefault = () => toQuery({ ...params, tab: DEFAULTS.tab }) === '';
