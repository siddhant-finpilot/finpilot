"""Score verified institutions; write out/ranked.csv and the 2-page PDF.

  python3 -m prospects.build
"""
import csv, html, json, subprocess
from pathlib import Path
from .model import score, tier, disqualify, managers_per_staff, sig_type

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SEG = {"public-pension": "Public pensions", "endowment": "University endowments", "foundation": "Foundations",
       "health-system": "Health systems", "family-office": "Family offices", "ocio": "OCIOs"}
STATS = {}


def load():
    rows, seen = [], set()
    for f in sorted((ROOT / "data").glob("candidates*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                k = c["institution"].lower()
                if k not in seen:
                    seen.add(k); rows.append(c)
    over = json.loads((ROOT / "data/overrides.json").read_text()) if (ROOT / "data/overrides.json").exists() else {}
    excl = json.loads((ROOT / "data/exclusions.json").read_text())
    keep, dropped = [], []
    for c in rows:
        c.update(over.get(c["institution"], {}))
        why = disqualify(c, excl)
        if why:
            dropped.append((c["institution"], why)); continue
        c["ratio"] = managers_per_staff(c)
        c["agent_draft_note"] = c.get("first_note", "")
        c["first_note"] = note(c)
        c["score"] = score(c); c["tier"] = tier(c["score"])
        keep.append(c)
    keep.sort(key=lambda c: (-c["score"], -(c["ratio"] or 0)))
    STATS.update(verified=len(rows), kept=len(keep))
    return keep, dropped


def cut(t, n):
    t = (t or "").strip().rstrip(".")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:(") + "…"


def num(x, fmt):
    return fmt.format(x) if isinstance(x, (int, float)) else "n/a"


def note(c):
    """The note Siddhant would send as Finpilot's associate, built only from cited numbers.
    (Replaces agent-drafted notes, which overclaimed what he had built.)"""
    m, st, p = c.get("managers"), c.get("investment_staff"), c.get("private_markets_pct")
    new_cio = any(sig_type(x) == "new_cio" for x in c.get("signals", []))
    lead = "Congrats on the CIO role. " if new_cio else ""
    if m and st:
        hook = f"{m:.0f} manager and fund relationships across {st:.0f} investment staff is a lot of capital calls, letters and K-1s."
    elif m:
        hook = f"{m:.0f} manager and fund relationships is a lot of capital calls, letters and K-1s."
    elif p:
        hook = f"With {p:.0f}% in private markets, the capital calls and manager letters never stop."
    else:
        hook = "Your private-markets program means a steady stream of capital calls and manager letters."
    return lead + hook + " Finpilot's agents read and reconcile them, then stop for your team's review. Worth 20 minutes?"


def write_csv(keep):
    cols = ["tier", "score", "institution", "segment", "state", "aum_usd_b", "managers", "investment_staff", "ratio",
            "private_markets_pct", "person", "title", "signals", "why_now", "first_note", "linkedin", "sources"]
    with open(ROOT / "out/ranked.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for c in keep:
            w.writerow({**c, "signals": "; ".join(sig_type(x) for x in c.get("signals", [])), "sources": " ".join(c.get("sources", []))})


def render(keep, top=20):
    e = html.escape
    pick = keep[:top]
    order = sorted(pick, key=lambda c: (c["segment"], -c["score"]))
    rows, last, n = [], None, 1
    for c in order:
        if c["segment"] != last:
            rows.append(f'<tr class="g"><td colspan="7">{e(SEG.get(c["segment"], c["segment"]))}</td></tr>'); last = c["segment"]
        rows.append(
            f'<tr><td class="n">{n}</td><td><b>{e(c["person"])}</b><br><span class="m">{e(cut(c["title"], 40))}</span></td>'
            f'<td><b>{e(c["institution"])}</b><br><span class="m">{e(c.get("state",""))} · ${num(c.get("aum_usd_b"), "{:.1f}")}B</span></td>'
            f'<td class="k">{num(c.get("managers"), "{:.0f}")} / {num(c.get("investment_staff"), "{:.0f}")}<br><b>{num(c.get("ratio"), "{:.1f}")}</b></td>'
            f'<td class="k">{num(c.get("private_markets_pct"), "{:.0f}%")}</td>'
            f'<td class="q">{e(cut(c["first_note"], 230))}</td><td class="s">{c["tier"]}<br>{c["score"]}</td></tr>')
        n += 1
    ratios = sorted(c["ratio"] for c in pick if c.get("ratio"))
    med = ratios[len(ratios) // 2] if ratios else 0
    page = ((ROOT / "prospects/template.html").read_text()
            .replace("{{ROWS}}", "".join(rows)).replace("{{N}}", str(len(pick)))
            .replace("{{VERIFIED}}", str(STATS["verified"])).replace("{{MED}}", f"{med:.1f}")
            .replace("{{TOPA}}", str(sum(c["tier"] == "A" for c in pick))))
    (ROOT / "out/first30.html").write_text(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT/'out/Finpilot_First30Days.pdf'}", str(ROOT / "out/first30.html")],
                   check=True, capture_output=True)


if __name__ == "__main__":
    keep, dropped = load()
    write_csv(keep); render(keep)
    print(f"kept {len(keep)} (A={sum(c['tier']=='A' for c in keep)}, B={sum(c['tier']=='B' for c in keep)}), dropped {len(dropped)}")
    for n_, w in dropped:
        print(f"  dropped {n_}: {w}")
