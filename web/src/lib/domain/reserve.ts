import { EX, LAMBDA0 } from './constants';
import { interp, mean, median } from './stats';
import type { Curves, Pattern, RunoffRow } from './types';

export const lambda = (c: number) => LAMBDA0 * (c - 1);
export const costPerDay = (c: number) => lambda(c) * EX;
export const breakEvenDays = (c: number) => 1 / lambda(c);

/** G(t): share of claims filed t months after discovery. Linear in t; held at the last grid value beyond 120 months. */
export const G = (curves: Curves, pattern: Pattern, t: number) => interp(t, curves.G[pattern]);

/** Eq. (24), one attack. w = months from discovery to the end of the policy year, plus 36. Never negative. */
export function ibnrAttack(curves: Curves, D: number, c: number, t: number, monthsToPolicyEnd: number, pattern: Pattern): number {
  const w = monthsToPolicyEnd + 36;
  return D * costPerDay(c) * (G(curves, pattern, w) - G(curves, pattern, Math.min(t, w)));
}
export const kappaAttack = (curves: Curves, monthsToPolicyEnd: number, pattern: Pattern) => G(curves, pattern, monthsToPolicyEnd + 36);
/** Paper example: discovery spread evenly over the policy year, valued at year-end. */
export const paperExample = (curves: Curves, D: number, c: number, pattern: Pattern) => {
  const p = curves.policy_year[pattern];
  return D * costPerDay(c) * (p.kappa - p.G_ye);
};
export const m0Reserve = (curves: Curves, pattern: Pattern) => {
  const p = curves.policy_year[pattern];
  return EX * (p.kappa - p.G_ye);
};

export function runoffSummary(rows: RunoffRow[]) {
  const peak = rows.reduce((a, b) => (b.rbns > a.rbns ? b : a));
  return { ibnrShareYe1: rows[0].ibnr_pct / 100, rbnsPeak: peak.rbns, rbnsPeakYe: peak.year_end,
    ibnrZeroFromYe: Math.min(...rows.filter((r) => r.ibnr === 0).map((r) => r.year_end)) };
}

/** Attack-size statistics for Figure 4. days: sorted ascending harmful days per attack. */
export function attackStats(days: ArrayLike<number>, c: number, kappa: number, gYe: number) {
  const be = breakEvenDays(c), rate = costPerDay(c) * (kappa - gYe);
  let nBelow = 0, daysBelow = 0, total = 0;
  for (let i = 0; i < days.length; i++) {
    total += days[i];
    if (days[i] <= be) { nBelow++; daysBelow += days[i]; }
  }
  return { shareAttacksBelow: nBelow / days.length, shareDaysBelow: daysBelow / total,
    ibnrMedian: median(days) * rate, ibnrMean: mean(days) * rate, rate };
}
