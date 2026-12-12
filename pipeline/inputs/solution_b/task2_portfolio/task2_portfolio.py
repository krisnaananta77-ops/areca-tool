"""Task 2: portfolio model for one insurer with about 500 AI hospitals.

Same frequency, dwell, contagion and severity as Task 1 (Darryll's inputs, read only), but:
- n = 704 hospitals (499 use AI); attacks stay national, not scaled down.
- Each attack's harmful days and losses go to the year it is DISCOVERED (AI Batch Clause).
- Harm runs from compromise to discovery and is not cut at the calendar year.
- Overlap: a hospital-day already harmed by an earlier-starting attack stays with that attack.
- Claims at 36% uplift; the 18% claims are a random half of them (same days, same severities).
- Per-claim layer: retain $5M per claim. Attack cover: $10M xs $15M per attack on retained loss.

Outputs in this folder:
  task2_summary.csv           annual results by eligibility and uplift
  task2_vs_section5.csv       comparison with ARECA_SOLUTION_B.md section 5
  task2_annual_draws.csv.gz   one row per simulated year and eligibility
  task2_attacks.csv.gz        one row per attack that harmed at least one portfolio hospital-day
Usage: python task2_portfolio.py [paths=100000] [seed=20261209] [window_months=0]
  window_months > 0: claims filed more than that many months after the policy year ends are not covered.
  Each attack's claims are thinned by the share filed by then (Task 3 Milliman hospitals curve, months after
  discovery), assuming filing delay does not depend on claim size. Outputs then carry the suffix _window{W}.
Optional key=value arguments after the first three (for Task 7 sensitivities; defaults give the base run):
  dwell=<column of Darryll's dwell file>   e.g. T_GG_Base, T_W_R_D050, T_W_R_D220 (default T_W_Base)
  ch=<csv with a C_H column, 200,000 rows> replaces Darryll's C_H, row for row (Darryll's file is not changed)
  elig=0.02[,0.25,...]                     eligibilities to run
  tag=<name>                               added to the output suffix
"""
import sys, time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "darryll's files"
B = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261209
WIN = int(sys.argv[3]) if len(sys.argv) > 3 else 0
KV = dict(a.split("=", 1) for a in sys.argv[4:])
DCOL = KV.get("dwell", "T_W_Base")
SUF = (f"_window{WIN}" if WIN else "") + (f"_{KV['tag']}" if "tag" in KV else "")
if WIN:
    _cur = pd.read_csv(HERE.parent / "task3_reporting_delay" / "task3_reporting_curves.csv")
    def covered(disc_day):   # share of an attack's claims filed by the end of the reporting window
        return np.interp(12 + WIN - disc_day / 30.4375, _cur.months_after_discovery, _cur.filed_Milliman_hospitals)
else:
    def covered(disc_day):
        return np.ones_like(disc_day)
CH, NPRIOR = 5000, 5
ELIG = [float(x) for x in KV["elig"].split(",")] if "elig" in KV else [0.004, 0.02, 0.25]
rng = np.random.default_rng(SEED)
t0 = time.time()

F = pd.read_csv(DATA / "04_Final_Frequency_Simulations_2026.csv", usecols=["MA_L1"]).MA_L1.to_numpy()
DW = pd.read_csv(DATA / "05_Annual_Incident_Dwell_Time_Draws_2026.csv", usecols=[DCOL])[DCOL].to_numpy()
h = pd.read_csv(DATA / "ARECA_Selected_Joint_Draws.csv", usecols=["M", "L_V", "Z", "C_H"])
HM, HL, HZ, HC = (h[c].to_numpy() for c in ["M", "L_V", "Z", "C_H"])
if "ch" in KV:
    HC = pd.read_csv(KV["ch"]).C_H.to_numpy(); assert len(HC) == len(HM)
sev = pd.read_csv(DATA / "ARECA_Severity_Final_Parameters.csv").set_index("scenario").loc["MC01-B"]

