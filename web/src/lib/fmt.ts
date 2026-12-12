import { format } from 'd3-format';
const int = format(',.0f');
export const usd = (v: number) => `USD ${int(v)}`;
export const usdM = (v: number, digits = 1) => `USD ${format(`,.${digits}f`)(v / 1e6)}M`;
export const num = (v: number, d = 0) => format(`,.${d}f`)(v);
export const pct = (v: number, d = 1) => `${format(`.${d}f`)(v * 100)}%`;
export const eLabel = (e: number) => `${format('.1~f')(e * 100)}%`;
