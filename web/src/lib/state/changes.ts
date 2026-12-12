import { DEFAULTS, params } from './params.svelte';

const KEYS = ['e', 'cp', 'cs', 'k', 'th', 'att', 'lim', 'app', 'coc'] as const;
const same = (a: number, b: number) => Math.abs(a - b) < 1e-9;
export const isChanged = (k: (typeof KEYS)[number]) => !same(params[k], DEFAULTS[k]);
/** Assumption changes against the paper (tab and reserve-only fields are ignored). */
export function changedList(): { k: string; label: string; value: string; paper: string }[] {
  const f: Record<string, (v: number) => string> = {
    e: (v) => `${+(v * 100).toFixed(1)}%`, cp: String, cs: String, k: (v) => v.toFixed(2), th: (v) => `${+(v * 100).toFixed(1)}%`,
    att: String, lim: String, app: (v) => `${+(v * 100).toFixed(1)}%`, coc: (v) => `${v * 100}%`,
  };
  const names: Record<string, string> = { e: 'e', cp: 'c pricing', cs: 'c stress', k: 'k', th: 'θ', att: 'attachment', lim: 'limit', app: 'appetite', coc: 'cost of capital' };
  return KEYS.filter(isChanged).map((k) => ({ k, label: names[k], value: f[k](params[k]), paper: f[k](DEFAULTS[k]) }));
}
