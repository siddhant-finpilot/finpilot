"""The fit model: which institutional allocators need Finpilot most.

THESIS: Document work grows with the number of outside managers; investment
teams don't. The test for a customer:
    "How many outside managers does each investment staffer oversee?"

Why (finance, not vibes):
 1. Private markets multiply paperwork: every PE/VC/real-asset fund sends capital
    calls, distributions, quarterly letters and K-1s for 10+ years.
 2. The work is non-optional: reconciliation, IC/board books and monitoring are
    fiduciary and audit requirements, so it is a must-have budget line.
 3. The sweet spot is mid-size: $1-30B institutions with lean teams. Mega funds
    build in-house; tiny ones outsource everything to an OCIO.
 4. It is measurable from public filings (pension ACFRs, Form 990s, IC minutes).

One JSON line per institution in data/candidates_*.jsonl:
  institution, segment, state, aum_usd_b, managers (count of external managers/funds),
  investment_staff (count), private_markets_pct, person, title, linkedin,
  signals (list: new_cio, rfp_or_search, tech_mention, staff_growth, consultant_change),
  warm_path, why_now, first_note, sources
segment: public-pension | endowment | foundation | health-system | family-office | ocio
"""

CORE_SEGMENTS = {"public-pension", "endowment", "foundation", "health-system"}


def managers_per_staff(c):
    m, s = c.get("managers"), c.get("investment_staff")
    return round(m / s, 1) if m and s else None


def pts_load(r):          # managers per investment staffer: the core of the thesis
    if r is None: return 8
    return 30 if r >= 15 else 25 if r >= 10 else 18 if r >= 6 else 10 if r >= 3 else 4


def pts_private(p):       # share of assets in private markets
    if p is None: return 6
    return 20 if p >= 35 else 15 if p >= 25 else 10 if p >= 15 else 4


def pts_aum(a):           # sweet spot $1-30B
    if a is None: return 5
    return 15 if 1 <= a <= 30 else 8 if 0.5 <= a < 1 or 30 < a <= 60 else 0


def pts_staff(s):         # lean team = the pain is felt
    if s is None: return 4
    return 10 if s <= 12 else 6 if s <= 25 else 2


SIGNALS = {"new_cio": 10, "rfp_or_search": 10, "tech_mention": 8, "staff_growth": 6, "consultant_change": 6}


def score(c):
    s = pts_load(managers_per_staff(c)) + pts_private(c.get("private_markets_pct"))
    s += pts_aum(c.get("aum_usd_b")) + pts_staff(c.get("investment_staff"))
    s += 5 if c.get("segment") in CORE_SEGMENTS else 2
    s += min(10, max([SIGNALS.get(sig_type(x), 0) for x in c.get("signals", [])] or [0]))
    s += 5 if c.get("warm_path") else 0
    return s   # max 95 (load 30, private 20, aum 15, staff 10, segment 5, signal 10, warm 5)


def sig_type(x):
    """Signals may be plain strings or {"type": ..., "source": ...} objects."""
    return x.get("type", "") if isinstance(x, dict) else x


def tier(p):
    return "A" if p >= 70 else "B" if p >= 50 else "C"


def disqualify(c, excl):
    n = c.get("institution", "").lower()
    for g, names in excl.items():
        if any(x.lower() == n for x in names):   # exact names only: "Children's Health" must not match "Children's Healthcare of Atlanta"
            return f"excluded: {g}"
    if not c.get("sources"):
        return "no source"
    if not c.get("person"):
        return "no named decision-maker"
    return ""
