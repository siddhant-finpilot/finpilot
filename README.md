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

## The pipeline
1. **Verify** institutions from filings (see `RESEARCH-BRIEF.md`): one JSON line each in `data/candidates_*.jsonl`, every number cited.
2. **Score + render**: `python3 -m prospects.build` writes `out/ranked.csv` and `out/Finpilot_First30Days.pdf`.

No emails are guessed and nothing is sent by this code.
