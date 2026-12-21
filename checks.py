"""Consistency checks on the Fig3.xlsx source data (transcribed in the fig3*.csv files).

Prints numbered observations. Checks 2-4 regenerate the stream with replay.generate() (NumPy only).
"""
import csv
import os
import re
from collections import defaultdict

import numpy as np

from replay import FEATURES, N_SAMPLES, generate


def rows(name):
    with open(name, newline="") as fh:
        return list(csv.DictReader(fh))


samples = defaultdict(list)
for r in rows("fig3c_samples.csv"):
    samples[r["feature_id"]].append(r)
X = {f: np.array([float(r["x"]) for r in v]) for f, v in samples.items()}
Y = {f: np.array([float(r["shap_value"]) for r in v]) for f, v in samples.items()}
gen = generate()
n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


# 1. transcription vs the screen's parse
kit = "rngdetect_replay_kit/published_values.csv"
if os.path.exists(kit):
    by_row = {int(r["sheet_row"]): r for r in rows("fig3c_samples.csv")}
    k = [r for r in rows(kit)]
    same = sum(float(by_row[int(re.search(r"D(\d+)", r["location"]).group(1))]["x"]) == float(r["published"]) for r in k)
    obs(f"Transcription: the screen's {len(k)} parsed values (column x, cells D2:D2701) equal fig3c_samples.csv in {same} of {len(k)} cells.")
text_cells = [r for r in rows("fig3c_samples.csv") if "e-" in r["x"] or "e-" in r["shap_value"]]
obs("Two cells are stored in the workbook as text, not numbers: " + "; ".join(
    f"row {r['sheet_row']} ({r['feature_id']} sample {r['sample_id']}) x={r['x']} shap_value={r['shap_value']}" for r in text_cells)
    + ". Both equal the generated value rounded to 5 decimals (replay.py compares them as numbers).")

# 2. stream positions
z_even = np.random.RandomState(42).standard_normal(26000)
rs = np.random.RandomState(42)
rs.random_sample(1)
z_odd = rs.standard_normal(26000)


def locate(block):
    """(stream name, first position) of a run of standard-normal draws, or None."""
    for name, z in (("even", z_even), ("odd", z_odd)):
        for p in np.where(np.abs(z[:-len(block)] - block[0]) < 1e-12)[0]:
            if np.abs(z[p:p + len(block)] - block).max() < 1e-12:
                return name, int(p)
    return None


lines = []
for fid, rule, kx, ky, sd in FEATURES:
    noise = gen[fid][3] / sd
    where = locate(noise)
    if where:
        lines.append(f"{fid} noise = standard-normal draws {where[1]}-{where[1] + N_SAMPLES - 1} of the {where[0]} stream")
    else:
        first, rest = locate(noise[:1]), locate(noise[1:])
        lines.append(f"{fid} noise: first value = draw {first[1]} of the {first[0]} stream (a normal left over from the beta draws), "
                     f"the other {N_SAMPLES - 1} = draws {rest[1]}-{rest[1] + N_SAMPLES - 2} of the {rest[0]} stream")
obs("Stream positions (\"even\" = RandomState(42).standard_normal(); \"odd\" = the same after one random_sample()):\n   "
    + "\n   ".join(lines)
    + "\n   The normal features use 1,350 draws each (900 x candidates, then 450 noise draws), so consecutive normal features'"
    "\n   noise blocks start 1,350 draws apart; the beta draws of S7 and S10 use a variable number of draws, and those of"
    "\n   S10 leave the generator one double (two 32-bit words) out of step with the even stream.")

# 3. bounds
lines = []
for fid, rule, *_ in FEATURES:
    x = gen[fid][0]
    lines.append(f"{fid} {x.min():.5f}..{x.max():.5f}" + (f", {gen[fid][2]} draws outside [-1, 1] skipped" if rule[0] == "normal" else " (beta, no draws skipped)"))
obs("Every x lies in [-1, 1]:\n   " + "\n   ".join(lines))

# rounded vs unrounded x inside the SHAP line
same_r = 0
for fid, rule, kx, ky, sd in FEATURES:
    x, shap, _, noise = gen[fid]
    same_r += int(np.sum(np.round(np.interp(np.round(x, 5), kx, ky) + noise, 5) == Y[fid]))
obs(f"shap_value is built from the unrounded x: with x rounded to 5 decimals first, {same_r} of {len(FEATURES) * N_SAMPLES} "
    f"shap_value cells would be reproduced instead of all {len(FEATURES) * N_SAMPLES}.")

# 4. histograms (sheet C_histograms) are histograms of the generated x
H = defaultdict(list)
for r in rows("fig3c_histograms.csv"):
    H[r["feature_id"]].append(r)
