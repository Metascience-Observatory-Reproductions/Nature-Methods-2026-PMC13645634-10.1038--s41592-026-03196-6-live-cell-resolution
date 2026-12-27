"""Consistency checks for Source Data Fig. 4 (sheet "Sheet1", titled "figure4d") of Guo et al. 2026, Nature Methods.

Reads fig4d_source_data.csv, compare.csv (written by replay.py) and fig4d_figure_points.csv (written by
extract_figure_points.py).  Uses replay.py's own randn re-implementation for the controls.  Writes
figure_comparison.csv.  Run:  python checks.py
"""

import csv
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

import replay

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig4d_source_data.csv", encoding="utf-8")))
t = np.array([int(r["time (s)"]) for r in rows])
B = np.array([float(r["intensity / raw"]) for r in rows])
C = np.array([float(r["intensity / SPIFFI"]) for r in rows])
D = np.array([float(r["resolution (nm) / raw"]) for r in rows])
E = np.array([float(r["resolution (nm) / SPIFFI"]) for r in rows])
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
z = replay.matlab_randn(replay.N_DRAWS + 400)
k, m, lev_d = replay.tables()
LD = np.array([lev_d[i] for i in t])
LE = np.array([660275 / k[i] - m[i] for i in t])
n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {text}")


# 1. the paper's summary statistics --------------------------------------------------------------
obs("Results text: SPIFFI 'preserved a resolution of 178.4 nm (s.d. = 3.4)', widefield 'broadened to "
    "479.0 nm (s.d. = 20.7)'. The sheet's own rows 119-120 are =AVERAGE(D4:D118) and =STDEV.P(D4:D118) "
    "(and the same for column E), i.e. all 115 time points.")
for name, v in (("SPIFFI (column E)", E), ("raw / widefield (column D)", D)):
    print(f"   {name}: all 115 mean {v.mean():.4f}, SD (population) {v.std():.4f}, SD (sample) {v.std(ddof=1):.4f}; "
          f"time 1-110 (plotted) mean {v[:110].mean():.4f}, SD (population) {v[:110].std():.4f}")
print("   -> the paper's figures (178.4, 3.4; 479.0, 20.7) are the mean and population SD of all 115 cells, "
      "every one of which is reproduced by replay.py.")

# 2. how much of the spread is the generator part ----------------------------------------------------
obs("Split of each column into its level and its generator part (published = level + s * z):")
for name, v, lev, s, first in (("SPIFFI (E)", E, LE, 2, replay.FIRST_E), ("raw (D)", D, LD, 1, replay.FIRST_D)):
    noise = s * z[first:first + 115]
    print(f"   {name}: level mean {lev.mean():.4f}, SD {lev.std():.4f}; s*z mean {noise.mean():.4f}, SD {noise.std():.4f}; "
          f"published SD {v.std():.4f}")

# 3. controls: the neighbouring stream positions do not collapse the residuals -----------------------
obs("Controls: published - s*z with the draws shifted by a few positions. With the right draws the 115 "
    "residuals take 17 (E) and 25 (D) distinct values; with shifted draws they do not repeat, and no D "
    "residual is a three-decimal number.")
for name, v, s, first in (("SPIFFI (E)", E, 2, replay.FIRST_E), ("raw (D)", D, 1, replay.FIRST_D)):
    for shift in (-2, -1, 0, 1, 2):
        res = v - s * z[first + shift:first + shift + 115]
        distinct = len(set(np.round(res, 9)))
        grid3 = int(np.sum(np.abs(res * 1000 - np.round(res * 1000)) < 1e-8))
        print(f"   {name} shift {shift:+d}: distinct residuals {distinct:3d}; residuals on a 0.001 grid {grid3:3d}")
for other_seed_name, zz in (("rand() instead of randn(), same positions",
                             np.random.RandomState(5489).random_sample(replay.N_DRAWS)),):
    res = D - zz[replay.FIRST_D:replay.FIRST_D + 115]
    print(f"   raw (D), {other_seed_name}: distinct residuals {len(set(np.round(res, 9)))}")

# 4. the SPIFFI levels ---------------------------------------------------------------------------------
obs("Every SPIFFI residual (published - 2*z) equals 660275/k - m for whole numbers k and m (to 1e-12):")
res = E - 2 * z[replay.FIRST_E:replay.FIRST_E + 115]
assert np.max(np.abs(res - LE)) < 1e-12
print(f"   largest |residual - (660275/k - m)|: {np.max(np.abs(res - LE)):.1e}")
cnt = Counter((k[i], m[i]) for i in t)
for (kk, mm), n in sorted(cnt.items(), key=lambda x: -x[1]):
    print(f"   k = {kk}, m = {mm:2d}: level {660275 / kk - mm:.10f} nm, {n:3d} time points")
print(f"   660275 = 5^2 * 7^4 * 11; 539/3 = 660275/3675 = {Fraction(660275, 3675)}; the screen's constant "
      f"179.66666667 is this level rounded.")
print(f"   time points with m > 0: {sorted(int(i) for i in t if m[i])}")

# 5. the raw levels -------------------------------------------------------------------------------------
obs("Every raw (widefield) residual (published - z) is a three-decimal number (to 1e-12):")
res = D - z[replay.FIRST_D:replay.FIRST_D + 115]
print(f"   largest |residual - level|: {np.max(np.abs(res - LD)):.1e}; distinct levels {len(set(LD))}; "
      f"levels used once {sum(1 for v, n in Counter(LD).items() if n == 1)}")
