/** Same conventions as pipeline/reference_calc.py. Inputs are sorted ascending where noted. Sums run in float64. */
export type Arr = ArrayLike<number>;

export function mean(a: Arr): number {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += a[i];
  return s / a.length;
}
/** Sample standard deviation, ddof = 1 (two-pass). */
export function sdSample(a: Arr): number {
  const m = mean(a);
  let s = 0;
  for (let i = 0; i < a.length; i++) { const d = a[i] - m; s += d * d; }
  return Math.sqrt(s / (a.length - 1));
}
/** VaR at level p of an ascending array: sorted[ceil(n p) - 1]. */
export function varAt(sorted: Arr, p: number): number {
  return sorted[Math.ceil(sorted.length * p) - 1];
}
/** TVaR 99%: mean of the largest floor(n / 100) values of an ascending array. */
export function tvar99(sorted: Arr): number {
  const n = sorted.length, m = Math.floor(n / 100);
  let s = 0;
  for (let i = n - m; i < n; i++) s += sorted[i];
  return s / m;
}
/** Share of values strictly above x. */
export function shareAbove(a: Arr, x: number): number {
  let c = 0;
  for (let i = 0; i < a.length; i++) if (a[i] > x) c++;
  return c / a.length;
}
/** Linear interpolation on a grid with unit steps starting at 0; clamps at both ends (as numpy.interp). */
export function interp(x: number, ys: Arr): number {
  if (x <= 0) return ys[0];
  if (x >= ys.length - 1) return ys[ys.length - 1];
  const i = Math.floor(x), f = x - i;
  return ys[i] + f * (ys[i + 1] - ys[i]);
}
export function median(sorted: Arr): number {
  const n = sorted.length;
  return n % 2 ? sorted[(n - 1) / 2] : (sorted[n / 2 - 1] + sorted[n / 2]) / 2;
}
