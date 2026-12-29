# Reproducing data in "SPIFFI enables single-shot super-resolution and multidimensional imaging" with a random number generator

**Summary**

- Both resolution columns of Source Data Fig. 4 (sheet "Sheet1", titled "figure4d": "resolution (nm) / raw" and "resolution (nm) / SPIFFI", 115 time points each, 230 cells) equal a level plus scaled draws of MATLAB's default normal generator (`rng(0)`, `randn`), to the sheet's 15 significant digits.
- The draws are consecutive: SPIFFI uses draws 14,537–14,651 (scale 2), the widefield ("raw") column uses draws 14,882–14,996 (scale 1). Subtracting them leaves 17 distinct SPIFFI levels, each exactly 660275/k − m for whole numbers k and m, and 25 distinct widefield levels, each a three-decimal number. The levels themselves are not generator output and are not explained.
- The paper presents the columns as the measured resolution of a live-cell time-lapse (Fig. 4d) and summarises them in the Results as "a resolution of 178.4 nm (s.d. = 3.4)" for SPIFFI and "479.0 nm (s.d. = 20.7)" for widefield. These are the mean and population SD of all 115 cells of each column, every one of which the replay reproduces.
- Fig. 4d plots the file's resolution values point for point (220 of 220 plotted vertices within ±0.01 nm, time 1–110 s).

## Paper

