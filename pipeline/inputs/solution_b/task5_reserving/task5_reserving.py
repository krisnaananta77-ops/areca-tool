"""Task 5: reserving for the clinical-AI add-on under the AI Batch Clause.

Inputs
  ../task3_reporting_delay/task3_reporting_curves.csv   share of claims filed, by months after discovery
      (central: filed_Milliman_hospitals, agreed 8 Dec 2026; sensitivity: filed_Florida_hospitals)
  ../task3_reporting_delay/data/washington_claim_duration.csv  Washington OIC 2025, p.27: notice-to-close
      durations of claims closed 2020-2024, with counts and average paid indemnity per band
  ../task2_portfolio/task2_annual_draws.csv.gz   expected gross loss per policy year (2% eligibility, 18% uplift)

Method (section 4 of ARECA_SOLUTION_B.md)
  Cost per harmful hospital-day = 0.0147196 x 18% x $279,524 = $741.
  Known-attack IBNR = hospital-days x $741 x share not yet filed (Bornhuetter-Ferguson, one attack at a time).
  Attacks found during the policy year belong to it (AI Batch Clause); discovery is spread evenly through the year.
  Claims filed more than 36 months after the policy ends are not covered, so the ultimate is what is filed by then.
  RBNS = claims filed but not closed. Time to close from Washington, weighted by indemnity dollars (main) or by
  claim count (alternative). Within a band the time is spread evenly; "over 72 months" is spread over 72-120 months
  (assumption). Losses are treated as paid at closing.

  Updating the 18%: total claims from the harmful hospital-days are Poisson with mean
      0.0147196 x days x share filed x (1 + uplift).
  Individual claims cannot be labelled "caused by the AI", so only the excess over the baseline informs the uplift.
  Prior on the uplift: gamma with mean 18%, spread fitted to the 11%-25% range in section 2.1 [JUDGEMENT].
  Posterior on a grid.

Outputs: task5_worked_example.csv, task5_runoff.csv, task5_uplift_update.csv
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats, optimize

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LAM0, UPLIFT, SEV = 0.0147196, 0.18, 279_524
COST_DAY = LAM0 * UPLIFT * SEV                      # $741
WINDOW_END = 48.0                                   # months from policy start: 12 + 36-month reporting window
STEP = 0.05
S = np.arange(0, 240 + STEP / 2, STEP)              # months from policy start
D_GRID = np.linspace(0, 12, 241)[:-1] + 0.025       # discovery month, evenly through the policy year

cur = pd.read_csv(ROOT / "task3_reporting_delay" / "task3_reporting_curves.csv")


def G_of(col):
    """Share filed t months after discovery; 0 before discovery."""
    m, y = cur.months_after_discovery.to_numpy(float), cur[col].to_numpy(float)
    return lambda t: np.where(np.asarray(t) < 0, 0.0, np.interp(t, m, y))


CURVES = {"Milliman hospitals": G_of("filed_Milliman_hospitals"), "Florida hospitals": G_of("filed_Florida_hospitals")}


def filed_policy_year(G):
    """Share filed by month s from policy start (attacks discovered evenly in year 1, window closes at 48m)."""
    return G(np.minimum(S, WINDOW_END)[:, None] - D_GRID[None, :]).mean(1)


# ---------- closing pattern (Washington) ----------
wa = pd.read_csv(ROOT / "task3_reporting_delay" / "data" / "washington_claim_duration.csv")
wa = wa[wa.notice_to_close != "Total"]
lo = np.array([0, 12, 24, 36, 48, 60, 72.0]); hi = np.array([12, 24, 36, 48, 60, 72, 120.0])
W_CLOSE = {"indemnity dollars": (wa.claims_paid * wa.avg_paid_indemnity).to_numpy(float),
           "claim count": wa.claims_reported.to_numpy(float)}


def H_of(w):
    p = w / w.sum()
    return lambda x: (p * np.clip((np.asarray(x)[..., None] - lo) / (hi - lo), 0, 1)).sum(-1)


def mean_close(w):
    return float((w / w.sum() * (lo + hi) / 2).sum())


# ---------- 1. worked example ----------
DAYS = 40 * 25
ex = []
for cname, G in CURVES.items():
    Fp = filed_policy_year(G)
    ult = np.interp(WINDOW_END, S, Fp)
    cases = [("discovered evenly through the year", np.interp(12, S, Fp), ult)]
    for dm in [6.0, 11.5]:          # discovered 6 months / half a month before year-end
        cases.append((f"discovered {12 - dm:g} months before year-end", float(G(12 - dm)), float(G(WINDOW_END - dm))))
    for label, filed, u in cases:
        ex.append(dict(curve=cname, case=label, hospital_days=DAYS, cost_per_day=COST_DAY,
                       expected_all_claims=DAYS * COST_DAY, covered_share=u, filed_at_year_end=filed,
                       not_filed_share_of_covered=(u - filed) / u, ibnr=DAYS * COST_DAY * (u - filed)))
ex = pd.DataFrame(ex)
ex.to_csv(HERE / "task5_worked_example.csv", index=False, float_format="%.6g")

# ---------- 2. run-off table, 2% eligibility, 18% uplift, expected policy year ----------
d2 = pd.read_csv(ROOT / "task2_portfolio" / "task2_annual_draws.csv.gz")
g = d2[d2.eligibility == 0.02]
GROSS_ALL = g.g18.mean()                            # all claims, no reporting window
RET_SHARE = (g.r18 - g.rec18).mean() / GROSS_ALL    # share the insurer keeps after both reinsurances
ro = []
for cname, G in CURVES.items():
    Fp = filed_policy_year(G)
    ult = np.interp(WINDOW_END, S, Fp)
    dF = np.diff(Fp, prepend=0.0)
    for wname, w in W_CLOSE.items():
        H = H_of(w)
        C = np.convolve(dF, H(S))[:len(S)]          # closed by s = sum over filing times of H(s - filing time)
        for k in range(1, 11):
            s = 12.0 * k; i = int(round(s / STEP))
            filed, closed = Fp[i], C[i]
            r = dict(curve=cname, closing_weight=wname, year_end=k, months_after_policy_end=12 * (k - 1),
                     filed_pct=100 * filed / ult, closed_pct=100 * closed / ult,
                     ibnr_pct=100 * (ult - filed) / ult, rbns_pct=100 * (filed - closed) / ult)
            U = GROSS_ALL * ult
            r.update(ultimate_usd=U, ibnr_usd=U * r["ibnr_pct"] / 100, rbns_usd=U * r["rbns_pct"] / 100,
                     paid_usd=U * r["closed_pct"] / 100)
            r["reserve_usd"] = r["ibnr_usd"] + r["rbns_usd"]
            ro.append(r)
ro = pd.DataFrame(ro)
ro.to_csv(HERE / "task5_runoff.csv", index=False, float_format="%.6g")

# ---------- 3. how real claims update the 18% ----------
def fit_prior():
    def loss(a):
        dist = stats.gamma(a, scale=UPLIFT / a)
        return (dist.ppf(.025) - .11) ** 2 + (dist.ppf(.975) - .25) ** 2
    a = optimize.minimize_scalar(loss, bounds=(1, 500), method="bounded").x
    return stats.gamma(a, scale=UPLIFT / a), a


prior, A_SHAPE = fit_prior()
U_GRID = np.linspace(0, 2, 20001)
logp0 = prior.logpdf(U_GRID)
ULT_SHARE = float(np.interp(WINDOW_END, S, filed_policy_year(CURVES["Milliman hospitals"])))


def posterior(days, n_obs, filed_share=ULT_SHARE):
    base = LAM0 * days * filed_share
    mu = base * (1 + U_GRID)
    lp = logp0 + n_obs * np.log(mu) - mu            # Poisson log-likelihood (constant dropped; n may be fractional)
    p = np.exp(lp - lp.max()); p /= p.sum()
    cdf = np.cumsum(p)
    return base, (p * U_GRID).sum(), np.sqrt((p * U_GRID ** 2).sum() - (p * U_GRID).sum() ** 2), \
        U_GRID[np.searchsorted(cdf, .05)], U_GRID[np.searchsorted(cdf, .95)]


def weight_on_data(days):
    """How far the estimate moves per point of observed excess: (estimate if 36% seen - estimate if 0% seen) / 36%."""
    base = LAM0 * days * ULT_SHARE
    return (posterior(days, base * 1.36)[1] - posterior(days, base)[1]) / 0.36


up = []
for days in [1_000, 10_000, 100_000, 1_000_000]:
    for true_u in [0.0, 0.18, 0.36]:
        base = LAM0 * days * ULT_SHARE
        n = int(round(base * (1 + true_u)))
        _, m, sd, q05, q95 = posterior(days, n)
        up.append(dict(hospital_days=days, baseline_claims_expected=base, claims_observed=n,
                       observed_excess_pct=100 * (n / base - 1), posterior_mean_uplift_pct=100 * m,
                       posterior_sd_pct=100 * sd, posterior_5pct=100 * q05, posterior_95pct=100 * q95,
                       weight_on_data_pct=100 * weight_on_data(days)))
up = pd.DataFrame(up)
up.to_csv(HERE / "task5_uplift_update.csv", index=False, float_format="%.6g")

# hospital-days needed before the claims carry half the weight
half = optimize.brentq(lambda dd: weight_on_data(dd) - 0.5, 1e3, 1e7)

# ---------- print ----------
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print(f"Cost per harmful hospital-day ${COST_DAY:,.1f}")
print("Mean time to close (months): indemnity-dollar weighted %.1f, count weighted %.1f (Washington p.7: 27.1 for 2024 closures)"
      % (mean_close(W_CLOSE['indemnity dollars']), mean_close(W_CLOSE['claim count'])))
print("\nWorked example (1,000 hospital-days):")
print(ex.drop(columns=["hospital_days", "cost_per_day"]).round(4).to_string(index=False))
print(f"\nRun-off, 2% eligibility, 18% uplift: all claims ${GROSS_ALL/1e6:.3f}M a year; insurer keeps {100*RET_SHARE:.1f}%")
main = ro[(ro.curve == "Milliman hospitals") & (ro.closing_weight == "indemnity dollars")].copy()
for c in ["ultimate_usd", "ibnr_usd", "rbns_usd", "paid_usd", "reserve_usd"]:
    main[c] = (main[c] / 1e6).round(3)
for c in ["filed_pct", "closed_pct", "ibnr_pct", "rbns_pct"]:
    main[c] = main[c].round(1)
print(main.drop(columns=["curve", "closing_weight"]).to_string(index=False))
alt = ro.pivot_table(index="year_end", columns=["curve", "closing_weight"], values="reserve_usd") / 1e6
print("\nReserve (IBNR + RBNS), USD M, by curve and closing weight:\n", alt.round(3).to_string())
print(f"\nPrior on uplift: gamma shape {A_SHAPE:.1f}, mean {prior.mean():.3f}, 2.5%-97.5% "
      f"{prior.ppf(.025):.3f}-{prior.ppf(.975):.3f}, sd {prior.std():.4f}")
print(up.round(2).to_string(index=False))
print(f"Hospital-days for the claims to carry half the weight (18% observed): {half:,.0f}")
