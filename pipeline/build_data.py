"""Writes web/public/data/* from the paper's simulation outputs (offline step).
Needs pipeline/task9_out/ (run export_task9.py once, locally).  Usage: python build_data.py [--out ../web/public/data]
"""
import argparse, hashlib, json, subprocess, shutil
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
SB = HERE / "inputs" / "solution_b"
T9 = HERE / "task9_out"
ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(HERE.parent / "web" / "public" / "data"))
OUT = Path(ap.parse_args().out); OUT.mkdir(parents=True, exist_ok=True)
EL, CS = (0.004, 0.02, 0.25), (1.18, 1.36)
LAMBDA0 = (33553725 / (5121 * 365)) * (1302 / 1587842)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_f32(name, a):
    a = np.sort(np.asarray(a, dtype=np.float64)).astype("<f4"); (OUT / name).write_bytes(a.tobytes()); return a

sources = {}   # (model, e) -> {c: (G, R)} in USD
d = pd.read_csv(SB / "task2_portfolio" / "task2_annual_draws_window36.csv.gz")
for e, x in d.groupby("eligibility"):
    sources[("M2", float(e))] = {1.18: (x.g18.to_numpy(), x.r18.to_numpy()), 1.36: (x.g36.to_numpy(), x.r36.to_numpy())}
for model in ("M0", "Independent"):
    for e in EL:
        z = np.load(T9 / f"arrays_{model}_e{e}.npz")
        sources[(model, e)] = {1.18: (z["g118"] * 1e6, z["r118"] * 1e6), 1.36: (z["g136"] * 1e6, z["r136"] * 1e6)}

scen = []
for (model, e), byc in sources.items():
    for c, (G, R) in byc.items():
        P = G - R; code = {"Independent": "IND"}.get(model, model)
        fn = f"R_{code}_e{e}_c{c}.f32"; write_f32(fn, R)
        scen.append(dict(id=f"{code}_e{e}_c{c}", model=code, e=e, c=c, file=fn, sha256=sha(OUT / fn), n=int(len(R)),
                         mean_G=float(G.mean()), mean_P=float(P.mean()), sd_P=float(P.std(ddof=1)), p_no_claim=float((G == 0).mean())))
scen.sort(key=lambda s: (s["model"], s["e"], s["c"]))

info = pd.read_csv(SB / "task2_portfolio" / "task2_run_info_window36.csv").set_index("Item").Value
try: git = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip() or "uncommitted"
except Exception: git = "uncommitted"

# attacks: harmful days per attack, e = 0.02
a = pd.read_csv(SB / "derived" / "attacks_window36_e0004_e002.csv.gz", usecols=["eligibility", "days"])
days = write_f32("attacks_D_e0.02.f32", a[a.eligibility == 0.02].days.to_numpy())
files = {"attacks_D_e0.02.f32": dict(file="attacks_D_e0.02.f32", sha256=sha(OUT / "attacks_D_e0.02.f32"), n=int(len(days)))}

# curves
cur = pd.read_csv(SB / "task3_reporting_delay" / "task3_reporting_curves.csv")
we = pd.read_csv(SB / "task5_reserving" / "task5_worked_example.csv")
def py(curve): r = we[(we.curve == curve) & (we.case == "discovered evenly through the year")].iloc[0]; return dict(kappa=float(r.covered_share), G_ye=float(r.filed_at_year_end))
ro = pd.read_csv(SB / "task5_reserving" / "task5_runoff.csv")
def runoff(curve):
    r = ro[(ro.curve == curve) & (ro.closing_weight == "indemnity dollars")]
    return [dict(year_end=int(q.year_end), ibnr=float(q.ibnr_usd), rbns=float(q.rbns_usd), paid=float(q.paid_usd), ibnr_pct=float(q.ibnr_pct), filed_pct=float(q.filed_pct)) for q in r.itertuples()]
pyr = pd.read_csv(SB / "task3_reporting_delay" / "task3_policy_year.csv")
curves = dict(t=[int(t) for t in cur.months_after_discovery],
              G=dict(Milliman=[float(v) for v in cur.filed_Milliman_hospitals], Florida=[float(v) for v in cur.filed_Florida_hospitals]),
              policy_year=dict(Milliman=py("Milliman hospitals"), Florida=py("Florida hospitals")),
              runoff=dict(Milliman=runoff("Milliman hospitals"), Florida=runoff("Florida hospitals")),
              window_outside={r.curve: dict(m12=float(r.filed_after_12m_window), m24=float(r.filed_after_24m_window), m36=float(r.filed_after_36m_window)) for r in pyr.itertuples()})
(OUT / "curves.json").write_text(json.dumps(curves, separators=(",", ":")))
shutil.copy(HERE / "golden.json", OUT / "golden.json")
t9 = pd.read_csv(SB / "task9_comparison" / "task9_m0_vs_m2.csv")
manifest = dict(schema=1, paper="ARECA_Write_Up 12 Dec 2026", generated=datetime.now(timezone.utc).isoformat(timespec="seconds"), git=git,
    constants=dict(n_ai=int(info["AI hospitals"]), EX=279524.0, lambda0=LAMBDA0, ordinary_loss=float(info["ordinary loss USD M"]) * 1e6,
                   appetite_share=0.025, per_claim_layer="20M xs 5M", coc=0.06),
    scenarios=scen, files=files, curves=dict(file="curves.json", sha256=sha(OUT / "curves.json")),
    task9_table2_e002={r.model: dict(premium=float(r.premium), prob_no_loss=float(r.prob_no_loss), loss_ratio_if_M2=float(r.loss_ratio_if_M2)) for r in t9[t9.eligibility == 0.02].itertuples()})
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
print(f"wrote {len(scen)} scenarios to {OUT}")
