"""Regenerate the two resolution columns of Source Data Fig. 4 (sheet "Sheet1", titled "figure4d") of Guo, Feletti &
Radenovic, "SPIFFI enables single-shot super-resolution and multidimensional imaging", Nature Methods
23: 2077-2086 (2026), https://doi.org/10.1038/s41592-026-03196-6, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(14997, 1) after rng(0) (= rng('default'): the Mersenne
Twister seeded with 5489, MATLAB's ziggurat transform for randn), is used in order (0-based positions):

  resolution (nm) / SPIFFI, time t = 1..115:  660275 / k(t) - m(t) + 2 * z[14536 + t]
  resolution (nm) / raw,    time t = 1..115:  levelD(t)            + 1 * z[14881 + t]

k(t) and m(t) are whole numbers and levelD(t) has three decimals (tables below).  These levels are
not generator output: they are read off the published column (published - s * z), and the evidence
for the draws is that the 115 differences collapse onto a few exact values of that simple form
(checks.py shows that the neighbouring stream positions give 115 unrelated values instead).

The cells are stored at 15 significant digits, so a cell is reproduced when |published - generated|
is at most one unit of the 15th significant digit (1e-12 for values between 100 and 1000).

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit outputs
of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those).  replay.m uses
MATLAB's own randn (or, in GNU Octave, the same re-implementation).

Run:  python replay.py     (needs only numpy; exits non-zero unless every cell reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "fig4d_source_data.csv"
N_DRAWS = 14997
FIRST_E = 14537          # 0-based stream position of time point 1, SPIFFI resolution
FIRST_D = 14882          # 0-based stream position of time point 1, widefield (raw) resolution

R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# --- SPIFFI resolution level: 660275 / k - m  (k default 3675, m default 0) -------------------------
K_E = {3920: [2, 4, 12],
       3597: [82],
       3494: [68, 69, 76],
       3533: [70, 75, 83],
       3739: [6, 7, 8, 11, 13, 14, 17, 18, 19, 20, 21, 22, 24, 26, 28, 31, 32, 33, 34, 35, 36, 37,
              39, 40, 52],
       3778: [3, 5, 9],
       3842: [1, 10, 23]}
M_E = {10: [69, 75], 8: [68], 7: [6, 7], 6: [8, 9], 5: [5], 4: [70], 3: [11, 76]}

# --- widefield (raw) resolution level, three decimals ---------------------------------------------
LEVEL_D = {413.933: [1], 432.932: [104, 109, 111], 443.621: [74],
           445.455: [77, 79, 88, 91, 93, 105], 448.366: [43, 44], 456.780: [57, 62],
           458.723: [25, 28, 83, 84, 85, 87, 95], 469.320: [50, 55],
           470.742: [53, 54, 56, 59, 60, 63, 64, 65, 66, 69, 70], 472.300: [37],
           472.807: [3, 11, 19, 22, 24, 26, 27, 71, 72, 73, 76, 78, 82, 94, 97, 98, 99, 101, 102,
                     103, 106, 110, 113],
           474.250: [12, 32], 478.937: [2], 479.546: [36, 39, 45], 485.586: [47], 486.749: [46],
           487.783: [13, 16, 17, 18, 21, 23, 68, 75, 80, 81, 86, 100, 107, 108, 112, 114, 115],
           496.821: [41, 42, 49, 51, 52], 501.395: [58, 61, 67],
           503.738: [4, 5, 6, 7, 8, 9, 15, 20, 29, 89, 90, 92, 96], 505.522: [48],
           507.026: [33, 34], 507.318: [10, 14, 30, 31, 35], 515.387: [38], 525.644: [40]}

# the screen's two blocks (time points of the kit's F1B2 and F1B1)
KIT_TIMES = set(range(53, 68)) | set(range(84, 116))


def tables():
    k = {t: 3675 for t in range(1, 116)}
    m = {t: 0 for t in range(1, 116)}
    lev_d = {}
    for kk, ts in K_E.items():
        for t in ts:
            k[t] = kk
    for mm, ts in M_E.items():
        for t in ts:
            m[t] = mm
    for lv, ts in LEVEL_D.items():
        for t in ts:
            lev_d[t] = lv
    assert sorted(lev_d) == list(range(1, 116))
    return k, m, lev_d


def tol15(x):
    """one unit of the 15th significant digit of x"""
    return 10.0 ** (math.floor(math.log10(abs(x))) - 14)


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    z = matlab_randn(N_DRAWS)
    k, m, lev_d = tables()
    out = []
    n = {"E": [0, 0], "D": [0, 0], "kit": [0, 0]}
    same15 = {"E": 0, "D": 0}
    maxdiff = {"E": 0.0, "D": 0.0}
    for r in rows:
        t = int(r["time (s)"])
        gen_e = 660275 / k[t] - m[t] + 2 * z[FIRST_E + t - 1]
        gen_d = lev_d[t] + z[FIRST_D + t - 1]
        rec = {"time (s)": t, "sheet_row": r["sheet_row"],
               "SPIFFI_level": f"660275/{k[t]}" + (f" - {m[t]}" if m[t] else ""),
               "SPIFFI_draw": FIRST_E + t - 1, "raw_level": f"{lev_d[t]:.3f}",
               "raw_draw": FIRST_D + t - 1}
        for key, col, g in (("D", "resolution (nm) / raw", gen_d), ("E", "resolution (nm) / SPIFFI", gen_e)):
            p = float(r[col])
            d = p - g
            ok = abs(d) <= tol15(p)
            n[key][0] += ok
            same15[key] += float(f"{g:.15g}") == p
            n[key][1] += 1
            maxdiff[key] = max(maxdiff[key], abs(d))
            if key == "E" and t in KIT_TIMES:
                n["kit"][0] += ok
                n["kit"][1] += 1
            rec[f"{col}_published"] = repr(p)
            rec[f"{col}_generated"] = repr(float(g))
            rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("MATLAB rng(0); z = randn(14997, 1)  (re-implemented on NumPy's MT19937, seed 5489)")
    print(f"first draws: {' '.join(f'{v:.4f}' for v in z[:4])}  (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")
    print(f"resolution (nm) / SPIFFI = 660275/k - m + 2*z, draws {FIRST_E}-{FIRST_E + 114}: "
          f"{n['E'][0]} of {n['E'][1]} reproduced (largest |diff| {maxdiff['E']:.1e}; "
          f"{same15['E']} identical at 15 significant digits)")
    print(f"  of which the screen's two blocks (time 53-67, 84-115): {n['kit'][0]} of {n['kit'][1]}")
    print(f"resolution (nm) / raw    = level + z,          draws {FIRST_D}-{FIRST_D + 114}: "
          f"{n['D'][0]} of {n['D'][1]} reproduced (largest |diff| {maxdiff['D']:.1e}; "
          f"{same15['D']} identical at 15 significant digits)")
    ok = n["E"][0] + n["D"][0]
    tot = n["E"][1] + n["D"][1]
    print(f"\n{ok} of {tot} cells reproduced (to one unit of the 15th significant digit).")
    sys.exit(0 if ok == tot else 1)


if __name__ == "__main__":
    main()
