"""Read the plotted data of Fig. 4d from the article PDF (vector graphics) into fig4d_figure_points.csv.

Needs sources/10.1038--s41592-026-03196-6.pdf (the article PDF, see README) and PyMuPDF.

Fig. 4d is on page 7 and has two panels that share a time axis:
  top:    "Norm. intensity (AU)"; WF = blue circles, SPIFFI = orange squares, plus a blue fitted
          curve and an orange horizontal line;
  bottom: "Resolution (nm)"; WF = blue line on the left (blue) axis, SPIFFI = orange dash-dot line
          on the right (orange) axis.
Axis calibration uses only the figure's own tick marks (short line segments drawn on each axis)
paired with the tick labels printed next to them.  The top panel's time ticks carry no labels; they
sit at the same nominal times as the labelled ticks of the bottom panel (0, 20, ..., 100 s).

Output columns: panel, series, index, x_pt, y_pt, time_s, value  (PDF points; axis units).
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41592-026-03196-6.pdf"
PAGE = 6                                   # 0-based: page 7
BLUE = (0.012, 0.431, 0.718)
TOP = fitz.Rect(70.0, 336.0, 202.0, 408.0)       # plot frames, located by eye on the page
BOTTOM = fitz.Rect(72.5, 421.0, 200.5, 490.0)


def close(c, ref, tol=0.02):
    return c is not None and len(c) == 3 and all(abs(a - b) < tol for a, b in zip(c, ref))


def segs(drawings):
    for d in drawings:
        for it in d["items"]:
            if it[0] == "l":
                yield d, it[1], it[2]


def linear(pairs):
    """least-squares line value = a + b * coordinate through (coordinate, value) tick pairs"""
    n = len(pairs)
    mx = sum(p for p, _ in pairs) / n
    my = sum(v for _, v in pairs) / n
    b = sum((p - mx) * (v - my) for p, v in pairs) / sum((p - mx) ** 2 for p, _ in pairs)
    return lambda c: my + b * (c - mx), pairs


def ticks(drawings, words, axis, at, lo, hi, side, labelled=True, values=None):
    """tick marks on one axis: axis 'x' (vertical ticks on the line y = at) or 'y' (horizontal ticks
    on the line x = at), between coordinates lo and hi; pair each with the nearest numeric label."""
    pos = []
    for d, p, q in segs(drawings):
        if axis == "x" and abs(p.x - q.x) < 0.01 and 0.5 < abs(p.y - q.y) < 3 and \
                abs(min(p.y, q.y, key=lambda v: abs(v - at)) - at) < 0.05 and lo - 0.1 <= p.x <= hi + 0.1:
            pos.append(round(p.x, 2))
        if axis == "y" and abs(p.y - q.y) < 0.01 and 0.5 < abs(p.x - q.x) < 3 and \
                abs(min(p.x, q.x, key=lambda v: abs(v - at)) - at) < 0.05 and lo - 0.1 <= p.y <= hi + 0.1:
            pos.append(round(p.y, 2))
    pos = sorted(set(pos))
    if not labelled:
        return linear(list(zip(pos, values)))
    pairs = []
    for c in pos:
        best = None
        for w in words:
            try:
                v = float(w[4])
            except ValueError:
                continue
            wx, wy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
            if axis == "x":
                dist, off = abs(wx - c), wy - at
            else:
                dist, off = abs(wy - c), (wx - at) * side
            if dist < 2.5 and 0 < off < 14 and (best is None or dist < best[0]):
                best = (dist, v)
        if best:
            pairs.append((c, best[1]))
    return linear(pairs)


def calibrations(page):
    """{axis name: (coordinate -> value function, [(tick coordinate, tick value), ...])}"""
    dr = page.get_drawings()
    words = page.get_text("words")
    return {
        # bottom panel: time axis (labelled), left axis (WF, blue ticks), right axis (SPIFFI, orange ticks)
        "bottom time": ticks(dr, words, "x", BOTTOM.y1 - 0.34, BOTTOM.x0, BOTTOM.x1, 1),
        "bottom left (WF)": ticks(dr, words, "y", 73.03, BOTTOM.y0, BOTTOM.y1, -1),
        "bottom right (SPIFFI)": ticks(dr, words, "y", 199.73, BOTTOM.y0, BOTTOM.y1, 1),
        # top panel: time ticks unlabelled (0..100 s as in the bottom panel), intensity axis labelled
        "top time": ticks(dr, words, "x", 406.77, 72.0, 189, 1, labelled=False,
                          values=[0, 20, 40, 60, 80, 100]),
        "top intensity": ticks(dr, words, "y", 72.39, TOP.y0 + 2, TOP.y1 - 2, -1),
    }


def main():
    page = fitz.open(PDF)[PAGE]
    dr = page.get_drawings()
    cal = calibrations(page)
    (tb, tb_pairs), (yl, yl_pairs), (yr, yr_pairs), (tt, tt_pairs), (yt, yt_pairs) = (
        cal["bottom time"], cal["bottom left (WF)"], cal["bottom right (SPIFFI)"], cal["top time"],
        cal["top intensity"])
    for name, pairs in (("bottom time", tb_pairs), ("bottom left (WF)", yl_pairs),
                        ("bottom right (SPIFFI)", yr_pairs), ("top time", tt_pairs), ("top intensity", yt_pairs)):
        print(f"{name:22s} ticks: " + ", ".join(f"{v:g}@{c:.2f}" for c, v in pairs))

    rows = []

    def add(panel, series, pts, fx, fy):
        for i, (x, y) in enumerate(sorted(pts)):
            rows.append([panel, series, i, f"{x:.4f}", f"{y:.4f}", f"{fx(x):.5f}", f"{fy(y):.6f}"])

    for d in dr:
        r = d["rect"]
        col = d.get("color")
        if d["type"] == "s" and len(d["items"]) > 50 and BOTTOM.contains(r):
            pts = [(d["items"][0][1].x, d["items"][0][1].y)] + [(it[2].x, it[2].y) for it in d["items"]]
            if close(col, BLUE):
                add("bottom", "WF resolution (line vertex)", pts, tb, yl)
            else:
                add("bottom", "SPIFFI resolution (line vertex)", pts, tb, yr)
    circles, squares = [], []
    for d in dr:
        r = d["rect"]
        if not TOP.contains(r) or d["type"] != "s":
            continue
        legend = r.x0 > 160 and 370 < r.y0 < 390
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if close(d.get("color"), BLUE) and d.get("width") == 0.5 and len(d["items"]) == 8 and not legend:
            circles.append((cx, cy))
        if d["items"][0][0] == "re" and d.get("width") == 0.75 and not legend:
            squares.append((cx, cy))
        if len(d["items"]) > 50 and close(d.get("color"), BLUE):
            pts = [(d["items"][0][1].x, d["items"][0][1].y)] + [(it[-1].x, it[-1].y) for it in d["items"]]
            add("top", "WF fitted curve (vertex)", pts, tt, yt)
        if len(d["items"]) > 50 and not close(d.get("color"), BLUE):
            pts = [(d["items"][0][1].x, d["items"][0][1].y)] + [(it[2].x, it[2].y) for it in d["items"]]
            add("top", "SPIFFI horizontal line (vertex)", pts, tt, yt)
    add("top", "WF intensity (circle centre)", circles, tt, yt)
    add("top", "SPIFFI intensity (square centre)", squares, tt, yt)
    with open(HERE / "fig4d_figure_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["panel", "series", "index", "x_pt", "y_pt", "time_s", "value"])
        w.writerows(rows)
    from collections import Counter
    for (p, s), n in Counter((r[0], r[1]) for r in rows).items():
        print(f"{p:6s} {s:36s} {n} points")
    print("wrote fig4d_figure_points.csv")


if __name__ == "__main__":
    main()
