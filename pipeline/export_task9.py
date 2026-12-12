"""Local step: task9_m0_vs_m2.py from the paper, with np.savez added. RNG calls unchanged (seed 20261212).
Writes pipeline/task9_out/. Output CSV must equal inputs/solution_b/task9_comparison/task9_m0_vs_m2.csv (checked in tests).
"""
"""Task 9b: what the choice of model changes in the insurer's finances (499 AI hospitals).

Three models, same severity, same 36-month window, same pricing formula and risk limit:
  M0            Darryll's definition: exactly one claim per eligible attack (Poisson-like count, no hospitals, no days)
  Independent   ordinary frequency-severity model: the SAME expected number of claims as M2, but independent of each other
  M2            Task 2 portfolio model (shared vendors, hospital-days without double counting)
M0 takes every US attack as one claim for this insurer. That is the most generous reading of M0 for one insurer.
Price at 18% uplift, risk test at 36%. M0 has no uplift. The aggregate cover (5M xs 17M) is priced in M2 only.
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq
HERE = Path(__file__).resolve().parent; ROOT = HERE / "inputs" / "solution_b"; DATA = HERE / "inputs" / "darryll's files"
OUT = HERE / "task9_out"; OUT.mkdir(exist_ok=True)
d = pd.read_csv(ROOT / "task2_portfolio" / "task2_annual_draws_window36.csv.gz")
F = pd.read_csv(DATA / "04_Final_Frequency_Simulations_2026.csv", usecols=["MA_L1"]).MA_L1.to_numpy()
info = pd.read_csv(ROOT / "task2_portfolio" / "task2_run_info_window36.csv").set_index("Item").Value
N, LIMIT = int(info["AI hospitals"]), float(info["risk limit USD M"])
sev = pd.read_csv(DATA / "ARECA_Severity_Final_Parameters.csv").set_index("scenario").loc["MC01-B"]; mu, sg = sev.meanlog, sev.sdlog
def lev(cap, w): m = mu + np.log(w); a = np.log(cap); return np.exp(m + sg**2/2)*norm.cdf((a-m-sg**2)/sg) + cap*norm.sf((a-m)/sg)
om = brentq(lambda w: lev(25e6, w) - 32.9e9/117700, 1e-8, 1, xtol=1e-15); mG = lev(25e6, om)
base = (33553725/(5121*365))*(1302/1587842)
cur = pd.read_csv(ROOT / "task3_reporting_delay" / "task3_reporting_curves.csv")
KAP = np.interp(48 - np.linspace(0, 12, 2001), cur.months_after_discovery, cur.filed_Milliman_hospitals).mean()   # share inside window
B, rng = 100_000, np.random.default_rng(20261212)
def losses(cnt):
    x = np.exp(np.minimum(rng.normal(mu + np.log(om), sg, cnt.sum()), np.log(25e6))); ix = np.repeat(np.arange(B), cnt)
    return np.bincount(ix, x, B)/1e6, np.bincount(ix, np.minimum(x, 5e6), B)/1e6
v99 = lambda a: np.sort(a)[int(np.ceil(len(a)*.99)) - 1]; t99 = lambda a: np.sort(a)[-len(a)//100:].mean()
def price(G, R, cover, k=.3, ex=.25):
    rec = np.clip(R - 17, 0, 5) if cover else 0*R; P = G - R
    return ((R - rec).mean() + P.mean() + k*P.std(ddof=1) + rec.mean() + k*rec.std(ddof=1))/(1 - ex)*1e6/N
rows = []
for q, x in d.groupby("eligibility"):
    lam = {u: x.days.mean()*base*u*KAP for u in (.18, .36)}                    # expected claims, M2
    K = rng.binomial(rng.binomial(rng.choice(F, B), q*329/1874), KAP); G0, R0 = losses(K)
    M = {"M0": ((G0, R0), (G0, R0)), "Independent": (losses(rng.poisson(lam[.18], B)), losses(rng.poisson(lam[.36], B))),
         "M2": ((x.g18.to_numpy()/1e6, x.r18.to_numpy()/1e6), (x.g36.to_numpy()/1e6, x.r36.to_numpy()/1e6))}
    G2 = x.g18.to_numpy()/1e6
    # --- export (only addition to task9; RNG calls above are unchanged) ---
    for nm, ((g1, r1), (g3, r3)) in M.items():
        np.savez_compressed(OUT / f"arrays_{nm}_e{q}.npz", g118=g1, r118=r1, g136=g3, r136=r3)
    for nm, ((g1, r1), (g3, r3)) in M.items():
        need = v99(r3) > LIMIT; p = price(g1, r1, nm == "M2"); tot = p*N/1e6
        se = np.std([v99(b) for b in np.array_split(r3, 10)], ddof=1)/10**.5
        rows.append(dict(eligibility=q, model=nm, claims_18=K.mean() if nm == "M0" else lam[.18], claims_36=K.mean() if nm == "M0" else lam[.36],
            exp_gross_18=g1.mean(), exp_gross_36=g3.mean(), prob_no_loss=(g1 == 0).mean(), premium=p, premium_k0=price(g1, r1, nm == "M2", 0), premium_total=tot,
            ret_v99_36=v99(r3), v99_se=se, ret_t99_36=t99(r3), gross_v99_36=v99(g3), limit=LIMIT, needs_cover=need,
            years_over_limit_pct=100*(r3 > LIMIT).mean(), loss_ratio_if_M2=100*G2.mean()/tot, reserve_yr1=.985*g1.mean(), reserve_short_vs_M2=.985*(G2.mean()-g1.mean())))
out = pd.DataFrame(rows); out.to_csv(OUT / "task9_m0_vs_m2.csv", index=False, float_format="%.6g")
pd.set_option("display.width", 200); print("window share", KAP, "mean claim", mG); print(out.round(3).T.to_string())
# reserve for one known attack, at policy year-end: not-yet-filed covered share of cost
ibnr = .5528; a = []
for days, lab in ((86, "median"), (995, "average"), (4877, "1 in 20"), (14395, "1 in 100")):
    a.append(dict(attack=lab, days=days, M0=mG*ibnr, M2=days*base*.18*mG*ibnr, M2_36=days*base*.36*mG*ibnr))
a = pd.DataFrame(a); a.to_csv(OUT / "task9_reserve_by_attack.csv", index=False, float_format="%.6g"); print(a.round(0)); print("break-even days", 1/(base*.18))
