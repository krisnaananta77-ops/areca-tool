import { describe, expect, it } from 'vitest';
import { EX, LAMBDA0, N_AI, ORDINARY_LOSS } from '../../src/lib/domain';
import { loadR, manifest } from './helpers';

describe('manifest agrees with constants and files', () => {
  it('constants', () => {
    expect(manifest.constants.n_ai).toBe(N_AI); expect(manifest.constants.EX).toBe(EX);
    expect(manifest.constants.lambda0).toBeCloseTo(LAMBDA0, 12); expect(manifest.constants.ordinary_loss).toBeCloseTo(ORDINARY_LOSS, 0);
  });
  it('18 scenarios, 100,000 sorted years each', () => {
    expect(manifest.scenarios).toHaveLength(18);
    for (const s of manifest.scenarios) { const a = loadR(s.id); expect(a.length).toBe(100_000); expect(s.n).toBe(100_000); for (let i = 1; i < a.length; i++) if (a[i] < a[i - 1]) throw new Error(`${s.id} not sorted`); }
  });
});
