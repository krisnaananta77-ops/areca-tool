"""Reference implementation of every number the tool must reproduce.

This is the single source of truth for formulas and conventions. The TypeScript domain code must give
the same results on the same data (Vitest compares against golden.json, which this script writes).

Run:  python reference_calc.py --sb <path to solution_b> [--darryll <path to Darryll's data>]
Writes golden_computed.json next to this file and prints a check table against the paper values.

Conventions (do not change, they match the paper's scripts):
  * SD uses ddof=1 (sample SD), as in task4_pricing.py and task6_reinsurance.py.
  * VaR99  = sorted(a)[ceil(0.99 * n) - 1]                      (task6 var99, task9 v99)
  * VaR995 = sorted(a)[ceil(0.995 * n) - 1]                     (same rule at 99.5%)
  * TVaR99 = mean of the largest floor(n / 100) values           (task9 t99: np.sort(a)[-n//100:].mean())
  * "Years over appetite" = share of years with net > appetite  (task6 prob_net_over_limit)
  * "Pays 1 year in N" = 1 / share of years with recovery > 0
"""
import argparse, json, math
from pathlib import Path
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--sb", required=True, help="path to solution_b")
args = ap.parse_args()
SB = Path(args.sb)

# ---------------- fixed parameters (paper Sections 2-4) ----------------
N_AI = 499
EX = 279_524.0                      # E[X], gross mean claim (Aon/ASHRM, capped at USD 25M)
R0 = 1302 / 1587842                 # ordinary claims per admission (UPMC)
A_DAY = 33553725 / (5121 * 365)     # admissions per hospital-day (AHA) = 17.9512
LAMBDA0 = R0 * A_DAY                # ordinary claims per hospital-day = 0.0147196
ORDINARY_LOSS = 749.3930217097964e6 # 499 AI hospitals, expected ordinary malpractice loss (task2 run info)
APPETITE = 0.025 * ORDINARY_LOSS    # USD 18.7348M
THETA, K = 0.25, 0.30               # expense ratio, reinsurer margin (share of SD)
AGG_ATT, AGG_LIM = 17e6, 5e6        # chosen annual aggregate cover
COC = 0.06                          # Solvency II cost-of-capital rate

def var(a, p):
    s = np.sort(a); return s[int(math.ceil(len(s) * p)) - 1]
