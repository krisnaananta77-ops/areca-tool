# Task 3 data sources (all opened on 8 December 2026)

## florida_plcr_lag_counts.csv
- Source: Florida Office of Insurance Regulation, Professional Liability Closed Claims (PLCR) search,
  https://plcrsearch.floir.gov/ (linked from https://floir.gov/tools-and-data/professional-liability-tracking-system).
- Query: Medical Professional Liability (MPL), one search per "Date Injury Occurred" calendar year, 2006 to 2020.
  Every closed claim returned was used. Run in the browser on 8 Dec 2026; only lag counts were kept, no names.
- Fields used: Date Injury Occurred, Date Injury Reported, Date Suit Filed, Final Disposition Date, Insured Name.
- Field meaning, from Florida Statutes s. 627.912(2): "(c) The date of the occurrence which created the claim",
  "(d) The date the claim was reported to the insurer or self-insurer", "(f) The date of suit, if filed".
- Which claims are in the database (s. 627.912(1)(c)): closed by judgment, by a settlement including indemnity of
  at least $1, by final indemnity payment, or closed without indemnity but with loss adjustment expense above $5,000.
  So cheap claims closed without payment are missing.
- group = "hospital": Insured Name matches HOSPITAL, MEDICAL CENTER, MED CTR, MED CENTER, HEALTH SYSTEM or
  HEALTHCARE SYSTEM (case-insensitive). "all" = every MPL claim, including physicians.
- Lags in months = days / 30.4375. Bins: b{a}_{b} counts lags in [a, b) months.
  occ_to_report = injury to report to insurer; occ_to_suit = injury to suit (missing = no suit);
  report_to_close = report to final disposition.

## milliman_fig12_report_pattern.csv
- Source: Milliman, "2025 Medical Professional Liability Update" (19 June 2025),
  https://ch.milliman.com/en/insight/2025-medical-professional-liability-update, Figure 12
  "Occurrence to report lag (in months)". Hospital professional liability database (hospitals, nursing homes,
  long-term care). Data period not stated for this figure.
- Bar heights read exactly from the published SVG
  (https://media.milliman.com/v1/media/edge/images/millimaninc5660-milliman6442-prod27d5-0001/media/Milliman/Images/2025-articles/6-17-25_3639PC_Exhibits_Figure-12.svg):
  gridlines at y = 281.98 (5%), 218.00 (10%), 153.87 (15%), 89.90 (20%), 25.92 (25%); baseline y = 345.95.
  Percent = bar height / 12.8012. Month k = (report date - occurrence date) / 30.5, rounded up.
- Figure 11 of the same page gives average lags in years by indemnity size; no overall average is published.

## washington_claim_duration.csv
- Source: Washington OIC, "2025 medical malpractice annual report" (Sept 2025),
  https://www.insurance.wa.gov/sites/default/files/2025-09/2025-medmal-annual-report.pdf, page 27,
  "Closed claim data by claim duration", notice date to closed date, claims closed 2020-2024.
- For Task 5 (time from claim filed to claim closed). Page 7: claims closed in 2024 were open 27.1 months on average.
