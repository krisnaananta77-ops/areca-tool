import { mean, sdSample, varAt, tvar99, shareAbove } from './stats';
import type { CoverStats } from './types';

export interface CoverResult extends CoverStats { recovery: Float64Array; net: Float64Array }

/** Annual aggregate cover on R (sorted ascending): A = clamp(R - att, 0, lim), net = R - A. net stays sorted. */
export function applyCover(R: ArrayLike<number>, att: number, lim: number): { A: Float64Array; net: Float64Array } {
  const n = R.length, A = new Float64Array(n), net = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const a = Math.min(Math.max(R[i] - att, 0), lim);
    A[i] = a; net[i] = R[i] - a;
  }
  return { A, net };
}

/** Table 3 row. Money outputs in USD (not millions). */
export function coverStats(R: ArrayLike<number>, att: number, lim: number, k: number, appetite: number): CoverResult {
  const { A, net } = applyCover(R, att, lim);
  const expRec = mean(A), sdRec = sdSample(A);
  const paying = shareAbove(A, 0);
  return {
    expRec, sdRec, price: expRec + k * sdRec, margin: k * sdRec,
    var99: varAt(net, 0.99), tvar99: tvar99(net), var995: varAt(net, 0.995),
    over: shareAbove(net, appetite), paysOneIn: 1 / Math.max(paying, 1e-12),
    recovery: A, net,
  };
}
export const capitalFreed = (varNoCover: number, varNet: number) => varNoCover - varNet;
export const capitalWorth = (freed: number, coc: number) => freed * coc;
/** Share of the cover price that is margin, relative to total premium (golden: margin_share_of_premium). */
export const marginShareOfPremium = (margin: number, premiumPerHospital: number, nAi: number) => margin / (premiumPerHospital * nAi);
