import { data } from './data/store.svelte';

export interface PaperCheck { found: boolean; ok: boolean; paper: number; where: string; short: string }
/** Compare a computed value (in golden units) with the paper value of a golden check. */
export function paperCheck(id: string, value: number): PaperCheck {
  const item = data.golden?.checks.find((c) => c.id === id) ?? data.golden?.task9_checks.find((c) => c.id === id);
  if (!item) return { found: false, ok: false, paper: 0, where: '', short: '' };
  const lead = item.where.match(/^(Sec\s+\d+(?:\.\d+)?|Fig\s+\d+|Table\s+\d+|Eq\.\s*\d+)/)?.[1] ?? item.where.split(';')[0].replace(/\s*\(.*$/, '').trim();
  const short = lead.replace(/^Sec\s+/, '§');
  return { found: true, ok: Math.abs(value - item.paper) <= item.tol, paper: item.paper, where: item.where, short };
}
/** True when every [id, value] pair matches the paper. */
export const allMatch = (pairs: [string, number][]) => pairs.every(([id, v]) => paperCheck(id, v).ok);
