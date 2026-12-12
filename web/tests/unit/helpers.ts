import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { Curves, Manifest, ScenarioMeta } from '../../src/lib/domain';

const DATA = resolve(__dirname, '../../public/data');
export const manifest: Manifest = JSON.parse(readFileSync(resolve(DATA, 'manifest.json'), 'utf8'));
export const curves: Curves = JSON.parse(readFileSync(resolve(DATA, 'curves.json'), 'utf8'));
export const golden = JSON.parse(readFileSync(resolve(DATA, 'golden.json'), 'utf8')) as {
  checks: { id: string; paper: number; computed: string; tol: number; scale?: number }[];
  task9_checks: { id: string; paper: number; tol: number }[];
};
function f32(file: string): Float32Array {
  const b = readFileSync(resolve(DATA, file));
  return new Float32Array(b.buffer, b.byteOffset, b.byteLength / 4);
}
export const meta = (id: string): ScenarioMeta => {
  const s = manifest.scenarios.find((x) => x.id === id);
  if (!s) throw new Error(`no scenario ${id}`);
  return s;
};
export const loadR = (id: string) => f32(meta(id).file);
export const loadDays = () => f32(manifest.files['attacks_D_e0.02.f32'].file);

export function checksWhere(prefixes: string[]) {
  return golden.checks.filter((c) => prefixes.some((p) => c.computed.startsWith(p)));
}
/** Look up the value a golden check refers to, in an object shaped like golden_computed.json. */
export function pick(obj: unknown, path: string): number {
  return path.split('/').reduce((o: any, k) => o[k], obj) as number;
}
