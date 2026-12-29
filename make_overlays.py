"""Draw the Source Data Fig. 4 values on the published Fig. 4d: overlays/figure_4d_overlay.png.

Needs sources/10.1038--s41592-026-03196-6.pdf, fig4d_source_data.csv, compare.csv (from replay.py) and
figure_comparison.csv (from checks.py).  The axis calibration is extract_figure_points.calibrations():
the figure's own tick marks and labels, nothing fitted to the data.

Left: Fig. 4d as published.  Right: the same crop with every value of the file drawn at its own
(time, value) position: red = cells replay.py reproduces (both resolution columns), blue = the file's
other values (the two intensity columns).  Time points 111-115 lie right of the plotted range.
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import fitz  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import extract_figure_points as efp  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
CLIP = fitz.Rect(40, 330, 215, 512)
ZOOM = 6                          # pixels per PDF point


def inverse(pairs):
    """value -> PDF coordinate, from the (coordinate, value) tick pairs"""
    c = np.array([p for p, _ in pairs])
    v = np.array([q for _, q in pairs])
    b, a = np.polyfit(v, c, 1)
    return lambda x: a + b * np.asarray(x)


def main():
    page = fitz.open(efp.PDF)[efp.PAGE]
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=CLIP)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    cal = efp.calibrations(page)
    X_b, Y_wf, Y_sp = (inverse(cal[k][1]) for k in ("bottom time", "bottom left (WF)", "bottom right (SPIFFI)"))
    X_t, Y_int = (inverse(cal[k][1]) for k in ("top time", "top intensity"))

    def px(x, y):
        return (np.asarray(x) - CLIP.x0) * ZOOM, (np.asarray(y) - CLIP.y0) * ZOOM

    rows = list(csv.DictReader(open(HERE / "fig4d_source_data.csv", encoding="utf-8")))
    t = np.array([float(r["time (s)"]) for r in rows])
    B = np.array([float(r["intensity / raw"]) for r in rows])
    C = np.array([float(r["intensity / SPIFFI"]) for r in rows])
    comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    ok = {}
    for col in ("resolution (nm) / raw", "resolution (nm) / SPIFFI"):
        pub = np.array([float(r[f"{col}_published"]) for r in comp])
        gen = np.array([float(r[f"{col}_generated"]) for r in comp])
        ok[col] = (pub, np.abs(pub - gen) <= 10.0 ** (np.floor(np.log10(np.abs(pub))) - 14))
    fc = {r["series"]: r for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8"))}

    fig, axes = plt.subplots(1, 2, figsize=(2 * pix.width / 150, pix.height / 150 + 1.8), dpi=150)
    for ax in axes:
        ax.imshow(img)
        ax.set_axis_off()
    axes[0].set_title("Fig. 4d as published", fontsize=11)
    ax = axes[1]
    n_red = 0
    for col, X, Y in (("resolution (nm) / raw", X_b, Y_wf), ("resolution (nm) / SPIFFI", X_b, Y_sp)):
        pub, good = ok[col]
        x, y = px(X(t), Y(pub))
        ax.plot(x[good], y[good], "o", ms=2.6, mfc="none", mec="red", mew=0.9)
        ax.plot(x[~good], y[~good], "o", ms=2.6, mfc="none", mec="0.5", mew=0.9)
        n_red += int(good.sum())
    for v in (B, C):
        x, y = px(X_t(t), Y_int(v))
        ax.plot(x, y, "s", ms=2.4, mfc="none", mec="#1f3fff", mew=0.8)
    ax.plot([], [], "o", ms=5, mfc="none", mec="red", mew=1.2,
            label=f"file value reproduced by replay.py ({n_red} cells: both resolution columns)")
    ax.plot([], [], "s", ms=5, mfc="none", mec="#1f3fff", mew=1.2,
            label="other file values (intensity raw and SPIFFI; not reproduced)")
    fig.legend(loc="lower center", ncol=2, fontsize=9, frameon=False)
    wf, sp = fc["WF resolution (line vertex)"], fc["SPIFFI resolution (line vertex)"]
    sq, ci = fc["SPIFFI intensity (square centre)"], fc["WF intensity (circle centre)"]
    ax.set_title("With the Source Data Fig. 4 values drawn on top (time 1-115 s)", fontsize=11)
    fig.suptitle(
        f"Fig. 4d: {int(wf['plotted points within tolerance']) + int(sp['plotted points within tolerance'])} of "
        f"{int(wf['plotted points']) + int(sp['plotted points'])} plotted resolution points equal a source-data value "
        f"(±0.01 nm); {ci['plotted points within tolerance']} of {ci['plotted points']} WF intensity circles equal the "
        f"file (±0.001);\nthe {sq['plotted points']} SPIFFI intensity squares sit {sq['plotted - file, min to max'].split()[0].lstrip('+')} AU "
        f"above the file's values; time points 111-115 of the file are not plotted",
        fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    out = HERE / "overlays"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "figure_4d_overlay.png", dpi=150)
    print(f"wrote overlays/figure_4d_overlay.png ({n_red} red markers)")


if __name__ == "__main__":
    main()
