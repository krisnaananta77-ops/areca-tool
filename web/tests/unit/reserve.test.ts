import { describe, expect, it } from 'vitest';
import { LAMBDA0, EX, lambda, costPerDay, breakEvenDays, ibnrAttack, paperExample, m0Reserve, runoffSummary, attackStats, G } from '../../src/lib/domain';
import { checksWhere, curves, loadDays, pick } from './helpers';

const py = curves.policy_year.Milliman;
const days = loadDays();
const a = attackStats(days, 1.18, py.kappa, py.G_ye), ro = runoffSummary(curves.runoff.Milliman);
const computed = {
  reserve: { lambda_c118: lambda(1.18), cost_per_day_c118: costPerDay(1.18), kappa: py.kappa, G_yearend: py.G_ye,
    ibnr_1000_days: paperExample(curves, 1000, 1.18, 'Milliman'), ibnr_c111: paperExample(curves, 1000, 1.11, 'Milliman'), ibnr_c125: paperExample(curves, 1000, 1.25, 'Milliman'),
    breakeven_days: breakEvenDays(1.18), m0_reserve: m0Reserve(curves, 'Milliman') },
  reserve_single: { milliman_6m: ibnrAttack(curves, 1000, 1.18, 6, 6, 'Milliman'), milliman_05m: ibnrAttack(curves, 1000, 1.18, 0.5, 0.5, 'Milliman'),
    florida_6m: ibnrAttack(curves, 1000, 1.18, 6, 6, 'Florida'), after_window: ibnrAttack(curves, 1000, 1.18, 60, 6, 'Milliman') },
  runoff: { ibnr_share_ye1: ro.ibnrShareYe1, rbns_peak_M: ro.rbnsPeak / 1e6, rbns_peak_ye: ro.rbnsPeakYe, ibnr_zero_from_ye: ro.ibnrZeroFromYe },
  attacks_e002: { share_attacks_below_breakeven: a.shareAttacksBelow, share_days_below_breakeven: a.shareDaysBelow, ibnr_median_M: a.ibnrMedian / 1e6, ibnr_mean_M: a.ibnrMean / 1e6 },
};

describe('reserve vs golden.json (Eq. 24, Fig 3, Fig 4, run-off)', () => {
  for (const c of checksWhere(['reserve', 'runoff', 'attacks'])) {
    it(c.id, () => expect(Math.abs(pick(computed, c.computed) * (c.scale ?? 1) - c.paper)).toBeLessThanOrEqual(c.tol));
  }
  it('lambda0 matches the paper value', () => expect(LAMBDA0).toBeCloseTo(0.0147196, 7));
  it('IBNR is never negative, also after the window closes', () => {
    for (const t of [0, 1, 11, 30, 47.9, 48, 60, 200]) expect(ibnrAttack(curves, 100, 1.18, t, 6, 'Milliman')).toBeGreaterThanOrEqual(0);
  });
  it('reserve is linear in c - 1', () => expect(paperExample(curves, 10, 1.36, 'Milliman') / paperExample(curves, 10, 1.18, 'Milliman')).toBeCloseTo(2, 12));
  it('G(0) and G(120) match the curve', () => { expect(G(curves, 'Milliman', 0)).toBeCloseTo(0.17088, 5); expect(G(curves, 'Milliman', 500)).toBe(1); });
  it('paper example: 40 hospitals x 25 days = USD 0.41M', () => expect(paperExample(curves, 40 * 25, 1.18, 'Milliman') / 1e6).toBeCloseTo(0.41, 2));
  it('EX constant', () => expect(EX).toBe(279_524));
});
