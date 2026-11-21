# Reproducing data in "Study on the Application of the Kent Index Method on the Risk Assessment of Disastrous Accidents in Subway Engineering" with a random number generator

**Summary**

- All 300 plotted points of Figure 10 ("The frontal soil deformation values of the tunneling face") equal `mean + sd * z` for the standard normals `z` at positions 3000-3299 of MATLAB's legacy generator `randn('state', 0)`, within 0.0099 axis units. `python replay.py` reproduces all 300.
- The line has five stretches with round constants: points 1-50 `-15 + 15 z`, 51-65 `-10 + 10 z`, 66-100 `-10 + 5 z`, 101-200 `-7 + 5 z`, 201-300 `-3 + 5 z`. Point `i` uses the draw at position `3000 + i - 1`, and the tunnelling distance is `2 i` m.
- The paper presents the values as construction-site results that "verify the validity" of its risk model; it never says they were generated, and it has no data availability statement.
- The values are positions in a vector figure, not printed digits. Applied at any of the other 3,000 start positions of the exported draws, the same recipe puts at most 5 of 300 points within the tolerance (`checks.py`, item 3).
- The only other series checked, the 62 markers of Figure 11 (segment uplifting), is **not** reproduced.

## Paper

Lu H, Wang M, Yang B, Rong X. "Study on the Application of the Kent Index Method on the Risk Assessment of Disastrous Accidents in Subway Engineering". *The Scientific World Journal* 2013; 2013: Article ID 360705.
DOI: [10.1155/2013/360705](https://doi.org/10.1155/2013/360705) · Europe PMC: [PMC3654242](https://europepmc.org/article/PMC/PMC3654242)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The paper proposes an improved Kent index method for risk assessment in subway engineering and applies it to the river-crossing tunnel of Nanjing subway line 10 (Section 6, "Case Study"). Figure 10 (page 9) is a line plot with the y axis "Deformation values" and the x axis "Tunneling distance (m)". Figure 10 is one vector path with 300 vertices from 2 m to 600 m.

- Caption: "The frontal soil deformation values of the tunneling face."
- Section 6.3, "Summary of Results and Analysis": "Construction information is provided to verify the validity of this study's risk assessment model." "The frontal soil deformation of the tunneling face reflects the probability of the risk. The deformation values in the different sections are shown in Figure 10." "Based on the monitoring data, risk assessment can be applied in subway construction."
- The text describes the plot: "At the initial point of 100 m, the range of the deformation values is between −30 mm and 10 mm. The deformation values at the other points are around −20 mm to 10 mm, and most of them are around −10 mm to 5 mm."
- The only simulation the paper mentions is Section 6.2: "The numerical simulation method is used to obtain the weights in this study." (Figure 7, a numerical model of the limit support stress ratio). Nothing links it to Figure 10. No data availability statement, supplementary file or mention of a random number generator was found in the article.

## Finding

```matlab
randn('state', 0);                 % MATLAB legacy (v5) normal generator
z = randn(3300, 1);
z = z(3001:3300);                  % point i uses the draw at 0-based position 3000 + i - 1

m = [repmat(-15, 50, 1); repmat(-10, 15, 1); repmat(-10, 35, 1); repmat(-7, 100, 1); repmat(-3, 100, 1)];
s = [repmat(15, 50, 1);  repmat(10, 15, 1);  repmat(5, 35, 1);   repmat(5, 100, 1);  repmat(5, 100, 1)];

y = m + s .* z;                    % Deformation values, points 1-300
x = (2:2:600)';                    % Tunneling distance (m)
plot(x, y)
```

- Ranges and distributions: five stretches of consecutive standard normals, scaled by a mean and SD of whole numbers. The values are **unrounded**: rounding the draws to 1 decimal or to integers leaves residuals of 0.0417 pt and 0.4244 pt against 0.0018 pt unrounded (`checks.py`, item 4).
- Stream positions: points 1-300 are draws 3000-3299, in order, one per point, drawn from the start of one stream. Draws 0-2999 are not attributed to anything here.
- The constants were not tuned: unconstrained fits of each stretch give 14.996 / -15.003, 9.997 / -10.005, 4.999 / -10.005, 4.999 / -7.005 and 4.999 / -3.006 (SD / mean; item 2).
- The independent `rngdetect screen` of the 300 values (`screen/`) returned the same five blocks, at positions 3000, 3050, 3065, 3100 and 3200.
- There are no derived columns. The paper does not say that these values were simulated.

**Tolerance.** `extract_figure_points.py` reads each vertex from the PDF and converts it with the tick marks of the axes. A plotted position has no printed digits, so `replay.py` uses TOL = 0.02 axis units (0.016 pt). The largest difference is 0.0099. With a free axis calibration instead of the printed ticks, all points lie within 0.0018 pt of the model (item 5); PDF coordinates carry 3 decimals of a point.

`python replay.py` (NumPy only) and `octave --no-gui --quiet replay.m` both end with:

```
300 of 300 Figure 10 deformation values within 0.02 of randn('state',0) draws 3000-3299
```

## Published vs generated values

First and last point of each stretch (`compare.csv` has all 300). `published` is read off the y axis; `generated` is `mean + sd * z`.

<table>
<tr><th rowspan="2">points</th><th rowspan="2">recipe</th><th rowspan="2">point</th><th rowspan="2">Tunneling distance (m)</th><th rowspan="2">stream position</th><th colspan="3">Deformation values</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>1-50</td><td>-15 + 15 z</td><td>1</td><td>2</td><td>3000</td><td>-2.55</td><td>-2.54</td><td>-4.48e-03</td></tr>
<tr><td>1-50</td><td>-15 + 15 z</td><td>50</td><td>100</td><td>3049</td><td>-16.43</td><td>-16.43</td><td>-8.78e-04</td></tr>
<tr><td>51-65</td><td>-10 + 10 z</td><td>51</td><td>102</td><td>3050</td><td>1.95</td><td>1.96</td><td>-8.25e-03</td></tr>
<tr><td>51-65</td><td>-10 + 10 z</td><td>65</td><td>130</td><td>3064</td><td>-4.16</td><td>-4.16</td><td>-5.62e-03</td></tr>
<tr><td>66-100</td><td>-10 + 5 z</td><td>66</td><td>132</td><td>3065</td><td>-13.26</td><td>-13.26</td><td>-2.54e-03</td></tr>
<tr><td>66-100</td><td>-10 + 5 z</td><td>100</td><td>200</td><td>3099</td><td>-17.85</td><td>-17.84</td><td>-1.29e-03</td></tr>
<tr><td>101-200</td><td>-7 + 5 z</td><td>101</td><td>202</td><td>3100</td><td>-6.30</td><td>-6.30</td><td>-4.50e-03</td></tr>
<tr><td>101-200</td><td>-7 + 5 z</td><td>200</td><td>400</td><td>3199</td><td>-5.46</td><td>-5.45</td><td>-6.02e-03</td></tr>
<tr><td>201-300</td><td>-3 + 5 z</td><td>201</td><td>402</td><td>3200</td><td>2.06</td><td>2.07</td><td>-6.82e-03</td></tr>
<tr><td>201-300</td><td>-3 + 5 z</td><td>300</td><td>600</td><td>3299</td><td>-6.33</td><td>-6.33</td><td>-3.64e-03</td></tr>
</table>

## Figure overlays

Red ring: a published point the generator reproduces. Black `+`: the generated value, at the point's own x position. Grey ring: an extracted point that is not reproduced (none in Figure 10). Produced by `python make_overlays.py`.

![Figure 10: 300 of 300 points reproduced](overlays/figure_10_overlay.png)
Figure 10 of Lu et al. 2013 (CC BY 3.0), with markers added.

![Figure 10, points 1-30, close-up](overlays/figure_10_zoom_points_1-30.png)
Close-up of Figure 10 of Lu et al. 2013 (CC BY 3.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Reading the PDF.** 300 vertices; neighbouring points are 1.992 to 2.008 m apart. Largest tick residual of the axis calibration: 0.0165 (y) and 0.0421 (x) axis units.
2. **Unconstrained fit** of each stretch to its draws: see above; largest residual 0.0019-0.0026.
3. **Control.** At start position 3000, 300 of 300 points are within 0.02. At each of the other 3,000 start positions (0-2999) of the exported draws, at most 5.
4. **Rounding.** After refitting the axis, the largest distance of a point from the model is 0.0018 pt unrounded, 0.0021 pt for 3 decimals, 0.0059 pt for 2, 0.0417 pt for 1, and 0.4244 pt for integers.
5. **Free calibration.** `y_pt = 94.3819 - 0.80350 * generated`, largest residual 0.0018 pt.
6. **Markers.** 141 small filled markers lie on the first 141 vertices of the line (largest y offset from the vertex 0.0255 pt); the other 159 vertices have none.
7. **Text against the plot.** Up to 100 m the values range from -43.5 to 14.4, and 43 of 50 lie in the text's "between −30 mm and 10 mm". Beyond 100 m they range from -28.1 to 8.2; 246 of 250 lie in "around −20 mm to 10 mm" and 184 in "−10 mm to 5 mm".
8. **Figure 11.** For 62 markers read from page 9, the best |r| with 10 consecutive draws at any start position of the exported draws is 0.968 (a reproduced block gives 1.000). `rngdetect screen` on the 62 values (`screen/out_fig11`) found nothing.

## Not explained

- **Draws 0-2999 and from 3300.** What, if anything, used them is unknown. 3000 is 10 blocks of 300, so a `randn(300, 11)` call whose last column was plotted would give the same stream; this was not verified.
- **Why the constants change** at points 51, 66, 101 and 201 (100, 130, 200 and 400 m).
- **The text and the first stretch.** The text gives -30 to 10 for the first 100 m; the plotted points reach -43.5 (item 7).
- **Differences up to 0.0099.** They are almost all negative (292 of 300) and are at the level of the PDF's tick calibration (item 5); not further analysed.
- **Figure 11** (62 markers) and Figures 8 and 9 (risk scores): no reproduction. The screen's table pass found no numeric column of 8 or more values in Tables 1-8. Figures 8 and 9 were not checked by hand.
- **How the values reached the figure.** A match does not say.

## Technical notes

- `randn('state', 0)` selects MATLAB's version 5 normal generator (the default up to R2006b). Its algorithm is not published in a form that a short script can rebuild, so `matlab_v5_randn_seed0_draws.txt` holds its first 3,300 draws, exported from MATLAB R2026b (`randn('state',0); randn(3300,1)`; the first three are -0.4326, -1.6656, 0.1253). `replay.m` regenerates them in MATLAB and checks them against the file; GNU Octave has no such generator and reads the file. `replay.py` reads the file.
- The screen's replay kit lists one block, draws 3008-3018 (points 9-19, 9 values claimed), and reports "0 of 9 reproduced": it compares PDF coordinates in points with a float32-sized tolerance (1e-8) that a plotted position cannot meet. This repository converts the points to axis units and uses the explicit tolerance above.

## Open checks

- The authors' monitoring data or script would show whether Figure 10 plots measurements.
- An earlier version of the work (thesis or conference paper) was not searched for.
- The legacy generator was not reimplemented independently of MATLAB; the draws come from an export.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC3654242.1/PMC3654242.1.pdf [page 9], y 'p9-fam0' | `matlab_v5:normal`, seed 0, value = `106.45277904143737 + -12.055558166884815 * draw` | — | 3008–3018 | 0 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv` | the 300 points read from Figure 10: PDF x and y (pt), Tunneling distance (m), Deformation values |
| `axes.csv` | axis tick marks (PDF coordinate and label) used for the calibration |
| `extract_figure_points.py` | reads the points and axes from the article PDF (PyMuPDF; `sources/10.1155--2013--360705.pdf`) |
| `replay.py`, `replay.m` | regenerate the 300 values (NumPy only; MATLAB/Octave); `replay.py` writes `compare.csv` |
| `matlab_v5_randn_seed0_draws.txt` | the first 3,300 draws of `randn('state',0)`, exported from MATLAB R2026b |
| `compare.csv` | published, generated (exact) and difference for each point, with its stream position |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/` | the figure overlays above |
| `screen/` | inputs and outputs of the independent `rngdetect screen` of Figures 10 and 11 |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv`, `replay.py`, and the `compare.csv` it writes |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python extract_figure_points.py   # optional: rebuilds the CSV from sources/10.1155--2013--360705.pdf
python make_overlays.py           # optional: redraws overlays/ (needs the same PDF)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgment). "This project was supported by the Science Fund for Creative Research Groups of the National Natural Science Foundation of China (no. 51021001)."
