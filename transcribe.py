"""Transcribe the Kaplan-Meier source-data sheets of PMC13261139 into CSV.

Reads sources/41467_2026_71347_MOESM4_ESM.xlsx (the Source Data file of the paper, downloaded from the
article's supplementary material; needs openpyxl, which the other scripts do not) and writes

  PMC13261139-km-survival-months.csv   the four sheets that are reproduced below: sheet, excel_row, Months, Status
  workbook_km_sheets.csv               a one-line profile of every sheet with columns Months and Status
                                       (n_status_runs = number of runs of equal Status down the sheet)

Months is copied as the cell holds it (an integer 60 or a float with at most two decimals).
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "41467_2026_71347_MOESM4_ESM.xlsx"
SHEETS = ["Figure 3J", "Figure 3K", "Figure 4H", "Figure 4I"]


def decimals(v):
    s = repr(v)
    return len(s.split(".")[1]) if "." in s and not s.endswith(".0") else 0


def main():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    with open(HERE / "PMC13261139-km-survival-months.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "excel_row", "Months", "Status"])
        for name in SHEETS:
            ws = wb[name]
            assert [c.value for c in ws[1]] == ["Months", "Status"], name
            for i, (m, s) in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                w.writerow([name, i, repr(m), s])
    prof = []
    for ws in wb:
        hdr = [c.value for c in ws[1]][:2]
        if sorted(str(h) for h in hdr) != ["Months", "Status"]:
            continue
        mi, si = hdr.index("Months"), hdr.index("Status")
        rows = [(r[mi], r[si]) for r in ws.iter_rows(min_row=2, values_only=True) if r[mi] is not None]
        ev = [m for m, s in rows if s == 1]
        cen = [m for m, s in rows if s == 0]
        prof.append({"sheet": ws.title, "n_rows": len(rows), "n_events": len(ev), "n_censored": len(cen),
                     "n_censored_at_60": sum(1 for m in cen if m == 60),
                     "n_event_times_with_2_decimals": sum(1 for m in ev if decimals(m) == 2),
                     "n_distinct_event_times": len(set(ev)),
                     "n_status_runs": 1 + sum(1 for a, b in zip(rows, rows[1:]) if a[1] != b[1]),
                     "max_months": max(m for m, _ in rows)})
    with open(HERE / "workbook_km_sheets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(prof[0]))
        w.writeheader()
        w.writerows(prof)
    print(f"wrote {len(SHEETS)} sheets and a profile of {len(prof)} Months/Status sheets")


if __name__ == "__main__":
    main()
