"""Task 6: re-test the insurer's cover for AI attacks, including an annual aggregate cover.

Input: ../task2_portfolio/task2_attacks_window36.csv.gz (one row per attack that harmed portfolio hospital-days,
       100,000 simulated years per eligibility; claims filed after the 36-month window already removed).

Two bases for what the insurer pays per claim:
  "$5M retained": Darryll's per-claim layer $20M above $5M is kept; the insurer keeps at most $5M per claim.
  "$2M per claim": hospital policy limit of $2M per claim (Peak Re's published US malpractice limits are $1-2M),
                   no per-claim layer. The ordinary malpractice loss and the risk limit are recomputed with the
                   same $2M cap.
Claim severities are redrawn per attack from Darryll's MC01-B lognormal (same scaling as Task 1/2), using the
attack's claim counts, so both bases use the same claims. The 18% claims are the first half-share of the 36% claims
(as in Task 2).

Covers tested, on the insurer's retained loss:
  per attack: pays min(max(attack retained - R, 0), L), summed over the attacks discovered in the year
  annual aggregate: pays min(max(year retained - R, 0), L)
Risk limit: 1-in-100 net loss <= 2.5% of expected ordinary malpractice loss of the 499 AI hospitals.
"Clearly inside": 1-in-100 net loss + 2 simulation standard errors <= limit (10 batches of 10,000 years), and
the chance the net loss exceeds the limit + 2 standard errors <= 1% (needed for aggregate covers, whose 1-in-100
net loss sits exactly at the retention and so shows no simulation error).
Price of a cover = expected recovery + k x SD of yearly recovery, k = 30% (20% and 50% also checked).
Cost to the insurer = price - expected recovery (the reinsurer's margin): what the cover adds to the premium,
before expenses. The cheapest cover is the one inside the limit with the lowest cost.

Usage: python task6_reinsurance.py [mean claim cost capped at $25M, default 279524.2141 = 32.9e9/117,700]
  e.g. 253913 (newer Aon/ASHRM summary; Darryll's aggregate report p.9 ref [13]). The risk limit moves with it,
  because ordinary malpractice loss uses the same claim cost. Non-default runs write files with suffix _sev<cost>.

Outputs: task6_layers.csv, task6_best.csv, task6_layers.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT.parent / "darryll's files"
B, NB, K_MAIN = 100_000, 10, 0.3
import sys
SEV_MEAN = float(sys.argv[1]) if len(sys.argv) > 1 else 32.9e9 / 117700
SUF = "" if abs(SEV_MEAN - 32.9e9 / 117700) < 1 else f"_sev{SEV_MEAN:.0f}"
rng = np.random.default_rng(20261211)

info = pd.read_csv(ROOT / "task2_portfolio" / "task2_run_info_window36.csv").set_index("Item").Value
N_AI = int(info["AI hospitals"])
sev = pd.read_csv(DATA / "ARECA_Severity_Final_Parameters.csv").set_index("scenario").loc["MC01-B"]
mu, sg, UP, UR = sev.meanlog, sev.sdlog, sev.gross_limit, sev.retention
base = (33553725 / (5121 * 365)) * (1302 / 1587842)


def lev(cap, w):
    m = mu + np.log(w); a = np.log(cap)
    return np.exp(m + sg ** 2 / 2) * norm.cdf((a - m - sg ** 2) / sg) + cap * norm.sf((a - m) / sg)


om = brentq(lambda w: lev(UP, w) - SEV_MEAN, 1e-8, 1, xtol=1e-15)
LIMITS = {"$5M retained": 0.025 * 365 * base * lev(UP, om) * N_AI,      # same as Task 2: $18.73M
          "$2M per claim": 0.025 * 365 * base * lev(2e6, om) * N_AI}
CAP = {"$5M retained": UR, "$2M per claim": 2e6}

att = pd.read_csv(ROOT / "task2_portfolio" / "task2_attacks_window36.csv.gz",
                  usecols=["eligibility", "path", "claims18", "claims36", "retained36"])

PER_ATTACK = [(r, l) for r in [2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20, 25] for l in [5, 10, 15, 20, 30, 50, 100]]
AGGREGATE = [(r, l) for r in [5, 7.5, 10, 12.5, 15, 15.5, 16, 16.5, 17, 17.5] for l in [5, 10, 15, 20, 30, 50, 100]]


def var99(a): return np.sort(a)[int(np.ceil(len(a) * .99)) - 1]
def bse(a, f): v = [f(b) for b in np.array_split(a, NB)]; return np.std(v, ddof=1) / np.sqrt(NB)


rows, check = [], []
for q, g in att.groupby("eligibility"):
    path = g.path.to_numpy() - 1; n36 = g.claims36.to_numpy(); n18 = g.claims18.to_numpy(); m = len(g)
    # redraw severities, claim by claim
    a_id = np.repeat(np.arange(m), n36)
    rank = np.arange(n36.sum()) - np.repeat(np.cumsum(n36) - n36, n36)
    x = np.exp(np.minimum(rng.normal(mu + np.log(om), sg, n36.sum()), np.log(UP)))
    in18 = rank < n18[a_id]
    for basis, cap in CAP.items():
        xr = np.minimum(x, cap)
        for up, w in [("36", 1.0), ("18", in18)]:
            ra = np.bincount(a_id, xr * w, minlength=m)                 # retained per attack
            ry = np.bincount(path, ra, minlength=B)                     # retained per year
            if basis == "$5M retained" and up == "36":
                check.append(dict(eligibility=q, retained_mean_task2=g.retained36.sum() / B / 1e6,
                                  retained_mean_redrawn=ry.mean() / 1e6))
            covers = [("none", 0, 0, np.zeros(B))]
            covers += [("per attack", r, l, np.bincount(path, np.clip(ra - r * 1e6, 0, l * 1e6), minlength=B))
                       for r, l in PER_ATTACK]
            covers += [("annual aggregate", r, l, np.clip(ry - r * 1e6, 0, l * 1e6)) for r, l in AGGREGATE]
            for typ, r, l, rec in covers:
                net = ry - rec; v = var99(net); se = bse(net, var99); sd = rec.std(ddof=1)
                pex = (net > LIMITS[basis]).mean(); pex_se = np.sqrt(pex * (1 - pex) / B)
                cost_se = K_MAIN * bse(rec, lambda a: a.std(ddof=1))
                rows.append(dict(basis=basis, eligibility=q, uplift_pct=int(up), cover=typ, retention_M=r,
                                 limit_M=l, expected_retained_M=ry.mean() / 1e6, expected_recovery_M=rec.mean() / 1e6,
                                 sd_recovery_M=sd / 1e6, price_M=(rec.mean() + K_MAIN * sd) / 1e6,
                                 cost_M=K_MAIN * sd / 1e6, cost_se_M=cost_se / 1e6, cost_k20_M=0.2 * sd / 1e6, cost_k50_M=0.5 * sd / 1e6,
                                 rate_on_line=(rec.mean() + K_MAIN * sd) / (l * 1e6) if l else np.nan,
                                 pays_1_in_years=1 / max((rec > 0).mean(), 1e-12) if l else np.nan,
                                 net_VaR99_M=v / 1e6, net_VaR99_se_M=se / 1e6,
                                 risk_limit_M=LIMITS[basis] / 1e6, prob_net_over_limit=pex,
                                 inside_limit=v <= LIMITS[basis],
                                 clearly_inside=(v + 2 * se <= LIMITS[basis]) and (pex + 2 * pex_se <= 0.01)))
    print(f"eligibility {q} done", flush=True)

lay = pd.DataFrame(rows)
lay.to_csv(HERE / f"task6_layers{SUF}.csv", index=False, float_format="%.6g")

best = []
for (basis, q, up), g in lay.groupby(["basis", "eligibility", "uplift_pct"]):
    rec = dict(basis=basis, eligibility=q, uplift_pct=up, risk_limit_M=g.risk_limit_M.iloc[0],
               net_VaR99_no_cover_M=g[g.cover == "none"].net_VaR99_M.iloc[0])
    for typ in ["per attack", "annual aggregate", "any"]:
        c = g[g.clearly_inside & (g.cover != "none")] if typ == "any" else g[g.clearly_inside & (g.cover == typ)]
        if g[g.cover == "none"].clearly_inside.iloc[0]:
            rec[f"{typ}: best"] = "no cover needed"; continue
        if c.empty:
            rec[f"{typ}: best"] = "none inside limit"; continue
        b = c.sort_values(["cost_M", "price_M"]).iloc[0]
        rec[f"{typ}: best"] = f"{b.cover} ${b.limit_M:g}M xs ${b.retention_M:g}M"
        rec[f"{typ}: cost_M"] = b.cost_M; rec[f"{typ}: price_M"] = b.price_M
        rec[f"{typ}: net_VaR99_M"] = b.net_VaR99_M; rec[f"{typ}: se_M"] = b.net_VaR99_se_M
        rec[f"{typ}: cost per hospital"] = b.cost_M * 1e6 / N_AI
    best.append(rec)
best = pd.DataFrame(best)
best.to_csv(HERE / f"task6_best{SUF}.csv", index=False, float_format="%.6g")

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 60)
print(pd.DataFrame(check).round(4).to_string(index=False))
print({k: round(v / 1e6, 3) for k, v in LIMITS.items()})
print(best.T.to_string())
cols = ["cover", "retention_M", "limit_M", "expected_recovery_M", "price_M", "cost_M", "cost_se_M", "rate_on_line",
        "pays_1_in_years", "net_VaR99_M", "net_VaR99_se_M", "prob_net_over_limit", "clearly_inside"]
for basis in CAP:
    g = lay[(lay.basis == basis) & (lay.eligibility == 0.02) & (lay.uplift_pct == 36)]
    print(f"\n{basis}, 2% eligibility, 36% uplift: cheapest 6 clearly inside, plus no cover and section 2's choice")
    show = pd.concat([g[g.clearly_inside & (g.cover != "none")].sort_values("cost_M").head(6),
                      g[g.cover == "none"],
                      g[(g.cover == "per attack") & (g.retention_M == 15) & (g.limit_M == 10)],
                      g[(g.cover == "annual aggregate") & (g.retention_M == 17.5) & (g.limit_M == 5)]])
    print(show[cols].round(4).to_string(index=False))
