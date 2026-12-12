import { describe, expect, it } from 'vitest';
import { N_AI, THETA, K_MARGIN, AGG_ATT, AGG_LIM, premium, lossRatioIfM2, expectedGrossPerHospital, varAt, tvar99 } from '../../src/lib/domain';
import { checksWhere, golden, loadR, meta, pick } from './helpers';

const p118 = (e: number) => premium(loadR(`M2_e${e}_c1.18`), meta(`M2_e${e}_c1.18`), AGG_ATT, AGG_LIM, K_MARGIN, THETA, true, N_AI);
const computed = {
  'e0.004': { premium_c118: p118(0.004).premium }, 'e0.25': { premium_c118: p118(0.25).premium },
  'e0.02': {
    premium_c118: p118(0.02).premium,
    parts_c118: { kept: p118(0.02).kept, pc_exp: p118(0.02).pcExpected, pc_margin: p118(0.02).pcMargin, agg: p118(0.02).aggregate, expenses: p118(0.02).expenses },
    exp_gross_per_hosp_c118: expectedGrossPerHospital(meta('M2_e0.02_c1.18'), N_AI),
    no_claim_share: meta('M2_e0.02_c1.18').p_no_claim,
    var99_ret_c136: varAt(loadR('M2_e0.02_c1.36'), 0.99) / 1e6, tvar99_ret_c136: tvar99(loadR('M2_e0.02_c1.36')) / 1e6,
  },
};

describe('pricing vs golden.json (Eq. 22, Fig 2, Table 2 M2 column)', () => {
  for (const c of checksWhere(['e0.'])) {
    it(c.id, () => expect(Math.abs(pick(computed, c.computed) * (c.scale ?? 1) - c.paper)).toBeLessThanOrEqual(c.tol));
  }
});

describe('Table 2 (M0, Independent, M2) vs golden task9_checks', () => {
  const T = (m: 'M0' | 'IND' | 'M2') => {
    const R = loadR(`${m}_e0.02_c1.18`), s = meta(`${m}_e0.02_c1.18`), R36 = loadR(`${m}_e0.02_c1.36`);
    return { p: premium(R, s, AGG_ATT, AGG_LIM, K_MARGIN, THETA, m === 'M2', N_AI).premium, nc: s.p_no_claim, v: varAt(R36, 0.99) / 1e6, t: tvar99(R36) / 1e6, s };
  };
  const m0 = T('M0'), ind = T('IND'), m2 = T('M2');
  const got: Record<string, number> = {
    m0_premium: m0.p, indep_premium: ind.p, m2_premium: m2.p, m0_no_claim: m0.nc, indep_no_claim: ind.nc,
    m0_var99: m0.v, indep_var99: ind.v, m0_tvar99: m0.t, indep_tvar99: ind.t,
    m0_cheaper_pct: 100 * (1 - m0.p / m2.p), combined_ratio_if_m2: 100 * lossRatioIfM2(m2.s, m0.p, N_AI) + 25,
  };
  for (const c of golden.task9_checks) it(c.id, () => expect(Math.abs(got[c.id] - c.paper)).toBeLessThanOrEqual(c.tol));
});

describe('premium monotonic sanity', () => {
  it('premium rises with the margin k', () => {
    const lo = premium(loadR('M2_e0.02_c1.18'), meta('M2_e0.02_c1.18'), AGG_ATT, AGG_LIM, 0.2, THETA, true, N_AI).premium;
    const hi = premium(loadR('M2_e0.02_c1.18'), meta('M2_e0.02_c1.18'), AGG_ATT, AGG_LIM, 0.5, THETA, true, N_AI).premium;
    expect(hi).toBeGreaterThan(lo);
  });
});

import { premiumFromMeta } from '../../src/lib/domain';
describe('premiumFromMeta equals the array version without cover', () => {
  for (const m of ['M0', 'IND', 'M2'] as const) {
    it(m, () => {
      const id = `${m}_e0.02_c1.18`;
      const a = premium(loadR(id), meta(id), AGG_ATT, AGG_LIM, K_MARGIN, THETA, false, N_AI).premium;
      expect(Math.abs(a - premiumFromMeta(meta(id), K_MARGIN, THETA, N_AI))).toBeLessThan(0.01);
    });
  }
});