eq_unr = eq_pr = 0
diffs = []
for fid in X:
    edges = [float(H[fid][0]["bin_left"])] + [float(r["bin_right"]) for r in H[fid]]
    counts = np.array([int(r["count"]) for r in H[fid]])
    eq_unr += np.array_equal(counts, np.histogram(gen[fid][0], bins=edges)[0])
    hp = np.histogram(X[fid], bins=edges)[0]
    eq_pr += np.array_equal(counts, hp)
    if not np.array_equal(counts, hp):
        diffs.append(f"{fid}: bins {[int(i) + 1 for i in np.where(counts != hp)[0]]} differ by {[int(v) for v in counts[counts != hp] - hp[counts != hp]]}")
near = [v for v in gen["S12"][0] if abs(v - 0.1) < 1e-4]
obs(f"Sheet C_histograms (Fig. 3c strips, 20 bins of 0.1, 450 per feature): counts equal np.histogram of the unrounded generated x "
    f"for {eq_unr} of 12 features, and of the printed x for {eq_pr} of 12 ({'; '.join(diffs)}). "
    f"The S12 difference is one draw, {near[0]:.7f}, printed as 0.1, which falls in bin 0.0-0.1 before rounding.")

# 5. curves (sheet C_curves) against the generating line
C = defaultdict(list)
for r in rows("fig3c_curves.csv"):
    C[r["feature_id"]].append([float(r[k]) for k in ("x", "SHAP", "ci_low", "ci_high")])
lines = []
for fid, rule, kx, ky, sd in FEATURES:
    c = np.array(C[fid])
    inside = (c[:, 0] >= X[fid].min()) & (c[:, 0] <= X[fid].max())
    d = np.abs(c[:, 1] - np.interp(c[:, 0], kx, ky))
    half = (c[:, 3] - c[:, 2]) / 2
    lines.append(f"{fid}: max |SHAP - line| {d[inside].max():.4f} inside the samples' x range "
                 f"({inside.sum()} of 101 grid points); CI half-width {half.min():.3f}-{half.max():.3f}")
obs("Sheet C_curves (Fig. 3c fitted curve and 95% CI, 101 points from -1 to 1) against the piecewise-linear line "
    "used to generate shap_value (replay.py knots):\n   " + "\n   ".join(lines)
    + "\n   The curve follows the generating line to within 0.006 where there are samples; it was not reproduced exactly.")

# 6. Fig. 3b: beeswarm (B1) against the bar values
B = defaultdict(list)
for r in rows("fig3b_beeswarm.csv"):
    B[r["feature_id"]].append(r)
lines = []
for fid, v in B.items():
    s = np.array([float(r["shap_value"]) for r in v])
    lines.append(f"{fid}: mean |shap_value| {np.abs(s).mean():.2f}, bar value {v[0]['Value']} (n={len(v)})")
obs("Sheet B1 (Fig. 3b beeswarm, 180 samples per feature) against its own 'Value' column, which equals "
    "B2's reported_bar_value:\n   " + "\n   ".join(lines))

# 7. figure comparison
if os.path.exists("figure_comparison.csv"):
    fc = rows("figure_comparison.csv")
    out_lines = []
    n_out = 0
    for r in fc:
        tol = float(r["y_tolerance"])
        lo = float(r["file_y_min"]) - float(r["plotted_y_min"])
        hi = float(r["plotted_y_max"]) - float(r["file_y_max"])
        flags = []
        if lo > tol:
            flags.append(f"marks {lo:.3f} below the file's lowest shap_value")
        if hi > tol:
            flags.append(f"marks {hi:.3f} above the file's highest shap_value")
        n_out += bool(flags)
        out_lines.append(f"{r['panel']}: file y {r['file_y_min']}..{r['file_y_max']}, published marks "
                         f"{r['plotted_y_min']}..{r['plotted_y_max']} (1 pt = {tol})" + ("; " + ", ".join(flags) if flags else ""))
    obs(f"Fig. 3c against the file (figure_comparison.csv, y read from each panel's tick labels): in {n_out} of {len(fc)} panels "
        "the published sample marks reach beyond the file's shap_value range by more than 1 pt:\n   " + "\n   ".join(out_lines)
        + f"\n   x cannot be read reliably: the '-1' label sits {float(fc[0]['x_tolerance']):.2f} x-units from where the '0' "
        "and '1' labels put -1. On the '0'/'1' scale the S7 marks reach x = "
        + next(r["plotted_x_max"] for r in fc if r["panel"].endswith("S7"))
        + " and its bars x = " + next(r["hist_x_max"] for r in fc if r["panel"].endswith("S7"))
        + ", while the file's S7 x stop at " + next(r["file_x_max"] for r in fc if r["panel"].endswith("S7")) + ".")
print()
