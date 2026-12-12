import type { Curves, Manifest } from '../domain';

export interface Golden {
  checks: { id: string; paper: number; computed: string; tol: number; scale?: number; where: string }[];
  task9_checks: { id: string; paper: number; tol: number; where: string }[];
}
export const data: {
  manifest: Manifest | null; curves: Curves | null; golden: Golden | null; arrays: Record<string, Float32Array>;
  pending: number; error: string;
} = $state({ manifest: null, curves: null, golden: null, arrays: {}, pending: 0, error: '' });

const base = () => `${import.meta.env.BASE_URL}data/`;
async function sha256(buf: ArrayBuffer): Promise<string | null> {
  if (!globalThis.crypto?.subtle) return null;
  const d = await crypto.subtle.digest('SHA-256', buf);
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
async function getBuf(file: string, sha?: string): Promise<ArrayBuffer> {
  const r = await fetch(base() + file);
  if (!r.ok) throw new Error(`${file}: HTTP ${r.status}`);
  const buf = await r.arrayBuffer();
  if (sha) { const h = await sha256(buf); if (h !== null && h !== sha) throw new Error(`${file}: checksum does not match the manifest`); }
  return buf;
}
const inflight = new Map<string, Promise<void>>();
async function track<T>(f: () => Promise<T>): Promise<T | undefined> {
  data.pending++;
  try { return await f(); } catch (err) { data.error = String(err instanceof Error ? err.message : err); } finally { data.pending--; }
}
export async function initData() {
  await track(async () => {
    const [m, g] = await Promise.all([fetch(base() + 'manifest.json').then((r) => r.json()), fetch(base() + 'golden.json').then((r) => r.json())]);
    data.manifest = m; data.golden = g;
    const cb = await getBuf(m.curves.file, m.curves.sha256);
    data.curves = JSON.parse(new TextDecoder().decode(cb));
  });
}
/** Load scenario arrays (by id, e.g. "M2_e0.02_c1.18") and the attack-days file ("attacks"). Idempotent. */
export function ensure(ids: string[]): Promise<void> {
  return Promise.all(ids.map((id) => {
    if (id in data.arrays) return Promise.resolve();
    let p = inflight.get(id);
    if (!p) {
      p = track(async () => {
        while (!data.manifest) await new Promise((r) => setTimeout(r, 20));
        const meta = id === 'attacks' ? data.manifest.files['attacks_D_e0.02.f32'] : data.manifest.scenarios.find((s) => s.id === id);
        if (!meta) throw new Error(`unknown scenario ${id}`);
        data.arrays[id] = new Float32Array(await getBuf(meta.file, meta.sha256));
      }).then(() => undefined);
      inflight.set(id, p);
    }
    return p;
  })).then(() => undefined);
}
export const scenario = (id: string) => data.manifest?.scenarios.find((s) => s.id === id);