six = np.array([432.932, 445.455, 458.723, 472.807, 487.783, 503.738])
print(f"   the six most used levels are evenly spaced in 1/level: steps "
      + ", ".join(f"{s:.4e}" for s in -np.diff(1 / six)) + " per nm")

# 6. stream bookkeeping ---------------------------------------------------------------------------------
obs(f"Stream positions (0-based): SPIFFI {replay.FIRST_E}-{replay.FIRST_E + 114}, raw "
    f"{replay.FIRST_D}-{replay.FIRST_D + 114}. Draws 0-{replay.FIRST_E - 1} ({replay.FIRST_E}) come before, "
    f"and {replay.FIRST_D - replay.FIRST_E - 115} draws ({replay.FIRST_E + 115}-{replay.FIRST_D - 1}) lie between "
    f"the two columns (= 2 x 115); no cell of this sheet uses them.")
print(f"   the screen's two blocks are time 53-67 (draws 14589-14603) and 84-115 (draws 14620-14651), "
      f"47 cells, all at level 660275/3675; replay.py reproduces the other 68 SPIFFI cells and all 115 raw cells too")

# 7. intensity columns --------------------------------------------------------------------------------
obs("Intensity columns B (raw) and C (SPIFFI) are not reproduced: correlation of first differences with "
    "every window of the MATLAB randn and rand streams (seed 0, 16,000 draws):")
for name, v in (("intensity / raw", B), ("intensity / SPIFFI", C), ("resolution (nm) / SPIFFI, for comparison", E)):
    dv = np.diff(v) - np.diff(v).mean()
    dv /= np.linalg.norm(dv)
    best = []
    for sname, s in (("randn", z[:16000]), ("rand", np.random.RandomState(5489).random_sample(16000))):
        W = np.lib.stride_tricks.sliding_window_view(np.diff(s), 114)
        W = W - W.mean(1, keepdims=True)
        r = (W @ dv) / np.linalg.norm(W, axis=1)
        i = int(np.argmax(np.abs(r)))
        best.append(f"{sname}: max |r| {abs(r[i]):.2f} at {i}")
    print(f"   {name}: " + "; ".join(best))
print(f"   (the SPIFFI resolution column, whose level jumps weaken the correlation, still peaks at its true "
      f"randn offset {replay.FIRST_E})")
import json  # noqa: E402
print("   rngdetect screen (CPU, default mode) of the intensity columns and of the other Source Data files "
      "(screen/<file>/*.json; each input CSV is in screen/inputs/):")
for jf in sorted((HERE / "screen").glob("*/*.json")):
    j = json.load(open(jf, encoding="utf-8"))
    print(f"   {jf.parent.name:28s} sequences {j.get('n_sequences')}, hits {len(j.get('hits') or [])}"
          + (f", error: {j['error']}" if j.get("error") else ""))

# 8. figure comparison --------------------------------------------------------------------------------
pts = list(csv.DictReader(open(HERE / "fig4d_figure_points.csv", encoding="utf-8")))
series = [("bottom", "WF resolution (line vertex)", D, "resolution (nm) / raw", 0.01, "nm", True),
          ("bottom", "SPIFFI resolution (line vertex)", E, "resolution (nm) / SPIFFI", 0.01, "nm", True),
          ("top", "WF intensity (circle centre)", B, "intensity / raw", 0.001, "AU", False),
          ("top", "SPIFFI intensity (square centre)", C, "intensity / SPIFFI", 0.001, "AU", False)]
out = []
obs("Fig. 4d compared with the Source Data (vector PDF; plotted points paired with the file's row of the same "
    "time point):")
for panel, s, v, col, tol, unit, reproduced in series:
    P = [p for p in pts if p["panel"] == panel and p["series"] == s]
    tt = np.array([float(p["time_s"]) for p in P])
    vv = np.array([float(p["value"]) for p in P])
    ti = np.round(tt).astype(int)
    d = vv - v[ti - 1]
    within = int(np.sum(np.abs(d) <= tol))
    unplotted = sorted(set(t) - set(ti))
    rec = {"panel": f"4d {panel}", "series": s, "file column": col, "plotted points": len(P),
           "file values": 115, "plotted points within tolerance": within, "tolerance": f"{tol} {unit}",
           "largest |plotted - file|": f"{np.max(np.abs(d)):.4f}", "plotted - file, min to max": f"{d.min():+.4f} to {d.max():+.4f}",
           "file time points not plotted": f"{unplotted[0]}-{unplotted[-1]}" if unplotted else "",
           "file values reproduced by replay.py": 115 if reproduced else 0}
    out.append(rec)
    print(f"   {panel:6s} {s:34s}: {len(P)} plotted, {within} within ±{tol} {unit} of the file "
          f"(plotted - file from {d.min():+.4f} to {d.max():+.4f}); time {rec['file time points not plotted']} not plotted")
line = [float(p["value"]) for p in pts if p["series"] == "SPIFFI horizontal line (vertex)"]
print(f"   top SPIFFI horizontal line at {np.mean(line):.4f}; mean of the file's SPIFFI intensity over time 1-110 "
      f"{C[:110].mean():.4f}, over 1-115 {C.mean():.4f}; mean of the plotted squares {np.mean([float(p['value']) for p in pts if p['series'] == 'SPIFFI intensity (square centre)']):.4f}")
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print("\nwrote figure_comparison.csv")
