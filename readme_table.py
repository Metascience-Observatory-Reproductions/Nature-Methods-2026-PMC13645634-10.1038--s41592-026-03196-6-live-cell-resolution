"""Print the README's published-vs-generated table (HTML) and figure-comparison table from compare.csv
and figure_comparison.csv.  Generated values are shown at the sheet's 15 significant digits."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = {int(r["time (s)"]): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
SHOW = [1, 2, 3, 4, 5, None, 53, 54, 55, None, 82, 83, 84, 85, 86, None, 113, 114, 115]
COLS = [("resolution (nm) / raw", "raw_level", "raw_draw"),
        ("resolution (nm) / SPIFFI", "SPIFFI_level", "SPIFFI_draw")]

print("<table>")
print("<tr><th rowspan=2>time (s)</th><th rowspan=2>sheet row</th>"
      + "".join(f"<th colspan=4>{c}</th>" for c, _, _ in COLS) + "</tr>")
print("<tr>" + "<th>level</th><th>draw</th><th>published</th><th>generated</th>" * len(COLS) + "</tr>")
for t in SHOW:
    if t is None:
        print("<tr>" + "<td>…</td>" * (2 + 4 * len(COLS)) + "</tr>")
        continue
    r = rows[t]
    cells = [str(t), r["sheet_row"]]
    for c, lev, dr in COLS:
        cells += [r[lev], r[dr], r[f"{c}_published"], f"{float(r[f'{c}_generated']):.15g}"]
    print("<tr>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>")
print("</table>")
print()
print("| panel | series | file column | plotted points | file values | plotted points within tolerance "
      "| tolerance | plotted − file (min to max) | file time points not plotted |")
print("|---|---|---|---|---|---|---|---|---|")
for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
    print(f"| {r['panel']} | {r['series']} | {r['file column']} | {r['plotted points']} | {r['file values']} "
          f"| {r['plotted points within tolerance']} | ±{r['tolerance']} | {r['plotted - file, min to max']} "
          f"| {r['file time points not plotted']} |")
