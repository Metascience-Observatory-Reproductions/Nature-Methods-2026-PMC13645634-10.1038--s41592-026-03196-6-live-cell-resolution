"""Transcribe sheet "Sheet1" (title cell "figure4d") of Source Data Fig. 4
(41592_2026_3196_MOESM10_ESM.xlsx) into fig4d_source_data.csv.

Needs sources/41592_2026_3196_MOESM10_ESM.xlsx (the journal's Source Data file, see README) and
openpyxl.  The committed CSV is the output of this script; values are written with repr(), which
gives back the stored double exactly.  The sheet's AVG / STDEV.P rows (119-120) are formulas; their
cached values are printed, not transcribed.

Columns: sheet_row, then the sheet's own two-level headers joined with " / ":
  time (s) | intensity / raw | intensity / SPIFFI | resolution (nm) / raw | resolution (nm) / SPIFFI
"""

import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "41592_2026_3196_MOESM10_ESM.xlsx"
COLS = ["time (s)", "intensity / raw", "intensity / SPIFFI", "resolution (nm) / raw",
        "resolution (nm) / SPIFFI"]

ws = openpyxl.load_workbook(XLSX).active
with open(HERE / "fig4d_source_data.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sheet_row"] + COLS)
    for r in range(4, 119):
        w.writerow([r] + [repr(ws.cell(r, c).value) for c in range(1, 6)])
cached = openpyxl.load_workbook(XLSX, data_only=True).active
for r in (119, 120):
    print(f"row {r}: D = {ws.cell(r, 4).value} -> {cached.cell(r, 4).value!r}; "
          f"E = {ws.cell(r, 5).value} -> {cached.cell(r, 5).value!r}")
print("wrote fig4d_source_data.csv (115 rows)")
