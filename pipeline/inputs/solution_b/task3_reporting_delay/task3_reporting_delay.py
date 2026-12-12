"""Task 3: how long after an attack is discovered do the claims get filed?

Inputs (see data/SOURCES.md):
  data/florida_plcr_lag_counts.csv       Florida closed claims, injury to report-to-insurer lag, injury years 2006-2020
  data/milliman_fig12_report_pattern.csv  Milliman 2025, hospital database, injury to report lag by month
  Darryll's dwell and contagion draws     to get the time from injury to discovery (read only)

Method
  1. Reporting curve F(m) = share of claims reported within m months of the injury.
     - Florida hospitals and Florida all claims: injury years 2010-2015 (closed by now; earlier years contain a
       block of hospital claims reported 5-10 years late, which looks like a bulk data load).
     - Milliman hospitals: 48 monthly bars; the 3.4% not shown is spread evenly over months 48-120 (assumption).
     Within a bin the lag is spread evenly.
  2. Injuries happen during the hidden days, before discovery. A = discovery date - injury date.
     Hidden-harm intervals for a hit hospital come from Darryll's dwell and contagion draws; injuries are spread
     evenly over each interval, so long intervals carry more injuries.
  3. Share not yet filed t months after discovery = average over A of 1 - F(t + A).
  4. Policy-year view: attacks discovered evenly through the year; the AI Batch Clause puts their claims in that
     policy year. Also the share filed after a reporting window of 12, 24 or 36 months after the policy ends.

Outputs: task3_not_yet_filed.csv, task3_policy_year.csv, task3_reporting_curves.csv, task3_reporting_curves.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "darryll's files"
rng = np.random.default_rng(20261210)
MON = 30.4375                       # days per month
COHORT = range(2010, 2016)          # Florida injury years used
T_OUT = [0, 6, 12, 24, 36]          # months after discovery

# ---------- 1. reporting curves ----------
fl = pd.read_csv(HERE / "data" / "florida_plcr_lag_counts.csv")
bcols = [c for c in fl.columns if c.startswith("b")]
lo = np.array([float(c[1:].split("_")[0]) for c in bcols])
hi = np.array([float(c.split("_")[1]) if c.split("_")[1] != "inf" else 180.0 for c in bcols])  # last bin spread to 180m


def curve_from_bins(counts, lo, hi):
    p = counts / counts.sum()
    def F(m):
        m = np.asarray(m, float)[..., None]
        return (p * np.clip((m - lo) / (hi - lo), 0, 1)).sum(-1)
    return F


curves = {}
for grp, label in [("hospital", "Florida hospitals"), ("all", "Florida all claims")]:
    sel = fl[(fl.measure == "occ_to_report") & (fl.group == grp) & fl.injury_year.isin(COHORT)]
    curves[label] = curve_from_bins(sel[bcols].to_numpy(float).sum(0), lo, hi)
    # single-year curves, for the range shown in the table
    curves[label + "|years"] = [curve_from_bins(r, lo, hi) for r in sel[bcols].to_numpy(float)]

mil = pd.read_csv(HERE / "data" / "milliman_fig12_report_pattern.csv")
mp = mil.bar_height_svg.to_numpy() / 12.8012 / 100          # share per month (SVG scale: 5% = 64.006 units)
rest = max(0.0, 1 - mp.sum())
m_lo = np.concatenate([np.arange(48.0), [48.0]]); m_hi = np.concatenate([np.arange(1.0, 49.0), [120.0]])
curves["Milliman hospitals"] = curve_from_bins(np.concatenate([mp, [rest]]), m_lo, m_hi)
MAIN = ["Florida hospitals", "Milliman hospitals", "Florida all claims"]

# ---------- 2. time from injury to discovery (A), from Darryll's model ----------
DW = pd.read_csv(DATA / "05_Annual_Incident_Dwell_Time_Draws_2026.csv", usecols=["T_W_Base"]).T_W_Base.to_numpy()
h = pd.read_csv(DATA / "ARECA_Selected_Joint_Draws.csv", usecols=["M", "L_V", "Z", "C_H"])
HM, HL, HZ, HC = (h[c].to_numpy() for c in ["M", "L_V", "Z", "C_H"])
sir = {}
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
    sir[Z] = (tg, np.maximum.accumulate(ug))


def interp_curve(x, Z, inverse):
    out = x.astype(float).copy()
    for z in np.unique(Z[Z > 1]):
        m = Z == z; tg, ug = sir[z]
        out[m] = np.interp(x[m], ug, tg) if inverse else np.interp(x[m], tg, ug)
    return out


N = 400000
D = DW[rng.integers(len(DW), size=N)]; j = rng.integers(len(HM), size=N)
L, Z, C = HL[j], HZ[j], HC[j]
p = np.clip(-np.expm1(-C * (-np.expm1(-interp_curve(D / L, Z, False)))), 0, 1)   # chance a hospital is hit
w = rng.uniform(0, 1, N) * p
U = np.clip(L * interp_curve(-np.log1p(-np.minimum(-np.log1p(-w) / C, 1 - 1e-16)), Z, True), 0, D)
T = D - U                                            # hidden harmful days at one hit hospital
wt = p * T                                           # injuries are proportional to hit chance x harmful days
keep = wt > 0
A = (T * rng.uniform(0, 1, N))[keep] / MON           # months from injury to discovery
wA = wt[keep] / wt[keep].sum()
idx = rng.choice(len(A), size=200000, p=wA); A_s = A[idx]
a_stats = {"mean_months": A_s.mean(), "median_months": np.median(A_s), "p90_months": np.quantile(A_s, .9)}

# Discretise A on a 0.05-month grid, then average F(t + A) by convolution on the same grid.
STEP = 0.05
a_pmf = np.bincount(np.round(A_s / STEP).astype(int)) / len(A_s)
GRID = np.arange(0, 200 + STEP / 2, STEP)
_cache = {}


def not_filed(F, t):
    """Share of claims not yet filed t months after discovery."""
    key = id(F)
    if key not in _cache:
        Fg = F(np.arange(len(GRID) + len(a_pmf)) * STEP)            # F on t + a for every grid t
        G = np.array([np.dot(a_pmf, Fg[i:i + len(a_pmf)]) for i in range(len(GRID))])
        _cache[key] = 1 - G
    return np.interp(np.atleast_1d(np.asarray(t, float)), GRID, _cache[key])


# ---------- 3. main table ----------
rows = []
for name in MAIN:
    F = curves[name]
    row = {"curve": name, "basis": "after discovery"}
    row.update({f"{t}m": v for t, v in zip(T_OUT, not_filed(F, T_OUT))})
    rows.append(row)
    row0 = {"curve": name, "basis": "after injury (reference)"}
    row0.update({f"{t}m": 1 - float(F(t)) for t in T_OUT})
    rows.append(row0)
    if name + "|years" in curves:          # range over single injury years 2010-2015
        vals = np.array([not_filed(Fy, T_OUT) for Fy in curves[name + "|years"]])
        rows.append({"curve": name, "basis": "after discovery, lowest single year",
                     **{f"{t}m": v for t, v in zip(T_OUT, vals.min(0))}})
        rows.append({"curve": name, "basis": "after discovery, highest single year",
                     **{f"{t}m": v for t, v in zip(T_OUT, vals.max(0))}})
tab = pd.DataFrame(rows)
tab.to_csv(HERE / "task3_not_yet_filed.csv", index=False, float_format="%.4f")

# ---------- 4. policy-year view ----------
d = np.linspace(0, 12, 241)[:-1] + 0.025     # discovery month within the policy year (evenly spread)
prow = []
for name in MAIN:
    F = curves[name]
    rec = {"curve": name, "not_filed_at_policy_year_end": not_filed(F, 12 - d).mean()}
    for W in [12, 24, 36]:
        rec[f"filed_after_{W}m_window"] = not_filed(F, 12 - d + W).mean()
    prow.append(rec)
pol = pd.DataFrame(prow)
pol.to_csv(HERE / "task3_policy_year.csv", index=False, float_format="%.4f")

# ---------- 5. monthly curves for later tasks ----------
mgrid = np.arange(0, 121)
cur = pd.DataFrame({"months_after_discovery": mgrid,
                    **{f"filed_{n.replace(' ', '_')}": 1 - not_filed(curves[n], mgrid) for n in MAIN}})
cur.to_csv(HERE / "task3_reporting_curves.csv", index=False, float_format="%.5f")

# ---------- 6. chart ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
COL = {"Florida hospitals": "#257de0", "Milliman hospitals": "#f47230", "Florida all claims": "#00b894"}
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
for n in MAIN:
    y = 100 * cur[f"filed_{n.replace(' ', '_')}"]
    ax.plot(cur.months_after_discovery, y, color=COL[n], lw=2, label=n)
for t in T_OUT[1:]:
    ax.axvline(t, color="#e6e6e6", lw=1, zorder=0)
ax.set_xlim(0, 60); ax.set_ylim(0, 100)
ax.set_xticks([0, 6, 12, 24, 36, 48, 60])
ax.set_xlabel("Months after the attack is discovered", color="#666666")
ax.set_ylabel("Claims filed so far (%)", color="#666666")
ax.set_title("Share of claims filed, by months after discovery", loc="left", fontsize=11, color="#191919")
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
for s in ["left", "bottom"]:
    ax.spines[s].set_color("#c8c8c8")
ax.tick_params(colors="#666666", labelsize=8.5)
ax.grid(axis="y", color="#efefef", lw=1); ax.set_axisbelow(True)
ax.legend(frameon=False, fontsize=8.5, loc="lower right")
fig.text(0.01, 0.01, "Sources: Florida OIR closed claims (injury years 2010-2015); Milliman 2025 Figure 12. "
         "Injury-to-discovery gap from Darryll's dwell and contagion draws.", fontsize=7, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE / "task3_reporting_curves.png")

pd.set_option("display.width", 200)
print("Injury-to-discovery gap (months):", {k: round(v, 2) for k, v in a_stats.items()})
print("Milliman share beyond 48 months (spread to 120m):", round(rest, 4))
print((tab.set_index(["curve", "basis"]) * 100).round(1).to_string())
print((pol.set_index("curve") * 100).round(1).to_string())
