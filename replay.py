"""Regenerate the Fig. 3c source data (Fig3.xlsx, sheet C_samples) with NumPy and compare every cell.

The sheet holds 12 design features (S1-S12) x 450 samples, with two value columns:
  x           the feature value of each sample (plotted on the horizontal axis of Fig. 3c)
  shap_value  the SHAP value of each sample (plotted on the vertical axis)

Recipe (NumPy legacy RandomState, seed 42, one generator for the whole sheet):
  1. 6,060 standard-normal draws are used before the first feature (what used them is not known).
  2. For each feature in order S1..S12:
       x:     either 900 draws of normal(loc, scale), keeping the first 450 that lie in [-1, 1],
              or -1 + 2 * beta(a, b) for 450 draws (S7 and S10);
       noise: 450 draws of normal(0, sd);
       shap_value = (piecewise-linear function of the unrounded x) + noise.
  3. Both columns are printed rounded to 5 decimals.

Writes compare.csv (published, generated and diff for every cell) and exits non-zero on any mismatch.
"""
import csv
import sys

import numpy as np

N_SAMPLES = 450
DRAWS_BEFORE_SHEET = 6060

# feature, x rule, knots of the SHAP response line (x positions, values), noise SD
FEATURES = [
    ("S1", ("normal", -0.10, 0.36), [-1, -0.8, -0.5, -0.2, 0, 0.3, 0.6, 0.85, 1], [-0.22, -0.23, -0.17, -0.04, 0.05, 0.17, 0.24, 0.23, 0.18], 0.035),
    ("S2", ("normal", -0.18, 0.36), [-1, -0.8, -0.5, -0.2, 0, 0.25, 0.5, 0.65, 0.85], [-0.05, -0.09, -0.10, -0.05, 0.05, 0.16, 0.26, 0.31, 0.24], 0.035),
    ("S3", ("normal", -0.08, 0.45), [-1, -0.5, -0.2, 0, 0.3, 0.6, 0.8, 1], [-0.08, 0.12, 0.22, 0.26, 0.28, 0.29, 0.32, 0.38], 0.04),
    ("S4", ("normal", 0.02, 0.45), [-1, -0.7, -0.4, 0, 0.3, 0.6, 0.8, 1], [0.16, 0.20, 0.23, 0.25, 0.255, 0.24, 0.21, 0.16], 0.035),
    ("S5", ("normal", -0.10, 0.42), [-1, 1], [-0.04, 0.36], 0.035),
    ("S6", ("normal", 0.00, 0.36), [-1, -0.5, 1], [-0.03, 0.03, 0.24], 0.035),
    ("S7", ("beta", 2, 5), [-1, -0.5, -0.2, 0, 0.3, 0.6], [-0.08, 0.12, 0.22, 0.27, 0.30, 0.31], 0.035),
    ("S8", ("normal", 0.05, 0.48), [-1, -0.8, -0.55, -0.3, 0, 0.3, 0.55, 0.75, 1], [-0.08, -0.27, -0.32, -0.25, -0.02, 0.20, 0.31, 0.29, 0.16], 0.04),
    ("S9", ("normal", 0.03, 0.38), [-1, 1], [-0.02, 0.46], 0.035),
    ("S10", ("beta", 2, 3.5), [-1, 0.5, 0.7], [-0.03, 0.12, 0.16], 0.045),
    ("S11", ("normal", -0.05, 0.48), [-1, -0.8, -0.55, -0.2, 0, 0.2, 0.45, 0.65, 0.85, 1], [-0.18, -0.35, -0.38, -0.25, -0.03, 0.15, 0.29, 0.31, 0.21, -0.05], 0.04),
    ("S12", ("normal", 0.08, 0.42), [-1, -0.75, -0.4, 0, 0.3, 0.6, 0.8, 1], [0.06, 0.12, 0.16, 0.18, 0.17, 0.14, 0.10, 0.05], 0.04),
]


def generate():
    rs = np.random.RandomState(42)
    rs.standard_normal(DRAWS_BEFORE_SHEET)
    out = {}
    for fid, rule, knots_x, knots_y, noise_sd in FEATURES:
        if rule[0] == "normal":
            candidates = rs.normal(rule[1], rule[2], size=2 * N_SAMPLES)
            kept = candidates[np.abs(candidates) <= 1]
            assert len(kept) >= N_SAMPLES
            x = kept[:N_SAMPLES]
            n_rejected = int(np.argmax(np.cumsum(np.abs(candidates) <= 1) == N_SAMPLES)) + 1 - N_SAMPLES
        else:
            x = -1 + 2 * rs.beta(rule[1], rule[2], size=N_SAMPLES)
            n_rejected = None
        noise = rs.normal(0, noise_sd, size=N_SAMPLES)
        shap = np.interp(x, knots_x, knots_y) + noise
        out[fid] = (x, shap, n_rejected, noise)
    return out


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    published = {}
    with open("fig3c_samples.csv", newline="") as fh:
        for r in csv.DictReader(fh):
            published.setdefault(r["feature_id"], []).append(r)
    gen = generate()

    rows, n_ok, n_all = [], {"x": 0, "shap_value": 0}, 0
    print("Fig3.xlsx, sheet C_samples: NumPy RandomState(42), after 6,060 standard-normal draws")
    for fid, rule, *_ in FEATURES:
        x, shap, n_rej, _ = gen[fid]
        pub = published[fid]
        assert len(pub) == N_SAMPLES
        ok_x = ok_s = 0
        for i, r in enumerate(pub):
            px, ps = float(r["x"]), float(r["shap_value"])
            gx, gs = float(x[i]), float(shap[i])
            mx = round(gx, 5) == px
            ms = round(gs, 5) == ps
            ok_x += mx
            ok_s += ms
            rows.append({
                "sheet_row": r["sheet_row"], "feature_id": fid, "sample_id": r["sample_id"],
                "x_published": r["x"], "x_generated": repr(gx), "x_diff": fmt_diff(px - gx),
                "shap_value_published": r["shap_value"], "shap_value_generated": repr(gs),
                "shap_value_diff": fmt_diff(ps - gs),
            })
        n_ok["x"] += ok_x
        n_ok["shap_value"] += ok_s
        n_all += N_SAMPLES
        if rule[0] == "normal":
            how = f"x = normal({rule[1]}, {rule[2]}) kept in [-1, 1] ({n_rej} of the first {N_SAMPLES + n_rej} draws dropped)"
        else:
            how = f"x = -1 + 2 * beta({rule[1]}, {rule[2]})"
        print(f"  {fid:>3}: {how}; x {ok_x}/{N_SAMPLES}, shap_value {ok_s}/{N_SAMPLES}")

    with open("compare.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    total_ok = n_ok["x"] + n_ok["shap_value"]
    total = 2 * n_all
    print(f"x: {n_ok['x']} of {n_all}; shap_value: {n_ok['shap_value']} of {n_all}")
    print(f"{total_ok} of {total} published values in sheet C_samples reproduced at the printed precision (5 decimals).")
    sys.exit(0 if total_ok == total else 1)


if __name__ == "__main__":
    main()