Wei Guo, Lely Feletti, Aleksandra Radenovic. "SPIFFI enables single-shot super-resolution and multidimensional imaging". *Nature Methods* 23(10): 2077–2086 (2026). DOI: [10.1038/s41592-026-03196-6](https://doi.org/10.1038/s41592-026-03196-6). Europe PMC: [PMC13645634](https://europepmc.org/article/PMC/PMC13645634).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download Source Data Fig. 4 (`41592_2026_3196_MOESM10_ESM.xlsx`) from the article page (https://doi.org/10.1038/s41592-026-03196-6, "Source data Fig. 4") or from the PMC Open Access copy: https://pmc-oa-opendata.s3.amazonaws.com/PMC13645634.1/41592_2026_3196_MOESM10_ESM.xlsx. Open sheet `Sheet1` (title cell A1 `figure4d`). The matched values are column D (`resolution (nm)` / `raw`, cells D4:D118) and column E (`resolution (nm)` / `SPIFFI`, cells E4:E118); column A is `time (s)`, 1 to 115. `fig4d_source_data.csv` in this repository is a transcription of rows 4–118 of columns A–E (written by `transcribe_source_data.py`), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Methods-2026-PMC13645634-10.1038--s41592-026-03196-6-live-cell-resolution.git
   cd Nature-Methods-2026-PMC13645634-10.1038--s41592-026-03196-6-live-cell-resolution
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay re-implements MATLAB's `randn` (its ziggurat algorithm) on NumPy's legacy `RandomState` Mersenne Twister with seed 5489, whose raw 32-bit outputs are the same words MATLAB's `rng(0)` uses. `replay.m` runs the same recipe in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   ```
   MATLAB rng(0); z = randn(14997, 1)  (re-implemented on NumPy's MT19937, seed 5489)
   first draws: 0.5377 1.8339 -2.2588 0.8622  (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)
   resolution (nm) / SPIFFI = 660275/k - m + 2*z, draws 14537-14651: 115 of 115 reproduced (largest |diff| 5.4e-13; 113 identical at 15 significant digits)
     of which the screen's two blocks (time 53-67, 84-115): 47 of 47
   resolution (nm) / raw    = level + z,          draws 14882-14996: 115 of 115 reproduced (largest |diff| 5.1e-13; 114 identical at 15 significant digits)

   230 of 230 cells reproduced (to one unit of the 15th significant digit).
   ```
   Success is the last line `230 of 230 cells reproduced` and exit status 0. The script writes `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng(0);
   z = randn(14997, 1);
   fprintf('%.15g\n', 660275/3675 + 2 * z(14621:14623));  % SPIFFI resolution, time 84-86
   fprintf('%.15g\n', 503.738 + z(14886:14887));           % raw resolution, time 4-5
   ```
   It prints (computed from draws exported from MATLAB R2026b):
   ```
   178.488933360593
   178.428801020399
   177.895295200646
   503.091175622837
   505.003155169352
   ```
   | printed | published cell |
   |---|---|
   | 178.488933360593 | E87 (time 84 s, SPIFFI) = 178.488933360593 |
   | 178.428801020399 | E88 (time 85 s) = 178.428801020399 |
   | 177.895295200646 | E89 (time 86 s) = 177.895295200646 |
   | 503.091175622837 | D7 (time 4 s, raw) = 503.091175622837 |
   | 505.003155169352 | D8 (time 5 s, raw) = 505.003155169352 |

   GNU Octave's own `randn` is a different algorithm, so this snippet needs MATLAB.
6. **The other language.** `octave --no-gui replay.m` (or `replay` in MATLAB) prints, as its last line, `230 of 230 cells reproduced.`

## Dataset

Fig. 4 shows "Volumetric super-resolution imaging of live cells" (a MitoTracker-labelled live COS-7 cell). Its caption reads: "d , Reconstruction quality quantification of SPIFFI from image intensity (top) and resolution (bottom)." The Results (section "SPIFFI reveals the fast dynamics in live cells") say: "Even when MitoTracker photobleached with a time constant (τ pb ) of 53 s, SPIFFI preserved a resolution of 178.4 nm (s.d. = 3.4), whereas the corresponding widefield resolution broadened to 479.0 nm (s.d. = 20.7)." Resolution in the live-cell sections is assessed by decorrelation analysis: "these FRC results aligned with the resolution calculated by decorrelation analysis 18 in Fig. 2c , which is used for resolution assessment in the following sections because it can directly estimate the resolution of a single image instead of an image pair".

The Methods say: "Super-resolution image reconstruction, data analysis and MIP visualization were all based on custom scripts in MATLAB." The Data availability statement: "Demonstration data are available at https://github.com/wg9661/SPIFFI. Source data are provided with this paper." The paper's simulation statements concern the polarized PSFs of Fig. 1 ("All results are simulated under the same conditions and displayed in the same scale."); none refers to Fig. 4d or its source data.

## Finding

```matlab
% Source Data Fig. 4, sheet "Sheet1", titled "figure4d", columns D and E (time 1-115 s, rows 4-118)
rng(0);                          % MATLAB's default stream (Mersenne Twister, seed 5489)
z = randn(14997, 1);             % standard normal draws, used in order below

% Column E, "resolution (nm) / SPIFFI": level 660275 / k - m, plus 2 * randn
k = 3675 * ones(115, 1);         % most time points: level 660275/3675 = 179.667 nm
m = zeros(115, 1);
k([2 4 12]) = 3920;
k(82) = 3597;
k([68 69 76]) = 3494;
k([70 75 83]) = 3533;
k([6 7 8 11 13 14 17 18 19 20 21 22 24 26 28 31 32 33 34 35 36 37 39 40 52]) = 3739;
k([3 5 9]) = 3778;
k([1 10 23]) = 3842;
m([69 75]) = 10;
m(68) = 8;
m([6 7]) = 7;
m([8 9]) = 6;
m(5) = 5;
m(70) = 4;
m([11 76]) = 3;
spiffi = 660275 ./ k - m + 2 * z(14538:14652);

% Draws 14653-14882 are not used by this sheet.

% Column D, "resolution (nm) / raw": a three-decimal level, plus 1 * randn
levelD = zeros(115, 1);
levelD(1) = 413.933;
levelD([104 109 111]) = 432.932;
levelD(74) = 443.621;
levelD([77 79 88 91 93 105]) = 445.455;
levelD([43 44]) = 448.366;
levelD([57 62]) = 456.780;
levelD([25 28 83 84 85 87 95]) = 458.723;
levelD([50 55]) = 469.320;
levelD([53 54 56 59 60 63 64 65 66 69 70]) = 470.742;
levelD(37) = 472.300;
levelD([3 11 19 22 24 26 27 71 72 73 76 78 82 94 97 98 99 101 102 103 106 110 113]) = 472.807;
levelD([12 32]) = 474.250;
levelD(2) = 478.937;
levelD([36 39 45]) = 479.546;
levelD(47) = 485.586;
levelD(46) = 486.749;
levelD([13 16 17 18 21 23 68 75 80 81 86 100 107 108 112 114 115]) = 487.783;
levelD([41 42 49 51 52]) = 496.821;
levelD([58 61 67]) = 501.395;
levelD([4 5 6 7 8 9 15 20 29 89 90 92 96]) = 503.738;
levelD(48) = 505.522;
levelD([33 34]) = 507.026;
levelD([10 14 30 31 35]) = 507.318;
levelD(38) = 515.387;
levelD(40) = 525.644;
raw = levelD + z(14883:14997);

% the two columns as stored in the sheet (15 significant digits)
fprintf('%.15g\t%.15g\n', [raw spiffi]');
```

- **Distributions.** Each SPIFFI cell is its level plus 2 × a standard normal draw (SD 2 nm); each widefield cell is its level plus 1 × a draw (SD 1 nm). The draw for time point t is position 14,536 + t (SPIFFI) and 14,881 + t (widefield), counting from 0.
- **Levels.** The levels are read off the published column (published − scale × draw); they are not generator output. The evidence for the draws is how the residuals collapse: with the right draws, the 115 SPIFFI residuals take 17 values, each equal to 660275/k − m (k from 3494 to 3920, m from 0 to 10) to within 5.4 × 10⁻¹³, and the 115 widefield residuals take 25 values, each a three-decimal number to within 5.1 × 10⁻¹³. With the draws shifted by one or two positions, both columns give 115 distinct residuals, none of them three-decimal numbers (`checks.py`, observation 3).
- **The screen's blocks.** The screen matched 47 SPIFFI cells (time 53–67 and 84–115) with the constant 179.66666667. That constant is 660275/3675 = 539/3, the level of 74 of the 115 time points. Allowing other levels extends the match to all 115 SPIFFI cells and, at a later stream position, all 115 widefield cells.
- **Not derived columns.** The sheet's AVG and STDEV.P rows (119–120) are Excel formulas over rows 4–118.
- The paper does not say that the values were simulated or that noise was added to them.

Run and check it as described in "How to reproduce".

## Published vs generated values

Built from `compare.csv` by `readme_table.py`; generated values are shown at the sheet's 15 significant digits. "draw" is the 0-based stream position.

<table>
<tr><th rowspan=2>time (s)</th><th rowspan=2>sheet row</th><th colspan=4>resolution (nm) / raw</th><th colspan=4>resolution (nm) / SPIFFI</th></tr>
<tr><th>level</th><th>draw</th><th>published</th><th>generated</th><th>level</th><th>draw</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>4</td><td>413.933</td><td>14882</td><td>413.080402524654</td><td>413.080402524654</td><td>660275/3842</td><td>14537</td><td>172.163045585217</td><td>172.163045585217</td></tr>
<tr><td>2</td><td>5</td><td>478.937</td><td>14883</td><td>478.648423416187</td><td>478.648423416187</td><td>660275/3920</td><td>14538</td><td>169.406448119329</td><td>169.406448119329</td></tr>
<tr><td>3</td><td>6</td><td>472.807</td><td>14884</td><td>471.323060825944</td><td>471.323060825944</td><td>660275/3778</td><td>14539</td><td>173.433456748268</td><td>173.433456748268</td></tr>
<tr><td>4</td><td>7</td><td>503.738</td><td>14885</td><td>503.091175622837</td><td>503.091175622837</td><td>660275/3920</td><td>14540</td><td>167.48679655708</td><td>167.48679655708</td></tr>
<tr><td>5</td><td>8</td><td>503.738</td><td>14886</td><td>505.003155169352</td><td>505.003155169352</td><td>660275/3778 - 5</td><td>14541</td><td>169.866846969134</td><td>169.866846969134</td></tr>
<tr><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>
<tr><td>53</td><td>56</td><td>470.742</td><td>14934</td><td>471.679094739956</td><td>471.679094739956</td><td>660275/3675</td><td>14589</td><td>182.033399323218</td><td>182.033399323218</td></tr>
<tr><td>54</td><td>57</td><td>470.742</td><td>14935</td><td>471.545127118313</td><td>471.545127118313</td><td>660275/3675</td><td>14590</td><td>179.226229819039</td><td>179.226229819039</td></tr>
<tr><td>55</td><td>58</td><td>469.320</td><td>14936</td><td>470.313043438425</td><td>470.313043438425</td><td>660275/3675</td><td>14591</td><td>179.910772005613</td><td>179.910772005613</td></tr>
<tr><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>
<tr><td>82</td><td>85</td><td>472.807</td><td>14963</td><td>474.391747141177</td><td>474.391747141177</td><td>660275/3597</td><td>14618</td><td>183.09622396457</td><td>183.096223964569</td></tr>
<tr><td>83</td><td>86</td><td>458.723</td><td>14964</td><td>460.067815202225</td><td>460.067815202225</td><td>660275/3533</td><td>14619</td><td>185.083912480027</td><td>185.083912480027</td></tr>
<tr><td>84</td><td>87</td><td>458.723</td><td>14965</td><td>459.44615002462</td><td>459.44615002462</td><td>660275/3675</td><td>14620</td><td>178.488933360593</td><td>178.488933360593</td></tr>
<tr><td>85</td><td>88</td><td>458.723</td><td>14966</td><td>457.131689103098</td><td>457.131689103098</td><td>660275/3675</td><td>14621</td><td>178.428801020399</td><td>178.428801020399</td></tr>
<tr><td>86</td><td>89</td><td>487.783</td><td>14967</td><td>487.312425421656</td><td>487.312425421656</td><td>660275/3675</td><td>14622</td><td>177.895295200646</td><td>177.895295200646</td></tr>
<tr><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>
<tr><td>113</td><td>116</td><td>472.807</td><td>14994</td><td>470.62799370529</td><td>470.62799370529</td><td>660275/3675</td><td>14649</td><td>180.508444465491</td><td>180.508444465491</td></tr>
<tr><td>114</td><td>117</td><td>487.783</td><td>14995</td><td>489.238231814776</td><td>489.238231814775</td><td>660275/3675</td><td>14650</td><td>180.033576322752</td><td>180.033576322752</td></tr>
<tr><td>115</td><td>118</td><td>487.783</td><td>14996</td><td>488.948607083534</td><td>488.948607083534</td><td>660275/3675</td><td>14651</td><td>180.668282988746</td><td>180.668282988746</td></tr>
</table>

All 230 rows are in `compare.csv`. Three cells (for example time 82 SPIFFI and time 114 raw above) differ from the generated value by one unit of the 15th significant digit; the rest are identical at 15 digits.

## Figure 4d compared with the source data

`extract_figure_points.py` reads the plotted points of Fig. 4d from the article PDF (vector graphics; axis calibration from the figure's own tick marks), and `checks.py` pairs each point with the file's row for the same time point.

| panel | series | file column | plotted points | file values | plotted points within tolerance | tolerance | plotted − file (min to max) | file time points not plotted |
|---|---|---|---|---|---|---|---|---|
| 4d bottom | WF resolution (line vertex) | resolution (nm) / raw | 110 | 115 | 110 | ±0.01 nm | +0.0008 to +0.0037 | 111-115 |
| 4d bottom | SPIFFI resolution (line vertex) | resolution (nm) / SPIFFI | 110 | 115 | 110 | ±0.01 nm | -0.0003 to +0.0013 | 111-115 |
| 4d top | WF intensity (circle centre) | intensity / raw | 110 | 115 | 110 | ±0.001 AU | +0.0000 to +0.0000 | 111-115 |
| 4d top | SPIFFI intensity (square centre) | intensity / SPIFFI | 110 | 115 | 0 | ±0.001 AU | +0.0291 to +0.0291 | 111-115 |

- **Bottom panel (resolution).** Both lines plot the file's values: all 110 vertices of each line lie within 0.004 nm of the file's cells for time 1–110 s, all of which the replay reproduces. The file's last five time points (111–115 s) are not plotted; the paper's 178.4 nm and 479.0 nm include them (`checks.py`, observation 1).
- **Top panel (intensity).** The WF circles equal the file's "intensity / raw" values. The SPIFFI squares are the file's "intensity / SPIFFI" values shifted up by 0.0291 at every time point, and the orange horizontal line is drawn at 1.0291, the mean of the plotted squares. The intensity columns are not reproduced by a generator.

## Figure overlays

Left: the panel as published. Right: the same crop with each file value drawn at its own (time, value) position, in red for cells `replay.py` reproduces and in blue for the file's other values. The markers at 111–115 s lie to the right of the plotted range.

![Fig. 4d: published, and with the Source Data Fig. 4 values drawn on top](overlays/figure_4d_overlay.png)

Fig. 4d of Guo et al. 2026 (CC BY 4.0), with the Source Data Fig. 4 values drawn on top.

## Supporting observations

From `python checks.py`:

1. **The paper's statistics come from the reproduced cells.** The sheet's row 119 is `=AVERAGE(D4:D118)` / `=AVERAGE(E4:E118)` and row 120 `=STDEV.P(...)`. Over all 115 time points, SPIFFI has mean 178.3503 and population SD 3.4086, and widefield 479.0071 and 20.6545: the paper's "178.4 nm (s.d. = 3.4)" and "479.0 nm (s.d. = 20.7)".
2. **Size of the generator part.** In the SPIFFI column the 2·z part has SD 1.7788 and the levels SD 3.2515; in the widefield column 1.0987 and 20.5369.
3. **Controls.** Shifting the draws by −2, −1, +1 or +2 positions gives 115 distinct residuals in both columns and no three-decimal widefield residual; with the right draws there are 17 and 25 distinct residuals. Uniform `rand` draws at the same positions give 115 distinct residuals.
4. **SPIFFI levels.** Every residual is 660275/k − m to within 5.4 × 10⁻¹³; 660275 = 5² × 7⁴ × 11. The level 660275/3675 (= 539/3 = 179.667 nm) holds 74 time points and 660275/3739 (176.591 nm) 21. Eleven time points (5–9, 11, 68–70, 75, 76) have m between 3 and 10.
5. **Widefield levels.** Every residual is a three-decimal number to within 5.1 × 10⁻¹³; there are 25 distinct levels, 9 of them used once. The six most used levels (432.932 to 503.738 nm) are evenly spaced in 1/level (steps 6.493 × 10⁻⁵ per nm).
6. **Stream positions.** SPIFFI uses draws 14,537–14,651 and widefield 14,882–14,996 (0-based); the 230 draws between them (2 × 115) and the first 14,537 draws are not used by this sheet.
7. **Intensity columns.** First-difference correlation of "intensity / raw" and "intensity / SPIFFI" with every window of MATLAB's seed-0 `randn` and `rand` streams peaks at |r| ≤ 0.50, against 0.67 at the true offset for the SPIFFI resolution column. `rngdetect` 0.6.1 `screen` (CPU, default mode) of both columns, and of every numeric column of Source Data Figs. 1, 2, 3 and 5 (41592_2026_3196_MOESM7, 8, 9 and 11), found no match (`screen/`).
8. **Figure comparison**, as in the table above (written to `figure_comparison.csv`).

## Earlier version

The bioRxiv preprint (Guo, Feletti & Radenovic, "Spatial Polarization-Induced Fluorescence Fluctuation Imaging (SPIFFI) Enables Single-shot Super-Resolution and Multidimensional Imaging", posted 15 December 2025, https://doi.org/10.64898/2025.12.12.693764) reports the same summary: "SPIFFI preserves a resolution of 178.4 ± 3.4 nm, whereas the corresponding WF resolution broadens to 479.0 ± 20.7 nm." Its figures are raster images and it has no source data, so its Fig. 4d was not compared point by point.

## Authors' code

The code repository named in the paper (https://github.com/wg9661/SPIFFI, one commit dated 2026-12-17) holds the MATLAB reconstruction scripts and demonstration images. It calls `rng(61, 'philox')` before shuffling frames with `randperm` in `SPIFFI_main_singleshot.m`, `SPIFFI_main_twostage.m` and `SPIFFI_main_orientation.m`, and draws `randn` in `SPIFFIutils/plotAngle.m` ("Avoid saturation" of the displayed degree of polarization). None of its files computes a resolution time series or writes Source Data Fig. 4, and none calls `rng(0)` or `rng('default')`.

## Peer review

The journal publishes no peer-review file for this article (`scripts/peer_review_history.py` found none; the article's "Peer review information" names one reviewer and the editors).

## Not explained

- **The levels.** What the 17 SPIFFI levels (660275/k − m) and the 25 widefield levels represent. Both look like a small set of discrete values, as a resolution estimator with a discrete frequency grid would give, but the repository does not show where they come from, nor why whole numbers m between 3 and 10 are subtracted at eleven SPIFFI time points.
- **The intensity columns** ("intensity / raw" and "intensity / SPIFFI") are not reproduced by any generator tried; the plotted SPIFFI squares are 0.0291 above the file's values.
- **Unused draws.** The first 14,537 draws and the 230 between the two columns are not used by this sheet.
- The other Source Data files of the paper (Figs. 1, 2, 3 and 5) were screened (`screen/`) and gave no match; their columns were not searched for the level-plus-noise structure found here.

## Open checks

- Whether Supplementary Note 13 (decorrelation analysis) gives a pixel size and frequency grid that would produce the levels 660275/k.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41592_2026_3196_MOESM10_ESM.xlsx | `matlab:normal`, seed 0, value = `179.66666667 + 2 * draw` | — | 14620–14651 | 32 of 32 |
| F1B2 | 41592_2026_3196_MOESM10_ESM.xlsx | `matlab:normal`, seed 0, value = `179.66666667 + 2 * draw` | — | 14589–14603 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values; for `matlab:normal` they are MATLAB's `randn` (one ziggurat draw per value).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig4d_source_data.csv` | Source Data Fig. 4, sheet "Sheet1", titled "figure4d", rows 4–118, columns A–E, transcribed |
| `transcribe_source_data.py` | writes `fig4d_source_data.csv` from the workbook in `sources/` |
| `replay.py` | regenerates both resolution columns with NumPy; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave (Octave rebuilds MATLAB's randn from the seed-5489 state) |
| `compare.csv` | time, sheet row, level, draw, and published / generated / diff for both columns |
| `checks.py` | summary statistics, controls, level structure, figure comparison; writes `figure_comparison.csv` |
| `extract_figure_points.py` | reads Fig. 4d's plotted points from the article PDF into `fig4d_figure_points.csv` |
| `fig4d_figure_points.csv` | plotted points of Fig. 4d (PDF coordinates and axis values) |
| `figure_comparison.csv` | per-series agreement of Fig. 4d with the file |
| `make_overlays.py`, `overlays/figure_4d_overlay.png` | the file's values drawn on Fig. 4d |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `readme_table.py` | prints this README's two tables from `compare.csv` and `figure_comparison.csv` |
| `screen/` | `rngdetect screen` output for the intensity columns and the other Source Data files |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui replay.m
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "A.R., W.G. and L.F. acknowledge funding from the European Research Council Grant (101248059—MicroSwiss and 101020445—2D-LIQUID). The authors are supported by the EPFL Center for Imaging through its 2022 Call for Interdisciplinary Projects in Imaging. Open access funding provided by EPFL Lausanne."
