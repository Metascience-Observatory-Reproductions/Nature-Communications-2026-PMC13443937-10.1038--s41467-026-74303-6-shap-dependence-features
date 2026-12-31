# Reproducing data in "Explainable generative 3D design driven by social media semantics" with a random number generator

**Summary**

- All 10,800 values of sheet `C_samples` in the Fig. 3 Source Data file (`Fig3.xlsx`), the per-sample feature values `x` and SHAP values `shap_value` behind the twelve Fig. 3c dependence plots, are reproduced exactly by NumPy's `RandomState(42)`, drawn in one pass.
- Recipe per feature (S1–S12): `x` is normal(loc, scale) kept inside [−1, 1] (ten features) or −1 + 2·beta(a, b) (S7, S10); `shap_value` is a piecewise-linear function of `x` with round-number corner points, plus normal noise with SD 0.035–0.045.
- The paper presents these as the results of a SHAP dependence analysis: "Scatter points represent sample distributions" (Fig. 3 caption). It says nothing about simulated or generated values.
- The file's histograms (`C_histograms`) equal histograms of the unrounded generated `x` for all 12 features. Fig. 3c as published does not show exactly these values: in 7 of 12 panels its sample marks reach outside the file's `shap_value` range by more than 1 pt.

## Paper

Zhenyu Wang, Karen Sato, Jianmin Wang and Preben Hansen, "Explainable generative 3D design driven by social media semantics", *Nature Communications* 17, article 7912 (2026). DOI: [10.1038/s41467-026-74303-6](https://doi.org/10.1038/s41467-026-74303-6). Europe PMC: [PMC13443937](https://europepmc.org/article/PMC/PMC13443937).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's Source Data file, `41467_2026_74303_MOESM3_ESM.zip` (the "Source data" link on the [article page](https://doi.org/10.1038/s41467-026-74303-6), or from the PMC Open Access bucket: <https://pmc-oa-opendata.s3.amazonaws.com/PMC13443937.1/41467_2026_74303_MOESM3_ESM.zip>). Open `Fig3.xlsx`, sheet `C_samples`: columns D (`x`) and E (`shap_value`), rows 2–5401 (S1 in rows 2–451, S2 in rows 452–901, and so on to S12 in rows 4952–5401). `fig3c_samples.csv` in this repository is a transcription of that sheet, with the sheet row of each cell.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13443937-10.1038--s41467-026-74303-6-shap-dependence-features.git
   cd Nature-Communications-2026-PMC13443937-10.1038--s41467-026-74303-6-shap-dependence-features
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (Mersenne Twister), whose `normal` and `beta` streams have not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig3.xlsx, sheet C_samples: NumPy RandomState(42), after 6,060 standard-normal draws
      S1: x = normal(-0.1, 0.36) kept in [-1, 1] (2 of the first 452 draws dropped); x 450/450, shap_value 450/450
      S2: x = normal(-0.18, 0.36) kept in [-1, 1] (5 of the first 455 draws dropped); x 450/450, shap_value 450/450
      S3: x = normal(-0.08, 0.45) kept in [-1, 1] (5 of the first 455 draws dropped); x 450/450, shap_value 450/450
      S4: x = normal(0.02, 0.45) kept in [-1, 1] (12 of the first 462 draws dropped); x 450/450, shap_value 450/450
      S5: x = normal(-0.1, 0.42) kept in [-1, 1] (10 of the first 460 draws dropped); x 450/450, shap_value 450/450
      S6: x = normal(0.0, 0.36) kept in [-1, 1] (4 of the first 454 draws dropped); x 450/450, shap_value 450/450
      S7: x = -1 + 2 * beta(2, 5); x 450/450, shap_value 450/450
      S8: x = normal(0.05, 0.48) kept in [-1, 1] (20 of the first 470 draws dropped); x 450/450, shap_value 450/450
      S9: x = normal(0.03, 0.38) kept in [-1, 1] (4 of the first 454 draws dropped); x 450/450, shap_value 450/450
     S10: x = -1 + 2 * beta(2, 3.5); x 450/450, shap_value 450/450
     S11: x = normal(-0.05, 0.48) kept in [-1, 1] (22 of the first 472 draws dropped); x 450/450, shap_value 450/450
     S12: x = normal(0.08, 0.42) kept in [-1, 1] (11 of the first 461 draws dropped); x 450/450, shap_value 450/450
   x: 5400 of 5400; shap_value: 5400 of 5400
   10800 of 10800 published values in sheet C_samples reproduced at the printed precision (5 decimals).
   ```
   Success is the last line `10800 of 10800 ...` and exit status 0. It writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   rs = np.random.RandomState(42)
   rs.standard_normal(6060)                      # draws used before the sheet
   candidates = rs.normal(-0.10, 0.36, size=900) # S1 x candidates
   x = candidates[np.abs(candidates) <= 1][:450]
   noise = rs.normal(0, 0.035, size=450)
   line = np.interp(x, [-1, -0.8, -0.5, -0.2, 0, 0.3, 0.6, 0.85, 1], [-0.22, -0.23, -0.17, -0.04, 0.05, 0.17, 0.24, 0.23, 0.18])
   print(np.round(x[:4], 5))
   print(np.round(line[:4] + noise[:4], 5))
   ```
   It prints:
   ```
   [-0.08224  0.16008 -0.2315   0.75967]
   [ 0.05208  0.12216 -0.03619  0.22164]
   ```
   These are `Fig3.xlsx`, sheet `C_samples`, cells D2:D5 (`x` = −0.08224, 0.16008, −0.2315, 0.75967) and E2:E5 (`shap_value` = 0.05208, 0.12216, −0.03619, 0.22164), samples 1–4 of S1 ("Form & Shape").

## Dataset

`Fig3.xlsx` is one of three workbooks in the Source Data zip (with `Fig2.xlsx` and `Fig6.xlsx`). Its sheet `C_samples` lists, for each of the twelve "design semantic dimensions" S1–S12 (from S1, Form & Shape, to S12, Mesh Complexity), 450 samples with a feature value `x` and a SHAP value `shap_value`. Sheets `C_curves` (fitted curve and 95% CI) and `C_histograms` (20-bin counts of `x`) hold the other elements of Fig. 3c.

- Fig. 3 caption, panel c: "SHAP dependence analysis characterises the response relationships between variations in design semantic feature values and predicted generation quality. Scatter points represent sample distributions, fitted curves with confidence intervals indicate overall trends, and the histogram below shows the distribution of feature values, revealing linear or non-linear influence patterns across different design semantic dimensions."
- Results: "Further SHAP dependence analysis reveals response patterns between variations in design semantic feature values and predicted generation quality".
- Methods (dataset): "a total of 60,500 high-quality text–image pairs were retained".
- Source data statement: "Source data are provided with this paper."
- "simulat" and "random" appear only in other contexts ("simulating standard vision-language datasets", "do not constitute random noise", "random exploratory behaviour"); none refers to Fig. 3.

## Finding

The complete program. It writes all 5,400 rows of `C_samples` (both value columns):

```python
import csv

import numpy as np

N = 450                                  # samples per feature

# Each feature: how x is drawn, the corner points (knots) of its SHAP line, and the noise SD.
# "normal": draw 900 values of normal(loc, scale) and keep the first 450 inside [-1, 1].
# "beta":   x = -1 + 2 * beta(a, b).
S1 = ("S1", "normal", -0.10, 0.36, [-1, -0.8, -0.5, -0.2, 0, 0.3, 0.6, 0.85, 1], [-0.22, -0.23, -0.17, -0.04, 0.05, 0.17, 0.24, 0.23, 0.18], 0.035)
S2 = ("S2", "normal", -0.18, 0.36, [-1, -0.8, -0.5, -0.2, 0, 0.25, 0.5, 0.65, 0.85], [-0.05, -0.09, -0.10, -0.05, 0.05, 0.16, 0.26, 0.31, 0.24], 0.035)
S3 = ("S3", "normal", -0.08, 0.45, [-1, -0.5, -0.2, 0, 0.3, 0.6, 0.8, 1], [-0.08, 0.12, 0.22, 0.26, 0.28, 0.29, 0.32, 0.38], 0.04)
S4 = ("S4", "normal", 0.02, 0.45, [-1, -0.7, -0.4, 0, 0.3, 0.6, 0.8, 1], [0.16, 0.20, 0.23, 0.25, 0.255, 0.24, 0.21, 0.16], 0.035)
S5 = ("S5", "normal", -0.10, 0.42, [-1, 1], [-0.04, 0.36], 0.035)
S6 = ("S6", "normal", 0.00, 0.36, [-1, -0.5, 1], [-0.03, 0.03, 0.24], 0.035)
S7 = ("S7", "beta", 2, 5, [-1, -0.5, -0.2, 0, 0.3, 0.6], [-0.08, 0.12, 0.22, 0.27, 0.30, 0.31], 0.035)
S8 = ("S8", "normal", 0.05, 0.48, [-1, -0.8, -0.55, -0.3, 0, 0.3, 0.55, 0.75, 1], [-0.08, -0.27, -0.32, -0.25, -0.02, 0.20, 0.31, 0.29, 0.16], 0.04)
S9 = ("S9", "normal", 0.03, 0.38, [-1, 1], [-0.02, 0.46], 0.035)
S10 = ("S10", "beta", 2, 3.5, [-1, 0.5, 0.7], [-0.03, 0.12, 0.16], 0.045)
S11 = ("S11", "normal", -0.05, 0.48, [-1, -0.8, -0.55, -0.2, 0, 0.2, 0.45, 0.65, 0.85, 1], [-0.18, -0.35, -0.38, -0.25, -0.03, 0.15, 0.29, 0.31, 0.21, -0.05], 0.04)
S12 = ("S12", "normal", 0.08, 0.42, [-1, -0.75, -0.4, 0, 0.3, 0.6, 0.8, 1], [0.06, 0.12, 0.16, 0.18, 0.17, 0.14, 0.10, 0.05], 0.04)

rs = np.random.RandomState(42)           # np.random.seed(42) gives the same stream
rs.standard_normal(6060)                 # 6,060 draws used before this sheet (not identified)

table = []
for feature, rule, p1, p2, knots_x, knots_y, noise_sd in [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12]:
    # column x: the feature value of each sample
    if rule == "normal":
        candidates = rs.normal(p1, p2, size=2 * N)
        x = candidates[np.abs(candidates) <= 1][:N]
    else:
        x = -1 + 2 * rs.beta(p1, p2, size=N)
    # column shap_value: a piecewise-linear line through the knots, plus normal noise
    noise = rs.normal(0, noise_sd, size=N)
    shap_value = np.interp(x, knots_x, knots_y) + noise
    for i in range(N):
        table.append([feature, i + 1, round(x[i], 5), round(shap_value[i], 5)])

with open("C_samples_generated.csv", "w", newline="") as fh:
    writer = csv.writer(fh)
    writer.writerow(["feature_id", "sample_id", "x", "shap_value"])
    writer.writerows(table)
```

- **x.** For ten features, 900 draws of normal(loc, scale) with loc −0.18 to 0.08 and scale 0.36 to 0.48; the first 450 inside [−1, 1] are kept (2 to 22 draws per feature fall outside and are skipped). S7 and S10 are −1 + 2·beta(2, 5) and −1 + 2·beta(2, 3.5).
- **shap_value.** `np.interp` of the unrounded `x` through 2 to 10 corner points with round coordinates (S5 and S9 are straight lines: 0.16 + 0.2·x and 0.22 + 0.24·x), plus normal(0, SD) noise with SD 0.035, 0.04 or 0.045. With `x` rounded first, only 5,042 of the 5,400 `shap_value` cells reproduce (check 5). The corner points were found by least squares on a 0.05 grid and reduced to the kinks; the line outside each feature's range of `x` is not determined by the data.
- **Order.** One generator, seeded once: each feature takes its `x` draws and then its noise draws, S1 to S12. 6,060 standard-normal draws precede S1; what used them is not known (see "Not explained").
- Both columns are printed rounded to 5 decimals. Two cells are stored as text (`-8e-05`, `-7e-05`); they also match.
- The paper does not say that any Fig. 3 value was simulated.

Run and check it as in "How to reproduce".

## Published vs generated values

First and last sample of each feature, from `compare.csv` (generated values rounded to 5 decimals; all 5,400 rows are in `compare.csv`):

<table>
<tr><th rowspan="2">feature_id</th><th rowspan="2">sample_id</th><th rowspan="2">sheet row</th><th colspan="2">x</th><th colspan="2">shap_value</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>S1</td><td>1</td><td>2</td><td>-0.08224</td><td>-0.08224</td><td>0.05208</td><td>0.05208</td></tr>
<tr><td>S1</td><td>450</td><td>451</td><td>0.21762</td><td>0.21762</td><td>0.17835</td><td>0.17835</td></tr>
<tr><td>S2</td><td>1</td><td>452</td><td>0.1988</td><td>0.19880</td><td>0.10588</td><td>0.10588</td></tr>
<tr><td>S2</td><td>450</td><td>901</td><td>-0.3452</td><td>-0.34520</td><td>-0.02304</td><td>-0.02304</td></tr>
<tr><td>S3</td><td>1</td><td>902</td><td>0.35714</td><td>0.35714</td><td>0.27983</td><td>0.27983</td></tr>
<tr><td>S3</td><td>450</td><td>1351</td><td>-0.35778</td><td>-0.35778</td><td>0.21995</td><td>0.21995</td></tr>
<tr><td>S4</td><td>1</td><td>1352</td><td>-0.29341</td><td>-0.29341</td><td>0.24256</td><td>0.24256</td></tr>
<tr><td>S4</td><td>450</td><td>1801</td><td>-0.21479</td><td>-0.21479</td><td>0.2259</td><td>0.22590</td></tr>
<tr><td>S5</td><td>1</td><td>1802</td><td>0.14714</td><td>0.14714</td><td>0.24333</td><td>0.24333</td></tr>
<tr><td>S5</td><td>450</td><td>2251</td><td>-0.3089</td><td>-0.30890</td><td>0.10602</td><td>0.10602</td></tr>
<tr><td>S6</td><td>1</td><td>2252</td><td>0.51463</td><td>0.51463</td><td>0.15025</td><td>0.15025</td></tr>
<tr><td>S6</td><td>450</td><td>2701</td><td>0.06005</td><td>0.06005</td><td>0.08795</td><td>0.08795</td></tr>
<tr><td>S7</td><td>1</td><td>2702</td><td>-0.07819</td><td>-0.07819</td><td>0.23982</td><td>0.23982</td></tr>
<tr><td>S7</td><td>450</td><td>3151</td><td>0.19158</td><td>0.19158</td><td>0.1993</td><td>0.19930</td></tr>
<tr><td>S8</td><td>1</td><td>3152</td><td>-0.16473</td><td>-0.16473</td><td>-0.17792</td><td>-0.17792</td></tr>
<tr><td>S8</td><td>450</td><td>3601</td><td>-0.33214</td><td>-0.33214</td><td>-0.24586</td><td>-0.24586</td></tr>
<tr><td>S9</td><td>1</td><td>3602</td><td>-0.83341</td><td>-0.83341</td><td>-0.03158</td><td>-0.03158</td></tr>
<tr><td>S9</td><td>450</td><td>4051</td><td>-0.32089</td><td>-0.32089</td><td>0.11226</td><td>0.11226</td></tr>
<tr><td>S10</td><td>1</td><td>4052</td><td>-0.46474</td><td>-0.46474</td><td>0.04602</td><td>0.04602</td></tr>
<tr><td>S10</td><td>450</td><td>4501</td><td>-0.18049</td><td>-0.18049</td><td>0.02634</td><td>0.02634</td></tr>
<tr><td>S11</td><td>1</td><td>4502</td><td>-0.95536</td><td>-0.95536</td><td>-0.16325</td><td>-0.16325</td></tr>
<tr><td>S11</td><td>450</td><td>4951</td><td>-0.65373</td><td>-0.65373</td><td>-0.43776</td><td>-0.43776</td></tr>
<tr><td>S12</td><td>1</td><td>4952</td><td>0.30706</td><td>0.30706</td><td>0.23502</td><td>0.23502</td></tr>
<tr><td>S12</td><td>450</td><td>5401</td><td>0.70619</td><td>0.70619</td><td>0.1511</td><td>0.15110</td></tr>
</table>

## Figure 3c compared with the source data

Fig. 3 is a raster image in the article PDF, with vector tick labels on top. The y axis of each panel is calibrated from its own tick labels; the x axis cannot be: the scatter panels have no x labels, and the "−1" label of the histogram strips sits 0.16 x-units away from where the "0" and "1" labels put −1. So the comparison uses the y extent of the plotted marks (`make_overlays.py`, `figure_comparison.csv`, check 9).

| panel | file `shap_value` range | published marks, y range | 1 pt in y | marks outside the file's range by > 1 pt |
|---|---|---|---|---|
| S1 | -0.305 to 0.301 | -0.305 to 0.292 | 0.01 | no |
| S2 | -0.158 to 0.338 | -0.15 to 0.319 | 0.008 | no |
| S3 | -0.128 to 0.401 | -0.088 to 0.373 | 0.008 | no |
| S4 | 0.121 to 0.343 | 0.118 to 0.359 | 0.004 | 0.016 above |
| S5 | -0.071 to 0.374 | -0.109 to 0.379 | 0.008 | 0.038 below |
| S6 | -0.081 to 0.272 | -0.079 to 0.288 | 0.006 | 0.016 above |
| S7 | -0.118 to 0.372 | -0.12 to 0.398 | 0.008 | 0.026 above |
| S8 | -0.386 to 0.409 | -0.387 to 0.399 | 0.013 | no |
| S9 | -0.032 to 0.444 | -0.078 to 0.482 | 0.009 | 0.046 below, 0.038 above |
| S10 | -0.118 to 0.217 | -0.096 to 0.284 | 0.006 | 0.067 above |
| S11 | -0.445 to 0.396 | -0.427 to 0.34 | 0.012 | no |
| S12 | -0.012 to 0.269 | 0.028 to 0.275 | 0.004 | 0.006 above |

- In 7 of 12 panels (S4, S5, S6, S7, S9, S10, S12) the published marks reach beyond the file's lowest or highest `shap_value`, by 0.006 to 0.067; the largest is S10, whose marks reach 0.284 against a file maximum of 0.217.
- In S2, S3, S11 and at the low end of S12 the published marks stop short of the file's extremes by 0.019 to 0.056. Marks drawn over the confidence band can be missed by the colour test, so these shortfalls are weaker evidence than the overshoots.
- On the "0"/"1" label scale, the S7 marks reach x = 0.639 and its histogram bars x = 0.658; the file's S7 `x` values stop at 0.384.
- The file's `C_curves` follow the generating piecewise-linear lines to within 0.006 (check 7).

## Figure overlays

The article is licensed CC BY-NC-ND 4.0, which does not allow sharing adapted material, so no marked-up copy of the published figure is committed. The image below is Fig. 3c replotted from the file only: red, the `C_samples` points reproduced by `replay.py`; blue, the file's `C_curves` and `C_histograms`; dotted black lines, the extent of the marks and bars measured on the published panel. `make_overlays.py` also writes the published panel with the file's values drawn on it to `sources/overlays_local/` for local inspection.

![Fig. 3c: replotted from the Fig3.xlsx source data, with the extent of the published marks](overlays/figure_3c_replot.png)

Fig. 3c of Wang et al. 2026 (CC BY-NC-ND 4.0), replotted from the Source Data file `Fig3.xlsx`; no part of the published figure is reproduced.

## Supporting observations (`python checks.py`)

1. The screen's 2,391 parsed values (`rngdetect_replay_kit/published_values.csv`) equal the transcription in `fig3c_samples.csv` in 2,391 of 2,391 cells.
2. Two `C_samples` cells are stored as text (row 2935, S7 `shap_value` `-8e-05`; row 5384, S12 `x` `-7e-05`); both equal the generated value.
3. Stream positions: each normal feature uses 1,350 draws (900 `x` candidates, 450 noise), so S1's noise is draws 6960–7409 of `RandomState(42).standard_normal()`, S2's 8310–8759, and so on. The beta draws of S10 leave the generator one double out of step, so S11 and S12 sit on the stream after one `random_sample()` (draws 21845–22294 and 23195–23644).
4. Every `x` lies in [−1, 1]; 2 to 22 draws per normal feature fall outside and are skipped.
5. `shap_value` uses the unrounded `x`: with `x` rounded to 5 decimals first, 5,042 of 5,400 cells would reproduce.
6. `C_histograms` counts equal `np.histogram` of the unrounded generated `x` for 12 of 12 features, and of the printed `x` for 11 of 12: in S12 one draw, 0.0999950, printed as 0.1, is counted in the 0.0–0.1 bin.
7. `C_curves` (fitted curve and CI) follows each generating line to within 0.0013–0.0053 inside the samples' `x` range; the CI half-width is 0.024–0.073. The curve itself was not reproduced.
8. Fig. 3b (sheet `B1_SHAP beeswarm`, 180 samples per feature): the mean |`shap_value`| does not equal the bar value given in the same sheet (`Value`, equal to sheet B2's `reported_bar_value`) for any feature; for S9 it is 4.75 against 0.67, for S2 4.26 against 3.62.
9. Figure comparison: as in the table above.

## Not explained

- **The 6,060 draws before S1.** Nothing in `Fig3.xlsx` was found that uses them.
- **Fig. 3b beeswarm (`B1_SHAP beeswarm`).** Its `shap_value` and `feature_value` columns (24 columns of 180) were screened with `rngdetect` against its main index (1,105 seeds; NumPy, Python, R, MATLAB and Stata streams, first 16,000 draws) without a match (inputs and output in `screen/`); how they were produced is not known.
- **Fig. 3c as published.** Its sample marks reach outside the file's values in 7 panels, and its S7 marks and histogram extend to larger x than the file's S7 values (see above). Which numbers the figure was drawn from is not known.
- **`C_curves`.** Close to the generating lines but not reproduced; the smoother and the CI method are not known.
- **Fig. 3b bars.** The bar values do not equal the mean |SHAP| of the beeswarm values in the same file.

## Open checks

- The Code availability statement points to a Zenodo archive (10.5281/zenodo.20266390). An earlier triage reported that it holds only a placeholder SHAP wrapper; this was not rechecked here.
- `Fig2.xlsx` and `Fig6.xlsx` of the same Source Data zip were not screened with `rngdetect` for this repository.
- The x axis of Fig. 3c could be compared point by point with a version of the figure that has x tick marks (for example the authors' original plot files).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `rs.standard_normal(6060)` stands for whatever used the generator before S1; any use that leaves it in the same state gives the same values. 6,060 is even, so no cached normal is carried over.
- NumPy's legacy normal draws come in pairs (polar method). `beta(2, 3.5)` uses normal and uniform draws; for S10 it ends with one normal cached, which becomes the first S10 noise value (draw 20589 of the plain stream), and with the uniform stream one double out of step, so the other 449 S10 noise values are draws 20496–20944 of the stream after one `random_sample()` (check 3).

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0, 0.36, 13169)` | — | 12914–13168 | 255 of 255 |
| F1B2 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.36, 6431)` | — | 6195–6430 | 236 of 236 |
| F1B3 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.18, 0.36, 7858)` | — | 7678–7857 | 180 of 180 |
| F1B4 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.36, 6194)` | — | 6060–6193 | 134 of 134 |
| F1B5 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.08, 0.45, 9012)` | — | 8881–9011 | 131 of 131 |
| F1B6 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.42, 11643)` | — | 11522–11642 | 121 of 121 |
| F1B7 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.08, 0.45, 9120)` | — | 9013–9119 | 107 of 107 |
| F1B8 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0, 0.36, 12913)` | — | 12810–12912 | 103 of 103 |
| F1B9 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.42, 11848)` | — | 11748–11847 | 100 of 100 |
| F1B10 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.18, 0.36, 7611)` | — | 7519–7610 | 92 of 92 |
| F1B11 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.08, 0.45, 8880)` | — | 8791–8879 | 89 of 89 |
| F1B12 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.18, 0.36, 7498)` | — | 7410–7497 | 88 of 88 |
| F1B13 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0.02, 0.45, 10543)` | — | 10458–10542 | 85 of 85 |
| F1B14 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.36, 6512)` | — | 6432–6511 | 80 of 80 |
| F1B15 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0.02, 0.45, 10296)` | — | 10218–10295 | 78 of 78 |
| F1B16 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.08, 0.45, 9198)` | — | 9121–9197 | 77 of 77 |
| F1B17 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0.02, 0.45, 10457)` | — | 10391–10456 | 66 of 66 |
| F1B18 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.18, 0.36, 7677)` | — | 7612–7676 | 65 of 65 |
| F1B19 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.42, 11747)` | — | 11688–11746 | 59 of 59 |
| F1B20 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0.02, 0.45, 10355)` | — | 10297–10354 | 58 of 58 |
| F1B21 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.42, 11687)` | — | 11644–11686 | 43 of 43 |
| F1B22 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0, 0.36, 13264)` | — | 13226–13263 | 38 of 38 |
| F1B23 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0.02, 0.45, 10164)` | — | 10128–10163 | 36 of 36 |
| F1B24 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(0, 0.36, 13206)` | — | 13170–13205 | 36 of 36 |
| F1B25 | 41467_2026_74303_MOESM3_ESM.zip: Fig3.xlsx, sheet C_samples, column x | `np.random.seed(42)`, then `np.random.normal(-0.1, 0.42, 11521)` | — | 11487–11520 | 34 of 34 |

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
| `README.md` | this file |
| `fig3c_samples.csv` | `Fig3.xlsx` sheet `C_samples`, transcribed (sheet row, feature, sample, `x`, `shap_value`) |
| `fig3c_curves.csv`, `fig3c_histograms.csv` | sheets `C_curves` and `C_histograms`, transcribed |
| `fig3b_beeswarm.csv`, `fig3b_bars.csv` | sheets `B1_SHAP beeswarm` and `B2_SHAP attribution`, transcribed |
| `replay.py` | regenerates `C_samples` with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and diff for `x` and `shap_value`, every row |
| `checks.py` | consistency checks (stream positions, histograms, curves, Fig. 3b, figure comparison) |
| `make_overlays.py` | measures Fig. 3c in the article PDF, writes `figure_comparison.csv` and the replot |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | per-panel comparison of Fig. 3c with the file |
| `overlays/figure_3c_replot.png` | Fig. 3c replotted from the file |
| `screen/` | `rngdetect` screen inputs and output for the Fig. 3b beeswarm columns |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding; Acknowledgements). "This work is supported by the Fundamental Research Funds for the Central Universities, Shanghai Planning Office of Philosophy and Social Science (grant no. 2024BJC009) and the High-Level Foreign Experts Project grant nos. H20240599, H20240596). Additionally, this research is funded by the Shenzhen Science and Technology Program (grant no. GJHZ20220913142401002) and Shenzhen Science and Technology Program (SYSPG20241211173951079)." "This work was also supported by the Doctoral Student Special Scheme of the Youth Science and Technology Talent Cultivation Project of the China Association for Science and Technology."
