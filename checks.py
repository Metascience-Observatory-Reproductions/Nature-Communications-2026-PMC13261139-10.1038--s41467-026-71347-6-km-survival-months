"""Consistency checks for PMC13261139 that need no random-number generator.

Reads PMC13261139-km-survival-months.csv (the four reproduced sheets) and workbook_km_sheets.csv (a profile
of every Months/Status sheet of the Source Data file), both written by transcribe.py. Needs numpy and scipy.
"""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import chi2

HERE = Path(__file__).resolve().parent
SHEETS = ["Figure 3J", "Figure 3K", "Figure 4H", "Figure 4I"]
# sample sizes the paper gives, and the log-rank P its figure legend gives
PAPER_N = {"Figure 3J": 215, "Figure 3K": 195, "Figure 4H": 286, "Figure 4I": 212}
PAPER_P = {"Figure 3J": 0.006, "Figure 3K": 0.00034, "Figure 4H": 7.60e-5, "Figure 4I": 8.56e-4}
WIDTH = {"Figure 3J": (0.1, 11.8), "Figure 3K": (0.1, 11.8), "Figure 4H": (0.5, 11.0), "Figure 4I": (0.1, 11.8)}


def load():
    d = {}
    with open(HERE / "PMC13261139-km-survival-months.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d.setdefault(r["sheet"], []).append((int(r["excel_row"]), float(r["Months"]), int(r["Status"])))
    return d


def groups(rows):
    """Risk groups as the sheet lays them out: a new group starts where Status goes back to 0 after events."""
    g, seen, cur = [], False, 0
    for _, _, st in rows:
        if st == 1:
            seen = True
        elif seen:
            cur, seen = cur + 1, False
        g.append(cur)
    return np.array(g)


def logrank(t, e, g):
    O = E = V = 0.0
    for x in np.unique(t[e == 1]):
        r = t >= x
        n, n1 = r.sum(), (r & (g == 1)).sum()
        d = ((t == x) & (e == 1)).sum()
        d1 = ((t == x) & (e == 1) & (g == 1)).sum()
        O += d1
        E += d * n1 / n
        if n > 1:
            V += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
    chi = (O - E) ** 2 / V
    return chi, chi2.sf(chi, 1)


def main():
    data = load()
    print("1. Rows, groups and censoring (paper's n in brackets)")
    G = {}
    for s in SHEETS:
        rows = data[s]
        t = np.array([r[1] for r in rows])
        e = np.array([r[2] for r in rows])
        g = groups(rows)
        G[s] = g
        cen60 = int(((e == 0) & (t == 60)).sum())
        print(f"   {s}: {len(rows)} rows [{PAPER_N[s]}]; groups of {[int((g == k).sum()) for k in (0, 1)]} patients"
              f" with {[int(e[g == k].sum()) for k in (0, 1)]} events; {int((e == 0).sum())} censored, "
              f"{cen60} of them at exactly 60; largest event time {t[e == 1].max():.2f}; "
              f"Status 0 rows listed before Status 1 rows within each group: "
              f"{all(e[g == k][:int((e[g == k] == 0).sum())].sum() == 0 for k in (0, 1))}")

    print("\n2. Event times per 12-month interval and risk group (rows 'group 1' / 'group 2')")
    print("   interval:      0-12  12-24  24-36  36-48  48-60")
    for s in SHEETS:
        rows = data[s]
        t = np.array([r[1] for r in rows])
        e = np.array([r[2] for r in rows])
        for k in (0, 1):
            m = (G[s] == k) & (e == 1)
            c = np.bincount((t[m] // 12).astype(int), minlength=5)
            nondec = bool(np.all(np.diff((t[m] // 12).astype(int)) >= 0))
            print(f"   {s} group {k + 1}: {c[0]:>5} {c[1]:>6} {c[2]:>6} {c[3]:>6} {c[4]:>6}"
                  f"   interval index never decreases down the rows: {nondec}")

    print("\n3. Event times near the interval boundaries 12, 24, 36, 48 and the ends 0 and 60")
    print("   (the recipe draws from [12k+a, 12k+a+w]; the share of the 0-60 axis it leaves out is f)")
    for s in SHEETS:
        a, w = WIDTH[s]
        t = np.array([r[1] for r in data[s] if r[2] == 1])
        phase = t % 12
        gap = (phase < a - 1e-9) | (phase > a + w + 1e-9)          # outside [a, a+w] of its 12-month interval
        f = (12 - w) / 12
        print(f"   {s}: {int(gap.sum())} of {len(t)} event times lie in the left-out zones (zones cover "
              f"{100 * f:.1f}% of the axis; {len(t) * f:.1f} expected if event times were uniform on 0-60); "
              f"chance of none under that uniform assumption {(1 - f) ** len(t):.2g}")

    print("\n4. Two-decimal event times, this sheet versus the other Months/Status sheets of the file")
    prof = list(csv.DictReader(open(HERE / "workbook_km_sheets.csv", newline="", encoding="utf-8")))
    for r in prof:
        if r["sheet"] in SHEETS:
            print(f"   {r['sheet']}: {r['n_event_times_with_2_decimals']} of {r['n_events']} event times have two decimals; "
                  f"{r['n_status_runs']} runs of equal Status")
    others = [r for r in prof if r["sheet"] not in SHEETS]
    two = [r for r in others if int(r["n_event_times_with_2_decimals"]) > 0]
    print(f"   the other {len(others)} sheets: {len(others) - len(two)} have no two-decimal event time; "
          f"{', '.join(r['sheet'] + ' (' + r['n_event_times_with_2_decimals'] + ' of ' + r['n_events'] + ')' for r in two)} "
          f"does")
    few = [r for r in others if int(r["n_status_runs"]) <= 4]
    print(f"   other sheets with only 4 runs of equal Status (the layout of the four sheets above): "
          f"{', '.join(r['sheet'] for r in few)}; the remaining {len(others) - len(few)} have between "
          f"{min(int(r['n_status_runs']) for r in others if int(r['n_status_runs']) > 4)} and "
          f"{max(int(r['n_status_runs']) for r in others)} runs")
    print(f"   every one of the {len(prof)} sheets has all its censored rows at exactly 60: "
          f"{all(r['n_censored'] == r['n_censored_at_60'] for r in prof)}; largest Months anywhere: "
          f"{max(float(r['max_months']) for r in prof):g}")

    print("\n5. Log-rank test recomputed from the sheet (groups as laid out) versus the P in the figure legend")
    for s in SHEETS:
        rows = data[s]
        t = np.array([r[1] for r in rows])
        e = np.array([r[2] for r in rows])
        chi, p = logrank(t, e, G[s])
        print(f"   {s}: chi2 {chi:.3f}, P = {p:.3g} recomputed; legend P = {PAPER_P[s]:g}")


if __name__ == "__main__":
    main()
