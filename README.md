# finpilot-prospects

A small, repeatable model for finding the institutional allocators that need Finpilot (finpilot.ai) most. Built by Siddhant Tiwary as part of an open application. Open for the Finpilot team to read.

## The thesis
**Paperwork scales with the number of outside managers. Investment teams don't.** So the test for a customer is: *how many outside managers does each investment staffer oversee?*

Why it holds: (1) private markets multiply documents, since every fund sends capital calls, distributions, letters and K-1s for 10+ years; (2) the work is fiduciary and audit-required, so it is a must-have budget line; (3) the pain peaks at $1-30B institutions with lean teams, since mega funds build in-house and small ones outsource to an OCIO; (4) it is measurable from public filings (pension ACFRs, endowment reports, Form 990s).

## The model (`prospects/model.py`)
| Factor | Points |
|---|---|
| Outside managers per investment staffer (15+ = 30, 10+ = 25, 6+ = 18, 3+ = 10) | 30 |
| Private-markets share of assets (35%+ = 20, 25%+ = 15, 15%+ = 10) | 20 |
| Assets in the $1-30B sweet spot | 15 |
| Lean team (12 or fewer investment staff) | 10 |
| Why now: new CIO, RFP/consultant search, tech on IC agenda | 10 |
| Segment Finpilot already sells to | 5 |
| Warm path | 5 |

Tier A = 70+, B = 50-69. Excluded: Finpilot's named customers and mega funds (`data/exclusions.json`).

## Results (run 2026-11-27)

31 institutions verified from filings; top 20 below (full list `out/ranked.csv`, two-page PDF `out/Finpilot_First30Days.pdf`). Managers/staff counts outside managers or funds per investment professional.

| # | Fit | Institution | Person | Assets | Managers / staff | Private mkts |
|---|---|---|---|---|---|---|
| 1 | A 90 | The Heinz Endowments | John A. Barker, Chief Investment Officer | $2.2B | 300 / 3 = **100.0** | 40% |
| 2 | A 86 | John D. and Catherine T. MacArthur Foundation | Bola Olusanya, Vice President and Chief Investment Officer | $9.06B | 436 / 17 = **25.6** | 32.9% |
| 3 | A 80 | Rutgers University (Long-Term Investment Pool) | Jason MacDonald, Chief Investment Officer | $2.22B | 194 / 2 = **97.0** | 40.2% |
| 4 | A 80 | Carnegie Corporation of New York | Jon-Michael Consalvo, Vice President, Chief Investment Officer | $4.8B | 327 / 10 = **32.7** | 42.3% |
| 5 | A 80 | Maine Public Employees Retirement System (MainePERS) | James A. Bennett, Chief Investment Officer | $21.3B | 260 / 11 = **23.6** | 49.8% |
| 6 | A 79 | Fire & Police Pension Association of Colorado (FPPA) | J. Scott Simon, Chief Investment Officer | $8.27B | 240 / 13 = **18.5** | 31.0% |
| 7 | A 76 | New Mexico Educational Retirement Board (NMERB) | Stephen (Steve) Neel, Chief Investment Officer (promoted from Deputy CIO, June 2026) | $18.5B | 149 / 13 = **11.5** | 29.9% |
| 8 | A 75 | Sacramento County Employees' Retirement System (SCERS) | Steve Davis, Chief Investment Officer | $14.6B | 220 / 6 = **36.7** | 32.8% |
| 9 | A 70 | San Mateo County Employees' Retirement Association (SamCERA) | Michael Coultrip, Chief Investment Officer | $7.0B | 71 / 3 = **23.7** | 20.2% |
| 10 | A 70 | Boston Children's Hospital | Philip Rotner, Chief Investment Officer | $8.0B | 89 / 8 = **11.1** | 25% |
| 11 | B 62 | Conrad N. Hilton Foundation | Michael Buchman, Vice President and Chief Investment Officer | $7.04B | 221 / 13 = **17.0** | n/a |
| 12 | B 62 | The Kresge Foundation | Jon D. Gentry, Vice President and Chief Investment Officer (effective Sept 2026) | $4.11B | 294 / n/a = **n/a** | 35.9% |
| 13 | B 62 | The Andrew W. Mellon Foundation | Abigail Kahn Archibald, Chief Investment Officer | $7.89B | n/a / n/a = **n/a** | 47.8% |
| 14 | B 61 | Memorial Hermann Health System | Kris Chikelue, Chief Investment Officer | $4.0B | 55 / 5 = **11.0** | n/a |
| 15 | B 54 | Dartmouth College | Kelsey Morgan, Chief Investment Officer | $9.0B | n/a / 14 = **n/a** | 48% |
| 16 | B 54 | RWJBarnabas Health | Kathleen Jacobs, Chief Investment Officer | $4.5B | n/a / 7 = **n/a** | n/a |
| 17 | B 52 | Robert Wood Johnson Foundation | May Ng, Chief Investment Officer | $13.44B | 471 / n/a = **n/a** | 44.3% |
| 18 | B 52 | School Employees Retirement System of Ohio (SERS) | Farouki Majeed, Chief Investment Officer | $20.7B | 149 / n/a = **n/a** | 36.2% |
| 19 | C 47 | Children's Healthcare of Atlanta | Muthu Muthiah, Chief Investment Officer | $8.7B | 19 / n/a = **n/a** | 28.9% |
| 20 | C 47 | Mayo Clinic | Paul A. Gorman, Chief Investment Officer and Treasurer | $24.7B | 276 / n/a = **n/a** | 27.4% |

Caveats: some counts are funds rather than firms, health-system counts are third-party lower bounds, and a few staff counts are dated; each row's `why_now` and sources in `data/` say which.

## The pipeline
1. **Verify** institutions from filings (see `RESEARCH-BRIEF.md`): one JSON line each in `data/candidates_*.jsonl`, every number cited.
2. **Score + render**: `python3 -m prospects.build` writes `out/ranked.csv` and `out/Finpilot_First30Days.pdf`.

No emails are guessed and nothing is sent by this code.