VENDORS = ["Epic", "Oracle", "MEDITECH", "TruBridge", "Altera", "Other"]
n = 704
shares = np.array([.437, .219, .147, .076, .029, .092])
raw = n * shares; g = np.floor(raw).astype(int); g[np.argsort(-(raw - g))[: n - g.sum()]] += 1
ai = np.round(0.71 * g).astype(int); off = np.concatenate([[0], np.cumsum(g)[:-1]]); nAI = ai.sum()
base = (33553725 / (5121 * 365)) * (1302 / 1587842)   # baseline claims per hospital-day, 0.0147196
mu, sg, UP, UR = sev.meanlog, sev.sdlog, sev.gross_limit, sev.retention


def lev(cap, w):
    m = mu + np.log(w); a = np.log(cap)
    return np.exp(m + sg ** 2 / 2) * norm.cdf((a - m - sg ** 2) / sg) + cap * norm.sf((a - m) / sg)


om = brentq(lambda w: lev(UP, w) - 32.9e9 / 117700, 1e-8, 1, xtol=1e-15); mG = lev(UP, om)
XS, LIM = 15e6, 10e6
ORDINARY = 365 * base * mG * nAI          # ordinary malpractice loss of the AI hospitals
LIMIT = 0.025 * ORDINARY                  # risk limit: 1-in-100 net loss

curves = {}
for Z in np.unique(HZ):
    if Z == 1:
        continue
    M = HM[0]; r = M / Z * np.log((M - 1) / (M - Z))

    def fu(tau, u, M=M, Z=Z, r=r):
        x = r * Z * np.exp(-u[0]) / M
        return [1 - (M - Z) / M * r * (np.expm1(x) / x)]

    ev = lambda tau, u: u[0] - 18; ev.terminal = True
    s = solve_ivp(fu, [0, 1e5], [0.0], method="DOP853", rtol=1e-11, atol=1e-13, events=ev, dense_output=True)
    tg = np.linspace(0, s.t[-1], 40001); ug = s.sol(tg)[0]; ug[-1] = 18.0
    curves[Z] = (tg, np.maximum.accumulate(ug))


def interp_curve(x, Z, inverse):
    out = x.astype(float).copy()
    for z in np.unique(Z[Z > 1]):
        m = Z == z; tg, ug = curves[z]
        out[m] = np.interp(x[m], ug, tg) if inverse else np.interp(x[m], tg, ug)
    return out


