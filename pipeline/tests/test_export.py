"""Re-reads the exported data files (web/public/data), recomputes every golden check with the reference conventions, asserts they pass."""
import hashlib, json, math
from pathlib import Path
import numpy as np, pytest

HERE = Path(__file__).resolve().parents[1]
DATA = HERE.parent / "web" / "public" / "data"
M = json.loads((DATA / "manifest.json").read_text())
GOLD = json.loads((HERE / "golden.json").read_text())
CUR = json.loads((DATA / "curves.json").read_text())
C = M["constants"]; N_AI, EX, L0 = C["n_ai"], C["EX"], C["lambda0"]
APP = C["appetite_share"] * C["ordinary_loss"]
THETA, K, ATT, LIM = 0.25, 0.30, 17e6, 5e6
SC = {s["id"]: s for s in M["scenarios"]}

def load(sid): return np.fromfile(DATA / SC[sid]["file"], dtype="<f4").astype(np.float64)
def var(s, p): return s[math.ceil(len(s) * p) - 1]
def tvar99(s): return s[-(len(s) // 100):].mean()
def sd(a): return a.std(ddof=1)

def premium(sid, cover=True, att=ATT, lim=LIM):
    R, s = load(sid), SC[sid]
    A = np.clip(R - att, 0, lim) if cover else np.zeros_like(R); net = R - A
    parts = dict(kept=net.mean(), pc_exp=s["mean_P"], pc_margin=K * s["sd_P"], agg=A.mean() + K * sd(A))
    tot = sum(parts.values()) / (1 - THETA); parts["expenses"] = tot * THETA
    return tot / N_AI, {k: v / N_AI for k, v in parts.items()}

def reins(R, att, lim):
    A = np.clip(R - att, 0, lim); net = R - A
    return dict(margin=K * sd(A) / 1e6, price=(A.mean() + K * sd(A)) / 1e6, var99=var(net, .99) / 1e6, tvar99=tvar99(net) / 1e6,
                var995=var(net, .995) / 1e6, over=(net > APP).mean(), pays_1_in=1 / max((A > 0).mean(), 1e-12))

def G(t, p="Milliman"): return float(np.interp(t, CUR["t"], CUR["G"][p]))

def computed():
    out = {}
    for e in (0.004, 0.02, 0.25):
        p, parts = premium(f"M2_e{e}_c1.18"); R36 = load(f"M2_e{e}_c1.36")
        out[f"e{e}"] = dict(premium_c118=p, parts_c118=parts, exp_gross_per_hosp_c118=SC[f"M2_e{e}_c1.18"]["mean_G"] / N_AI,
                            no_claim_share=SC[f"M2_e{e}_c1.18"]["p_no_claim"], var99_ret_c136=var(R36, .99) / 1e6, tvar99_ret_c136=tvar99(R36) / 1e6)
    R = load("M2_e0.02_c1.36")
    t3 = {"none": reins(R, 1e18, 0), "5xs17": reins(R, 17e6, 5e6), "10xs17": reins(R, 17e6, 10e6), "20xs17": reins(R, 17e6, 20e6)}
    out["table3_e002_c136"] = t3
    fr = t3["none"]["var99"] - t3["5xs17"]["var99"]
    out["capital"] = dict(freed_M=fr, worth_M_at_6pct=fr * C["coc"], margin_share_of_premium=t3["5xs17"]["margin"] * 1e6 / (out["e0.02"]["premium_c118"] * N_AI))
    py = CUR["policy_year"]["Milliman"]; kap, gye = py["kappa"], py["G_ye"]; c118 = L0 * 0.18 * EX
    out["reserve"] = dict(lambda_c118=L0 * .18, cost_per_day_c118=c118, kappa=kap, G_yearend=gye, ibnr_1000_days=1000 * c118 * (kap - gye),
                          ibnr_c111=1000 * L0 * .11 * EX * (kap - gye), ibnr_c125=1000 * L0 * .25 * EX * (kap - gye), breakeven_days=1 / (L0 * .18), m0_reserve=EX * (kap - gye))
    def single(D, c, t, w0, p="Milliman"): w = w0 + 36; return D * L0 * (c - 1) * EX * (G(w, p) - G(min(t, w), p))
    out["reserve_single"] = dict(milliman_6m=single(1000, 1.18, 6, 6), milliman_05m=single(1000, 1.18, .5, .5), florida_6m=single(1000, 1.18, 6, 6, "Florida"), after_window=single(1000, 1.18, 60, 6))
    ro = CUR["runoff"]["Milliman"]; pk = max(ro, key=lambda r: r["rbns"])
    out["runoff"] = dict(ibnr_share_ye1=ro[0]["ibnr_pct"] / 100, rbns_peak_M=pk["rbns"] / 1e6, rbns_peak_ye=pk["year_end"], ibnr_zero_from_ye=min(r["year_end"] for r in ro if r["ibnr"] == 0))
    days = np.fromfile(DATA / "attacks_D_e0.02.f32", dtype="<f4").astype(np.float64); be = 1 / (L0 * .18)
    out["attacks_e002"] = dict(share_attacks_below_breakeven=(days <= be).mean(), share_days_below_breakeven=days[days <= be].sum() / days.sum(),
                               ibnr_median_M=np.median(days) * c118 * (kap - gye) / 1e6, ibnr_mean_M=days.mean() * c118 * (kap - gye) / 1e6)
    return out

OUT = computed()
def get(path):
    o = OUT
    for k in path.split("/"): o = o[k]
    return o

@pytest.mark.parametrize("item", GOLD["checks"], ids=lambda i: i["id"])
def test_golden_check(item):
    v = get(item["computed"]) * item.get("scale", 1)
    assert abs(v - item["paper"]) <= item["tol"], f'{item["id"]}: paper {item["paper"]} computed {v}'

def table2(model):
    p, _ = premium(f"{model}_e0.02_c1.18", cover=(model == "M2")); R = load(f"{model}_e0.02_c1.36")
    s = SC[f"{model}_e0.02_c1.18"]
    return dict(premium=p, no_claim=s["p_no_claim"], var99=var(R, .99) / 1e6, tvar99=tvar99(R) / 1e6, G=s["mean_G"])

T2 = {m: table2(m) for m in ("M0", "IND", "M2")}
T9 = {"m0_premium": T2["M0"]["premium"], "indep_premium": T2["IND"]["premium"], "m2_premium": T2["M2"]["premium"],
      "m0_no_claim": T2["M0"]["no_claim"], "indep_no_claim": T2["IND"]["no_claim"],
      "m0_var99": T2["M0"]["var99"], "indep_var99": T2["IND"]["var99"], "m0_tvar99": T2["M0"]["tvar99"], "indep_tvar99": T2["IND"]["tvar99"],
      "m0_cheaper_pct": 100 * (1 - T2["M0"]["premium"] / T2["M2"]["premium"]),
      "combined_ratio_if_m2": 100 * T2["M2"]["G"] / (T2["M0"]["premium"] * N_AI) + 25}

@pytest.mark.parametrize("item", GOLD["task9_checks"], ids=lambda i: i["id"])
def test_table2_check(item):
    v = T9[item["id"]]
    assert abs(v - item["paper"]) <= item["tol"], f'{item["id"]}: paper {item["paper"]} computed {v}'

def test_files_sorted_n_and_sha():
    assert len(M["scenarios"]) == 18
    for s in M["scenarios"]:
        raw = (DATA / s["file"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == s["sha256"], s["id"]
        a = np.frombuffer(raw, dtype="<f4"); assert len(a) == s["n"] == 100_000 and (np.diff(a) >= 0).all(), s["id"]
    f = M["files"]["attacks_D_e0.02.f32"]; raw = (DATA / f["file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == f["sha256"]; assert (np.diff(np.frombuffer(raw, dtype="<f4")) >= 0).all()
    assert hashlib.sha256((DATA / "curves.json").read_bytes()).hexdigest() == M["curves"]["sha256"]

def test_golden_copy_unchanged():
    assert (DATA / "golden.json").read_bytes() == (HERE / "golden.json").read_bytes()

def test_task9_csv_reproduced_if_local():
    mine = HERE / "task9_out" / "task9_m0_vs_m2.csv"
    if not mine.exists(): pytest.skip("run export_task9.py locally to check")
    assert mine.read_bytes() == (HERE / "inputs" / "solution_b" / "task9_comparison" / "task9_m0_vs_m2.csv").read_bytes()
