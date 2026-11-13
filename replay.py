"""Regenerate the event times of four Kaplan-Meier source-data sheets of PMC13261139 from R's runif().

Paper: "A deep learning-based digital biopsy for predicting early recurrence in gastric cancer",
Ding et al., Nature Communications (2026). https://doi.org/10.1038/s41467-026-71347-6

The Source Data file (41467_2026_71347_MOESM4_ESM.xlsx) has sheets "Figure 3J", "Figure 3K", "Figure 4H" and
"Figure 4I" with two columns, Months and Status. Rows with Status 0 hold Months = 60. The rows with Status 1
(event times) are, in sheet order, ONE stream of R's default generator, u = runif(N) after set.seed(seed),
cut into consecutive blocks. Each block is runif(n, lo, hi) for one 12-month interval of one risk group:

    sheet       seed   interval k (months)             lo, hi
    Figure 3J   2025   [12k + 0.1, 12k + 11.9]   k = 0..4
    Figure 3K    888   [12k + 0.1, 12k + 11.9]
    Figure 4H    999   [12k + 0.5, 12k + 11.5]
    Figure 4I    777   [12k + 0.1, 12k + 11.9]

The blocks are listed in BLOCKS below as (k, n): first the rows of the first risk group, then those of the
second, each group running through its intervals in increasing order. n is read off the sheet (how many
event times fall in the interval). The published value is the draw rounded to two decimals.

R's generator is the Mersenne Twister with R's own scrambling of the seed. It is implemented here with
NumPy's raw 32-bit MT19937 words, so no R is needed; replay.R does the same in base R.

Run:  python replay.py     (needs numpy; writes compare.csv; exits non-zero if any event time differs)
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC13261139-km-survival-months.csv"

# sheet: (seed, offset, width, [(interval k, n draws), ...]) ; interval k = [12k + offset, 12k + offset + width]
SPEC = {
    "Figure 3J": (2025, 0.1, 11.8, [(0, 7), (1, 15), (2, 15), (3, 12), (4, 7),
                                    (1, 7), (2, 14), (3, 17), (4, 6)]),
    "Figure 3K": (888, 0.1, 11.8, [(0, 7), (1, 18), (2, 22), (3, 16), (4, 13),
                                   (0, 2), (1, 2), (2, 10), (3, 10), (4, 7)]),
    "Figure 4H": (999, 0.5, 11.0, [(0, 3), (1, 32), (2, 40), (3, 23), (4, 5),
                                   (0, 1), (1, 10), (2, 11), (3, 13), (4, 13)]),
    "Figure 4I": (777, 0.1, 11.8, [(0, 5), (1, 16), (2, 19), (3, 22), (4, 6),
                                   (1, 8), (2, 9), (3, 13), (4, 8)]),
}


def r_runif(seed, n):
    """R: set.seed(seed); runif(n)  (Mersenne Twister, R's default RNGkind)."""
    s = seed & 0xFFFFFFFF
    for _ in range(50):                      # R's initial scrambling of the seed
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(625):                     # word 0 is R's position counter, words 1-624 the key
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    bg = np.random.MT19937()
    bg.state = {"bit_generator": "MT19937",
                "state": {"key": np.array(words[1:], dtype=np.uint32), "pos": 624}}
    return bg.random_raw(n) * 2.3283064365386963e-10      # R: 32-bit word * 2^-32


def load():
    out = {}
    with open(DATA, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["sheet"], []).append((int(r["excel_row"]), r["Months"], int(r["Status"])))
    return out


def main():
    data = load()
    rows_out, per = [], {}
    for sheet, (seed, off, width, blocks) in SPEC.items():
        events = [(row, txt) for row, txt, st in data[sheet] if st == 1]
        n_total = sum(n for _, n in blocks)
        if n_total != len(events):
            print(f"{sheet}: blocks cover {n_total} draws but the sheet has {len(events)} event rows")
            return 1
        u = r_runif(seed, n_total)
        pos = 0
        for blk, (k, n) in enumerate(blocks, start=1):
            lo = 12 * k + off
            hi = lo + width
            for _ in range(n):
                row, txt = events[pos]
                gen = lo + (hi - lo) * u[pos]
                pub = float(txt)
                ok = abs(pub - gen) <= 0.005 + 1e-9              # the sheet prints two decimals
                d = pub - gen
                rows_out.append({"sheet": sheet, "excel_row": row, "stream_position": pos, "block": blk,
                                 "min": f"{lo:g}", "max": f"{hi:g}", "published": txt,
                                 "generated": repr(float(gen)), "diff": "0" if d == 0 else f"{d:.2e}"})
                t = per.setdefault(sheet, [0, 0])
                t[0] += ok
                t[1] += 1
                pos += 1
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    for sheet, (ok, n) in per.items():
        print(f"{sheet} (seed {SPEC[sheet][0]}): {ok} of {n} event times reproduced")
    ok = sum(v[0] for v in per.values())
    n = sum(v[1] for v in per.values())
    print(f"\n{ok} of {n} event times reproduced by set.seed(seed); runif(n, min, max), at two decimals.")
    return 0 if ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
