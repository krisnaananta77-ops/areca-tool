export type Model = 'M0' | 'IND' | 'M2';
export type Pattern = 'Milliman' | 'Florida';

export interface ScenarioMeta {
  id: string; model: Model; e: number; c: number; file: string; sha256: string; n: number;
  mean_G: number; mean_P: number; sd_P: number; p_no_claim: number;
}
export interface Manifest {
  schema: number; paper: string; generated: string; git: string;
  constants: { n_ai: number; EX: number; lambda0: number; ordinary_loss: number; appetite_share: number; per_claim_layer: string; coc: number };
  scenarios: ScenarioMeta[];
  files: Record<string, { file: string; sha256: string; n: number }>;
  curves: { file: string; sha256: string };
}
export interface RunoffRow { year_end: number; ibnr: number; rbns: number; paid: number; ibnr_pct: number; filed_pct: number }
export interface Curves {
  t: number[];
  G: Record<Pattern, number[]>;
  policy_year: Record<Pattern, { kappa: number; G_ye: number }>;
  runoff: Record<Pattern, RunoffRow[]>;
  window_outside: Record<string, { m12: number; m24: number; m36: number }>;
}
export interface CoverStats {
  expRec: number; sdRec: number; price: number; margin: number;
  var99: number; tvar99: number; var995: number; over: number; paysOneIn: number;
}
export interface PremiumBreakdown {
  premium: number; kept: number; pcExpected: number; pcMargin: number; aggregate: number; expenses: number;
}
