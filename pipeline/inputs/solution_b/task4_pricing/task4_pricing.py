"""Task 4: premium per AI hospital for the clinical-AI add-on to hospital malpractice cover.

Input: ../task2_portfolio/task2_annual_draws_window36.csv.gz (100,000 simulated years per eligibility, 499 AI hospitals,
claims filed more than 36 months after the policy ends removed,
losses by the year the attack is discovered, as under the AI Batch Clause).

Premium formula (ARECA_SOLUTION_B.md section 4):
    premium = (expected retained loss + reinsurance cost) / (1 - expense ratio)
  - retained loss = what the insurer keeps: each claim capped at $5M, less the aggregate cover's recovery.
  - reinsurance cost, priced layer by layer with the standard-deviation principle:
        cost = expected payout + k x standard deviation of the yearly payout
      per-claim layer: $20M above $5M per claim (Darryll's);
      aggregate cover: $5M above $17M of the insurer's retained loss in the year (Task 6; agreed 8 Dec 2026, passes the risk limit at both Aon claim costs;
                       replaced the per-attack $10M above $15M cover). Same cover at every eligibility.
  - k = reinsurer's margin: 20%, 30% or 50% of SD ([JUDGEMENT], no source). 30% shown as the middle case.
  - expense ratio 25% (22.4% / 24.1% / 27.4% reported for 2024 by Medical Protective, Physicians Insurance and
    The Doctors Company; Washington OIC 2025 report, Appendix A).
No capital charge is included (section 4 formula); stated as a limit in the results.

Outputs: task4_premium.csv (all combinations), task4_premium_main.csv (k = 30%, expenses 25%).
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
# Task 2 run with the 36-month reporting window: claims filed later than 36 months after the policy ends are not
# covered, so they are left out of the loss (corrected 8 Dec 2026; the first version priced every claim).
draws = pd.read_csv(HERE.parent / "task2_portfolio" / "task2_annual_draws_window36.csv.gz")
info = pd.read_csv(HERE.parent / "task2_portfolio" / "task2_run_info_window36.csv").set_index("Item").Value
N_AI = int(info["AI hospitals"])
ORDINARY_PER_HOSP = float(info["ordinary loss USD M"]) * 1e6 / N_AI     # Darryll's illustrative baseline, $1.50M
AGG_XS, AGG_LIM = 17.0e6, 5e6                                          # annual aggregate cover (Task 6)

rows = []
for q, d in draws.groupby("eligibility"):
    B = len(d)
    for up in ["18", "36"]:
        G, R, REC = d["g" + up].to_numpy(), d["r" + up].to_numpy(), np.clip(d["r" + up].to_numpy() - AGG_XS, 0, AGG_LIM)
        PC = G - R                    # per-claim layer payout
        NET = R - REC                 # insurer keeps
        for k in [0.2, 0.3, 0.5]:
            for exp_ratio in [0.224, 0.25, 0.274]:
                pc_cost = PC.mean() + k * PC.std(ddof=1)
                ac_cost = REC.mean() + k * REC.std(ddof=1)
                prem = (NET.mean() + pc_cost + ac_cost) / (1 - exp_ratio)
                # simulation error of the whole premium (SD terms included): 50 batches of 2,000 years
                pb = [(NET[b].mean() + PC[b].mean() + k * PC[b].std(ddof=1) + REC[b].mean() + k * REC[b].std(ddof=1))
                      / (1 - exp_ratio) / N_AI for b in np.array_split(np.arange(B), 50)]
                rows.append(dict(
                    premium_per_hospital_batch_se=np.std(pb, ddof=1) / np.sqrt(50),
                    eligibility=q, uplift_pct=int(up), reinsurer_margin_k=k, expense_ratio=exp_ratio,
                    expected_gross=G.mean(), expected_retained=NET.mean(),
                    perclaim_expected=PC.mean(), perclaim_sd=PC.std(ddof=1), perclaim_cost=pc_cost,
                    cover_expected=REC.mean(), cover_sd=REC.std(ddof=1), cover_cost=ac_cost,
                    cover_rate_on_line=ac_cost / AGG_LIM,
                    expenses=prem * exp_ratio, premium_total=prem,
                    premium_per_hospital=prem / N_AI,
                    premium_per_hospital_mcse=G.std(ddof=1) / np.sqrt(B) / (1 - exp_ratio) / N_AI,
                    gross_cost_per_hospital=G.mean() / N_AI,
                    premium_pct_of_ordinary_loss=100 * prem / N_AI / ORDINARY_PER_HOSP,
                    loading_over_gross_pct=100 * (prem / G.mean() - 1)))
out = pd.DataFrame(rows)
out.to_csv(HERE / "task4_premium.csv", index=False, float_format="%.6g")

main = out[(out.reinsurer_margin_k == 0.3) & (out.expense_ratio == 0.25)].copy()
main.to_csv(HERE / "task4_premium_main.csv", index=False, float_format="%.6g")

pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
show = main.copy()
for c in ["expected_gross", "expected_retained", "perclaim_cost", "cover_cost", "expenses", "premium_total"]:
    show[c] = (show[c] / 1e6).round(3)
show = show[["eligibility", "uplift_pct", "expected_gross", "expected_retained", "perclaim_cost", "cover_cost",
             "expenses", "premium_total", "premium_per_hospital", "premium_per_hospital_mcse",
             "gross_cost_per_hospital", "premium_pct_of_ordinary_loss", "loading_over_gross_pct", "cover_rate_on_line"]]
print(f"AI hospitals {N_AI}; ordinary malpractice expected loss per hospital ${ORDINARY_PER_HOSP:,.0f}")
print(show.round(4).T.to_string())
rng = out.groupby(["eligibility", "uplift_pct"]).premium_per_hospital.agg(["min", "max"]).round(0)
print("\nPremium per hospital, range over k in {20,30,50}% and expenses in {22.4,25,27.4}%:\n", rng.to_string())