def var99(a): return np.sort(a)[int(np.ceil(len(a) * .99)) - 1]
def tvar99(a): z = np.sort(a); return z[-len(a) // 100:].mean()
def bse(a, f): v = [f(b) for b in np.array_split(a, 10)]; return np.std(v, ddof=1) / np.sqrt(10)


res, annual_tabs, attack_tabs = [], [], []
for q in ELIG:
    pK = q * 329 / 1874
    A = {k: np.zeros(B) for k in ["days", "add", "g18", "r18", "g36", "r36", "rec18", "rec36", "natt", "natt_hit"]}
    att_cols = {k: [] for k in ["path", "discovery_day", "vendor", "Z", "hospitals_hit", "days", "days_additive",
                                "claims18", "gross18", "retained18", "claims36", "gross36", "retained36"]}
    att_days_all, att_r36_all = [], []
    for c0 in range(0, B, CH):
        bc = min(CH, B - c0)
        ks = [rng.binomial(F[rng.integers(len(F), size=bc)], pK) for _ in range(NPRIOR + 1)]
        path = np.concatenate([np.repeat(np.arange(bc), k) for k in ks])
        yr = np.concatenate([np.full(k.sum(), y) for y, k in enumerate(ks)])
        start = rng.uniform(0, 365, len(path)) - 365 * yr
        dur = DW[rng.integers(len(DW), size=len(path))]; disc = start + dur
        keep = disc > -1200                       # could still overlap an attack discovered this year
        path, start, dur, disc = path[keep], start[keep], dur[keep], disc[keep]; na = len(path)
        j = rng.integers(len(HM), size=na); v = rng.choice(6, size=na, p=shares)
        L, Z, C = HL[j], HZ[j], HC[j]
        p = np.clip(-np.expm1(-C * (-np.expm1(-interp_curve(dur / L, Z, False)))), 0, 1)
        H = rng.binomial(ai[v], p)
        e = np.repeat(np.arange(na), H)
        w = rng.uniform(0, 1, len(e)) * p[e]
        t = np.clip(L[e] * interp_curve(-np.log1p(-np.minimum(-np.log1p(-w) / C[e], 1 - 1e-16)), Z[e], True), 0, dur[e])
        hs, he = start[e] + t, disc[e]
        ids = np.empty(len(e), int); pos = 0
        for i in np.nonzero(H)[0]:
            ids[pos:pos + H[i]] = off[v[i]] + rng.choice(ai[v[i]], H[i], replace=False); pos += H[i]
        key = path[e] * n + ids; o = np.lexsort((hs, key))
        k2, s2, e2, a2 = key[o], hs[o], he[o], e[o]
        big = k2 * 4000.0 + 2000.0
        prev = np.concatenate([[-np.inf], np.maximum.accumulate(e2 + big)[:-1]])
        own = np.clip(e2 + big - np.maximum(s2 + big, prev), 0, None)
        adays = np.bincount(a2, own, minlength=na); addd = np.bincount(e, he - hs, minlength=na)
        sel = (disc >= 0) & (disc < 365)
        ps, dsel = path[sel], adays[sel]
        A["days"][c0:c0 + bc] = np.bincount(ps, dsel, minlength=bc)
        A["add"][c0:c0 + bc] = np.bincount(ps, addd[sel], minlength=bc)
        A["natt"][c0:c0 + bc] = np.bincount(ps, minlength=bc)
        A["natt_hit"][c0:c0 + bc] = np.bincount(ps, dsel > 0, minlength=bc)
        N36 = rng.poisson(base * .36 * dsel * covered(disc[sel])); N18 = rng.binomial(N36, .5)
        m = len(dsel); att = np.repeat(np.arange(m), N36)
        rank = np.arange(N36.sum()) - np.repeat(np.cumsum(N36) - N36, N36)
        x = np.exp(np.minimum(rng.normal(mu + np.log(om), sg, N36.sum()), np.log(UP))); xr = np.minimum(x, UR)
        in18 = rank < N18[att]
        g36 = np.bincount(att, x, minlength=m); r36 = np.bincount(att, xr, minlength=m)
        g18 = np.bincount(att, x * in18, minlength=m); r18 = np.bincount(att, xr * in18, minlength=m)
        for nm, val in [("g36", g36), ("r36", r36), ("g18", g18), ("r18", r18),
                        ("rec36", np.clip(r36 - XS, 0, LIM)), ("rec18", np.clip(r18 - XS, 0, LIM))]:
            A[nm][c0:c0 + bc] = np.bincount(ps, val, minlength=bc)
        att_days_all.append(dsel); att_r36_all.append(r36)
        hit = dsel > 0
        for nm, val in [("path", ps + c0 + 1), ("discovery_day", disc[sel]), ("vendor", v[sel]), ("Z", Z[sel]),
                        ("hospitals_hit", H[sel]), ("days", dsel), ("days_additive", addd[sel]),
                        ("claims18", N18), ("gross18", g18), ("retained18", r18),
                        ("claims36", N36), ("gross36", g36), ("retained36", r36)]:
            att_cols[nm].append(val[hit])
    att_days_all = np.concatenate(att_days_all); att_r36_all = np.concatenate(att_r36_all)
    for up in ["18", "36"]:
        G, R, REC = A["g" + up], A["r" + up], A["rec" + up]; NET = R - REC
        res.append(dict(
            eligibility=q, uplift_pct=int(up),
            harmful_days_per_hospital=A["days"].mean() / nAI,
            harmful_days_per_hospital_no_merging=A["add"].mean() / nAI,
            attacks_discovered_per_year=A["natt"].mean(), attacks_harming_portfolio_per_year=A["natt_hit"].mean(),
            days_per_harming_attack=att_days_all[att_days_all > 0].mean(),
            mean_gross=G.mean() / 1e6, mean_gross_mcse=G.std(ddof=1) / np.sqrt(B) / 1e6,
            mean_retained=R.mean() / 1e6, mean_perclaim_layer=(G - R).mean() / 1e6,
            mean_attack_cover=REC.mean() / 1e6,
            gross_share_of_ordinary_pct=100 * G.mean() / ORDINARY,
            gross_VaR99=var99(G) / 1e6,
            retained_VaR99=var99(R) / 1e6, retained_VaR99_mcse=bse(R, var99) / 1e6,
            retained_TVaR99=tvar99(R) / 1e6,
            net_VaR99=var99(NET) / 1e6, net_VaR99_mcse=bse(NET, var99) / 1e6, net_TVaR99=tvar99(NET) / 1e6,
            risk_limit=LIMIT / 1e6, net_inside_limit=var99(NET) <= LIMIT,
            prob_attack_cover_pays=(REC > 0).mean(), attack_cover_pays_1_in=1 / max((REC > 0).mean(), 1e-12),
            share_attacks_retained_over_15M=(att_r36_all > XS).mean() if up == "36" else np.nan))
    annual_tabs.append(pd.DataFrame({"eligibility": q, "year": np.arange(1, B + 1),
                                     **{k: A[k] for k in ["natt", "natt_hit", "days", "add", "g18", "r18", "rec18",
                                                          "g36", "r36", "rec36"]}}).rename(columns={
        "natt": "attacks", "natt_hit": "attacks_harming", "add": "days_no_merging"}))
    at = pd.DataFrame({k: np.concatenate(vv) for k, vv in att_cols.items()})
    at.insert(0, "eligibility", q); at["vendor"] = np.array(VENDORS)[at.vendor]
    attack_tabs.append(at)
    print(f"eligibility {q}: done at {time.time() - t0:.0f}s", flush=True)

out = pd.DataFrame(res)
out.to_csv(HERE / f"task2_summary{SUF}.csv", index=False)

# Comparison with ARECA_SOLUTION_B.md section 5 (quick check, simplified)
s5 = [("Harmful days per hospital-year", None, [0.66, 3.24, 37.9], "harmful_days_per_hospital"),
      ("Expected gross loss, 18% uplift", 18, [0.25, 1.19, 14.8], "mean_gross"),
      ("Expected gross loss, 36% uplift", 36, [0.48, 2.37, 29.8], "mean_gross"),
      ("1-in-100 after per-claim layer, 36%", 36, [8.6, 22.2, 77.9], "retained_VaR99"),
      ("1-in-100 after per-claim and attack cover, 36%", 36, [8.6, 16.8, 64.9], "net_VaR99"),
      ("Attack cover pays 1 year in, 36%", 36, [260, 52, 5], "attack_cover_pays_1_in")]
rows = []
for label, up, vals, col in s5:
    for q, sv in zip([0.004, 0.02, 0.25], vals):
        if q not in ELIG:
            continue
        mv = out.loc[(out.eligibility == q) & (out.uplift_pct == (up or 36)), col].iloc[0]
        gap = 100 * (mv / sv - 1)
        rows.append(dict(item=label, eligibility=q, section5=sv, model=mv, gap_pct=gap, over_10pct=abs(gap) > 10))
cmp = pd.DataFrame(rows)
cmp.to_csv(HERE / f"task2_vs_section5{SUF}.csv", index=False)

pd.concat(annual_tabs).to_csv(HERE / f"task2_annual_draws{SUF}.csv.gz", index=False, float_format="%.6g")
pd.concat(attack_tabs).to_csv(HERE / f"task2_attacks{SUF}.csv.gz", index=False, float_format="%.6g")
pd.DataFrame({"Item": ["paths", "seed", "hospitals", "AI hospitals", "AI by vendor", "ordinary loss USD M",
                       "risk limit USD M", "cost per harmful day 18%", "cost per harmful day 36%", "runtime s", "reporting window months",
                       "dwell column", "C_H file"],
              "Value": [B, SEED, n, nAI, str(dict(zip(VENDORS, ai.tolist()))), ORDINARY / 1e6, LIMIT / 1e6,
                        base * .18 * mG, base * .36 * mG, time.time() - t0, WIN, DCOL, KV.get("ch", "Darryll's")]}
             ).to_csv(HERE / f"task2_run_info{SUF}.csv", index=False)
pd.set_option("display.width", 250)
print(out.T.to_string())
print(cmp.to_string(index=False))
