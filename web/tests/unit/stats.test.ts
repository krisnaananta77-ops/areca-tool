import { describe, expect, it } from 'vitest';
import { interp, mean, median, sdSample, shareAbove, tvar99, varAt } from '../../src/lib/domain';

describe('stats conventions', () => {
  it('sample SD uses ddof = 1', () => expect(sdSample([1, 2, 3, 4])).toBeCloseTo(1.2909944487, 9));
  it('VaR index is ceil(n p) - 1', () => {
    const a = Array.from({ length: 200 }, (_, i) => i + 1);
    expect(varAt(a, 0.99)).toBe(198); expect(varAt(a, 0.995)).toBe(199);
  });
  it('TVaR99 is the mean of the largest floor(n/100) values', () => {
    const a = Array.from({ length: 250 }, (_, i) => i + 1); // floor(250/100) = 2 values: 249, 250
    expect(tvar99(a)).toBe(249.5);
  });
  it('mean, share, median, interp', () => {
    expect(mean([1, 2, 3])).toBe(2); expect(shareAbove([0, 1, 2, 3], 1)).toBe(0.5); expect(median([1, 2, 3, 4])).toBe(2.5);
    expect(interp(0.5, [0, 1, 3])).toBe(0.5); expect(interp(5, [0, 1, 3])).toBe(3); expect(interp(-1, [0, 1, 3])).toBe(0);
  });
});
