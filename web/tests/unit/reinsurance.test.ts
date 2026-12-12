import { describe, expect, it } from 'vitest';
import { N_AI, THETA, K_MARGIN, AGG_ATT, AGG_LIM, COC, ORDINARY_LOSS, APPETITE_SHARE, coverStats, capitalFreed, capitalWorth, marginShareOfPremium, premium } from '../../src/lib/domain';
import { checksWhere, loadR, meta, pick } from './helpers';

const APP = APPETITE_SHARE * ORDINARY_LOSS, R = loadR('M2_e0.02_c1.36');
const row = (att: number, lim: number) => {
  const s = coverStats(R, att, lim, K_MARGIN, APP);
  return { margin: s.margin / 1e6, price: s.price / 1e6, var99: s.var99 / 1e6, tvar99: s.tvar99 / 1e6, var995: s.var995 / 1e6, over: s.over, pays_1_in: s.paysOneIn };
};
const t3 = { none: row(1e18, 0), '5xs17': row(AGG_ATT, AGG_LIM), '10xs17': row(17e6, 10e6), '20xs17': row(17e6, 20e6) };
const freed = capitalFreed(t3.none.var99, t3['5xs17'].var99);
const p = premium(loadR('M2_e0.02_c1.18'), meta('M2_e0.02_c1.18'), AGG_ATT, AGG_LIM, K_MARGIN, THETA, true, N_AI).premium;
const computed = { table3_e002_c136: t3, capital: { freed_M: freed, worth_M_at_6pct: capitalWorth(freed, COC), margin_share_of_premium: marginShareOfPremium(t3['5xs17'].margin * 1e6, p, N_AI) } };

describe('reinsurance vs golden.json (Table 3, Section 4.3)', () => {
  for (const c of checksWhere(['table3', 'capital', 'var995', 'cover']).concat(checksWhere(['table3_e002_c136'])).filter((c, i, a) => a.indexOf(c) === i)) {
    it(c.id, () => expect(Math.abs(pick(computed, c.computed) * (c.scale ?? 1) - c.paper)).toBeLessThanOrEqual(c.tol));
  }
  it('appetite is USD 18.73M', () => expect(APP / 1e6).toBeCloseTo(18.7348, 3));
  it('net loss stays sorted and never exceeds R', () => {
    const s = coverStats(R, AGG_ATT, AGG_LIM, K_MARGIN, APP);
    for (let i = 1; i < s.net.length; i++) expect(s.net[i]).toBeGreaterThanOrEqual(s.net[i - 1]);
    expect(s.net[s.net.length - 1]).toBeLessThanOrEqual(R[R.length - 1]);
  });
  it('limit 0 means no recovery and no price', () => {
    const s = coverStats(R, 17e6, 0, K_MARGIN, APP);
    expect(s.price).toBe(0); expect(s.paysOneIn).toBeGreaterThan(1e9);
  });
});
