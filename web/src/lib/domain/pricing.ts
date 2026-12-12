import { mean, sdSample } from './stats';
import { applyCover } from './reinsurance';
import type { PremiumBreakdown, ScenarioMeta } from './types';

/** Eq. (22). R: yearly loss kept after the per-claim layer, sorted ascending (USD). meta holds mean/SD of the per-claim recovery P = G - R. */
export function premium(R: ArrayLike<number>, meta: Pick<ScenarioMeta, 'mean_P' | 'sd_P'>, att: number, lim: number,
  k: number, theta: number, withCover: boolean, nAi: number): PremiumBreakdown {
  let kept: number, aggregate: number;
  if (withCover) {
    const { A, net } = applyCover(R, att, lim);
    kept = mean(net); aggregate = mean(A) + k * sdSample(A);
  } else { kept = mean(R); aggregate = 0; }
  const pcExpected = meta.mean_P, pcMargin = k * meta.sd_P;
  const total = (kept + pcExpected + pcMargin + aggregate) / (1 - theta);
  return { premium: total / nAi, kept: kept / nAi, pcExpected: pcExpected / nAi, pcMargin: pcMargin / nAi,
    aggregate: aggregate / nAi, expenses: (total * theta) / nAi };
}
export const expectedGrossPerHospital = (meta: Pick<ScenarioMeta, 'mean_G'>, nAi: number) => meta.mean_G / nAi;
/** M2 expected gross loss divided by the premium charged under another model. */
export const lossRatioIfM2 = (m2: Pick<ScenarioMeta, 'mean_G'>, premiumModel: number, nAi: number) => m2.mean_G / (premiumModel * nAi);
export const premiumShareOfOrdinary = (premiumPerHospital: number, nAi: number, ordinaryLoss: number) => (premiumPerHospital * nAi) / ordinaryLoss;

/** Eq. (22) without the aggregate cover, from the stored moments only (kept loss = mean_G - mean_P). Used for M0 and Independent in Table 2. */
export function premiumFromMeta(meta: Pick<ScenarioMeta, 'mean_G' | 'mean_P' | 'sd_P'>, k: number, theta: number, nAi: number): number {
  return (meta.mean_G - meta.mean_P + meta.mean_P + k * meta.sd_P) / (1 - theta) / nAi;
}