def tvar99(a):
    s = np.sort(a); return s[-(len(s) // 100):].mean()

def layer_cost(rec, k=K):
    return rec.mean() + k * rec.std(ddof=1)

def premium(G, R, att=AGG_ATT, lim=AGG_LIM, k=K, theta=THETA, cover=True):
    """Eq. (22). G gross, R retained after the per-claim layer (USD, per simulated year)."""
    P = G - R                                           # per-claim layer recovery
    A = np.clip(R - att, 0, lim) if cover else np.zeros_like(R)
    parts = dict(kept=(R - A).mean(), pc_exp=P.mean(), pc_margin=k * P.std(ddof=1),
                 agg=layer_cost(A, k), )
    tot = sum(parts.values()) / (1 - theta)
    parts["expenses"] = tot * theta
    return tot / N_AI, {kk: v / N_AI for kk, v in parts.items()}

def reins_row(R, att, lim, k=K):
    A = np.clip(R - att, 0, lim); net = R - A
    return dict(margin=k * A.std(ddof=1) / 1e6, price=layer_cost(A, k) / 1e6, exp_rec=A.mean() / 1e6,
                var99=var(net, .99) / 1e6, tvar99=tvar99(net) / 1e6, var995=var(net, .995) / 1e6,
                over=(net > APPETITE).mean(), pays_1_in=1 / max((A > 0).mean(), 1e-12))

d = pd.read_csv(SB / "task2_portfolio" / "task2_annual_draws_window36.csv.gz")
out = {}
for e, x in d.groupby("eligibility"):
    G18, R18, G36, R36 = (x[c].to_numpy() for c in ("g18", "r18", "g36", "r36"))
    p, parts = premium(G18, R18)
    out[f"e{e}"] = dict(premium_c118=p, parts_c118=parts, premium_c136=premium(G36, R36)[0],
                        exp_gross_per_hosp_c118=G18.mean() / N_AI, no_claim_share=(G18 == 0).mean(),
                        var99_ret_c136=var(R36, .99) / 1e6, tvar99_ret_c136=tvar99(R36) / 1e6,
                        net_var99_c136_chosen=reins_row(R36, AGG_ATT, AGG_LIM)["var99"])
x2 = d[d.eligibility == 0.02]; R36 = x2.r36.to_numpy()
table3 = {"none": reins_row(R36, 1e18, 0), "5xs17": reins_row(R36, 17e6, 5e6), "10xs17": reins_row(R36, 17e6, 10e6),
          "20xs17": reins_row(R36, 17e6, 20e6)}
c = table3["5xs17"]
cap_freed = table3["none"]["var99"] - c["var99"]
out["table3_e002_c136"] = table3
out["capital"] = dict(freed_M=cap_freed, worth_M_at_6pct=cap_freed * COC, margin_share_of_premium=c["margin"] * 1e6 / (out["e0.02"]["premium_c118"] * N_AI))

# reserve (Eq. 24), worked example: 1,000 harmful hospital-days, discovery spread evenly over the policy year
py = pd.read_csv(SB / "task5_reserving" / "task5_worked_example.csv").iloc[0]
c118 = LAMBDA0 * 0.18 * EX
out["reserve"] = dict(lambda_c118=LAMBDA0 * 0.18, cost_per_day_c118=c118, kappa=py.covered_share, G_yearend=py.filed_at_year_end,
                      ibnr_1000_days=1000 * c118 * (py.covered_share - py.filed_at_year_end),
                      ibnr_c111=1000 * LAMBDA0 * 0.11 * EX * (py.covered_share - py.filed_at_year_end),
                      ibnr_c125=1000 * LAMBDA0 * 0.25 * EX * (py.covered_share - py.filed_at_year_end),
                      breakeven_days=1 / (LAMBDA0 * 0.18), m0_reserve=EX * (py.covered_share - py.filed_at_year_end))
cur = pd.read_csv(SB / "task3_reporting_delay" / "task3_reporting_curves.csv")
def G(t, col="filed_Milliman_hospitals"):
    return float(np.interp(t, cur.months_after_discovery, cur[col]))
def ibnr_single(D, c, t, months_to_policy_end, col="filed_Milliman_hospitals"):
    w = months_to_policy_end + 36                    # window ends 36 months after the policy year
    return D * LAMBDA0 * (c - 1) * EX * (G(w, col) - G(min(t, w), col))
out["reserve_single"] = dict(milliman_6m=ibnr_single(1000, 1.18, 6, 6), milliman_05m=ibnr_single(1000, 1.18, 0.5, 0.5),
                             florida_6m=ibnr_single(1000, 1.18, 6, 6, "filed_Florida_hospitals"),
                             after_window=ibnr_single(1000, 1.18, 60, 6))
ro = pd.read_csv(SB / "task5_reserving" / "task5_runoff.csv")
ro = ro[(ro.curve == "Milliman hospitals") & (ro.closing_weight == "indemnity dollars")]
out["runoff"] = dict(ibnr_share_ye1=ro.ibnr_pct.iloc[0] / 100, rbns_peak_M=ro.rbns_usd.max() / 1e6,
                     rbns_peak_ye=int(ro.year_end[ro.rbns_usd.idxmax()]), ibnr_zero_from_ye=int(ro.year_end[ro.ibnr_usd == 0].min()))
_af = SB / "derived" / "attacks_window36_e0004_e002.csv.gz"   # small extract of task2_attacks_window36.csv.gz
a = pd.read_csv(_af if _af.exists() else SB / "task2_portfolio" / "task2_attacks_window36.csv.gz", usecols=["eligibility", "days"])
days = np.sort(a[a.eligibility == 0.02].days.to_numpy())
be = 1 / (LAMBDA0 * 0.18)
out["attacks_e002"] = dict(n=len(days), median_days=float(np.median(days)), mean_days=float(days.mean()),
                           share_attacks_below_breakeven=float((days <= be).mean()),
                           share_days_below_breakeven=float(days[days <= be].sum() / days.sum()),
                           ibnr_median_M=float(np.median(days)) * c118 * (py.covered_share - py.filed_at_year_end) / 1e6,
                           ibnr_mean_M=float(days.mean()) * c118 * (py.covered_share - py.filed_at_year_end) / 1e6)

json.dump(out, open(Path(__file__).with_name("golden_computed.json"), "w"), indent=1, default=float)

# ---------------- check against the paper ----------------
P = json.load(open(Path(__file__).with_name("golden.json")))
def get(path):
    o = out
    for k in path.split("/"): o = o[k]
    return o
bad = 0
for item in P["checks"]:
    v = get(item["computed"]) * item.get("scale", 1)
    ok = abs(v - item["paper"]) <= item["tol"]
    bad += not ok
    print(f"{'OK ' if ok else 'BAD'} {item['id']:<40} paper {item['paper']:>12} computed {v:>14.4f}  ({item['where']})")
print("all match" if bad == 0 else f"{bad} mismatches")
