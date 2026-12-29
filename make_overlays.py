"""Compare Fig. 3c of the article with the Fig3.xlsx source data (sheets C_samples, C_curves, C_histograms).

Fig. 3 is a raster image in the article PDF; its tick labels are vector text laid over it.
  * y axis of each scatter panel: calibrated from the panel's own outermost two y tick labels
    (text centre = tick position; the labels sit on the panel's horizontal grid lines).
  * x axis: the scatter panels have no x labels. The histogram strip under each panel has the labels
    "-1", "0" and "1"; their spacing is uneven (the "-1" label sits about 6 pt right of where the
    "0"-"1" spacing puts -1), so x is calibrated from the "0" and "1" labels and every x reading
    carries that uncertainty (reported in figure_comparison.csv as x_label_offset).

Measured from the published panel, per feature:
  plotted_y_min / plotted_y_max  lowest and highest blue sample mark (mark centre: half a mark
                                 width is removed from the outer pixel row)
  plotted_x_min / plotted_x_max  leftmost and rightmost blue sample mark
  hist_x_min / hist_x_max        left and right end of the published histogram bars
These are compared with the file's values. Nothing is fitted to the data.

Outputs
  figure_comparison.csv               one row per panel
  overlays/figure_3c_replot.png       Fig. 3c replotted from Fig3.xlsx, with the measured
                                      published extents marked (no published pixels; the article
                                      is CC BY-NC-ND)
  sources/overlays_local/figure_3c_overlay.png   published panel with the file values drawn on top
                                      (local only, not committed)
"""
import csv
import os
import re
from collections import defaultdict

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

PDF = "sources/10.1038--s41467-026-74303-6.pdf"
PAGE = 4                    # 0-based page index of Fig. 3
SCALE = 6                   # pixels per PDF point
MARK_HALF_PT = 0.75         # half the width of a sample mark ("x" marker), in points
# Panel layout in PDF points (page 5): scatter frame left edges per column, bottoms per row
COL_LEFT = [75.5, 196.2, 316.8, 437.5]
FRAME_W = 94.0
ROW_TOP = [252.0, 354.0, 456.0]
ROW_BOTTOM = [331.5, 432.8, 534.2]
HIST_TOP = [338.5, 439.0, 541.5]
HIST_BOTTOM = [351.5, 452.8, 554.2]
LABEL_X = [(64, 77), (185, 198), (305, 319), (425, 439)]   # where the y tick labels are
LEGEND_S1 = (76.0, 252.0, 113.0, 283.0)                      # legend box inside panel S1


def load():
    samples, curves, hists = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open("fig3c_samples.csv")):
        samples[r["feature_id"]].append((float(r["x"]), float(r["shap_value"])))
    for r in csv.DictReader(open("fig3c_curves.csv")):
        curves[r["feature_id"]].append([float(r[k]) for k in ("x", "SHAP", "ci_low", "ci_high")])
    for r in csv.DictReader(open("fig3c_histograms.csv")):
        hists[r["feature_id"]].append((float(r["bin_left"]), float(r["bin_right"]), int(r["count"])))
    reproduced = defaultdict(int)
    for r in csv.DictReader(open("compare.csv")):
        if round(float(r["x_generated"]), 5) == float(r["x_published"]) and \
                round(float(r["shap_value_generated"]), 5) == float(r["shap_value_published"]):
            reproduced[r["feature_id"]] += 1
    return samples, {k: np.array(v) for k, v in curves.items()}, hists, reproduced


def calibrations(page):
    words = page.get_text("words")
    cal = {}
    for k in range(12):
        r, c = divmod(k, 4)
        ylabs = sorted(
            (float(w[4]), (w[1] + w[3]) / 2) for w in words
            if LABEL_X[c][0] <= w[0] <= LABEL_X[c][1] and ROW_TOP[r] - 2 <= w[1] <= ROW_BOTTOM[r]
            and re.fullmatch(r"-?\d+\.\d+", w[4]))
        (v0, y0), (v1, y1) = ylabs[0], ylabs[-1]
        xl = {w[4]: (w[0] + w[2]) / 2 for w in words
              if COL_LEFT[c] - 2 <= w[0] <= COL_LEFT[c] + FRAME_W + 2 and HIST_BOTTOM[r] <= w[1] <= HIST_BOTTOM[r] + 4}
        x0, x1 = xl["0"], xl["1"]
        cal[f"S{k + 1}"] = {
            "y": (v0, y0, v1, y1), "x": (x0, x1), "ylabels": ylabs,
            "x_label_offset": xl["-1"] - (x0 - (x1 - x0)),   # pt: "-1" label vs -1 implied by "0","1"
            "row": r, "col": c,
        }
    return cal


def y_to_pt(c, v):
    v0, y0, v1, y1 = c["y"]
    return y0 + (v - v0) * (y1 - y0) / (v1 - v0)


def pt_to_y(c, yp):
    v0, y0, v1, y1 = c["y"]
    return v0 + (yp - y0) * (v1 - v0) / (y1 - y0)


def x_to_pt(c, v):
    x0, x1 = c["x"]
    return x0 + v * (x1 - x0)


def pt_to_x(c, xp):
    x0, x1 = c["x"]
    return (xp - x0) / (x1 - x0)


def render(page, rect):
    pix = page.get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), clip=rect)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].copy()


def measure(page, fid, c):
    r, col = c["row"], c["col"]
    box = fitz.Rect(COL_LEFT[col], ROW_TOP[r], COL_LEFT[col] + FRAME_W, ROW_BOTTOM[r])
    a = render(page, box).astype(int)
    blue = (a[:, :, 2] - a[:, :, 0] > 40) & (a[:, :, 2] > 150)
    if fid == "S1":   # blank the legend
        lx0, ly0, lx1, ly1 = LEGEND_S1
        blue[: int((ly1 - box.y0) * SCALE), : int((lx1 - box.x0) * SCALE)] = False
    rows = np.where(blue.sum(1) >= 2)[0]
    cols = np.where(blue.sum(0) >= 2)[0]
    top = box.y0 + rows[0] / SCALE + MARK_HALF_PT
    bot = box.y0 + rows[-1] / SCALE - MARK_HALF_PT
    left = box.x0 + cols[0] / SCALE + MARK_HALF_PT
    right = box.x0 + cols[-1] / SCALE - MARK_HALF_PT
    hbox = fitz.Rect(COL_LEFT[col], HIST_TOP[r], COL_LEFT[col] + FRAME_W, HIST_BOTTOM[r])
    h = render(page, hbox).astype(int)
    fill = np.where(((h[:, :, 2] - h[:, :, 0]) > 25).sum(0) > 0)[0]
    return {
        "plotted_y_min": pt_to_y(c, bot), "plotted_y_max": pt_to_y(c, top),
        "plotted_x_min": pt_to_x(c, left), "plotted_x_max": pt_to_x(c, right),
        "hist_x_min": pt_to_x(c, hbox.x0 + fill[0] / SCALE), "hist_x_max": pt_to_x(c, hbox.x0 + (fill[-1] + 1) / SCALE),
    }


def main():
    samples, curves, hists, reproduced = load()
    doc = fitz.open(PDF)
    page = doc[PAGE]
    cal = calibrations(page)
    table = []
    for k in range(12):
        fid = f"S{k + 1}"
        c = cal[fid]
        m = measure(page, fid, c)
        xy = np.array(samples[fid])
        y_tol = abs(pt_to_y(c, 0) - pt_to_y(c, 1))        # 1 pt in y units
        x_tol = abs(c["x_label_offset"]) / (c["x"][1] - c["x"][0])
        table.append({
            "panel": f"Fig. 3c {fid}", "file_points": len(xy), "reproduced_points": reproduced[fid],
            "file_y_min": round(xy[:, 1].min(), 3), "plotted_y_min": round(m["plotted_y_min"], 3),
            "file_y_max": round(xy[:, 1].max(), 3), "plotted_y_max": round(m["plotted_y_max"], 3),
            "y_tolerance": round(y_tol, 3),
            "file_x_min": round(xy[:, 0].min(), 3), "plotted_x_min": round(m["plotted_x_min"], 3),
            "hist_x_min": round(m["hist_x_min"], 3),
            "file_x_max": round(xy[:, 0].max(), 3), "plotted_x_max": round(m["plotted_x_max"], 3),
            "hist_x_max": round(m["hist_x_max"], 3),
            "x_tolerance": round(x_tol, 3),
            "file_hist_bins": len(hists[fid]),
        })
    with open("figure_comparison.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)

    # ---- committed replot: the file's values only, with the measured published extents ----
    os.makedirs("overlays", exist_ok=True)
    fig = plt.figure(figsize=(16, 12.5))
    gs = fig.add_gridspec(6, 4, height_ratios=[4, 1.1] * 3, hspace=0.45, wspace=0.22)
    for k, row in enumerate(table):
        fid = f"S{k + 1}"
        c = cal[fid]
        r, col = divmod(k, 4)
        ax = fig.add_subplot(gs[2 * r, col])
        xy = np.array(samples[fid])
        cv = curves[fid]
        ax.fill_between(cv[:, 0], cv[:, 2], cv[:, 3], color="#1f77b4", alpha=0.18, lw=0, label="C_curves 95% CI")
        ax.plot(cv[:, 0], cv[:, 1], color="#1f77b4", lw=1.4, ls="--", label="C_curves SHAP")
        ax.scatter(xy[:, 0], xy[:, 1], s=5, color="#d62728", alpha=0.55, lw=0,
                   label="C_samples (reproduced)")
        for v in (row["plotted_y_min"], row["plotted_y_max"]):
            ax.axhline(v, color="k", lw=0.9, ls=":")
        for v in (row["plotted_x_min"], row["plotted_x_max"]):
            ax.axvline(v, color="k", lw=0.9, ls=":")
        ylo = pt_to_y(c, ROW_BOTTOM[r])
        yhi = pt_to_y(c, ROW_TOP[r])
        ax.set_ylim(ylo, yhi)
        ax.set_xlim(-1.05, 1.05)
        ax.set_yticks([v for v, _ in c["ylabels"]])
        ax.grid(axis="y", color="0.85", lw=0.6)
        ax.set_title(f"{fid}: {row['reproduced_points']} of {row['file_points']} points reproduced", fontsize=9)
        if k == 0:
            ax.plot([], [], color="k", ls=":", lw=0.9, label="extent of the marks / bars measured on the published panel")
            handles, labels = ax.get_legend_handles_labels()
        hax = fig.add_subplot(gs[2 * r + 1, col])
        hb = hists[fid]
        hax.bar([b[0] for b in hb], [b[2] for b in hb], width=[b[1] - b[0] for b in hb], align="edge",
                color="#1f77b4", alpha=0.35, edgecolor="#1f77b4", lw=0.5)
        for v in (row["hist_x_min"], row["hist_x_max"]):
            hax.axvline(v, color="k", lw=0.9, ls=":")
        hax.set_xlim(-1.05, 1.05)
        hax.set_xticks([-1, 0, 1])
        hax.tick_params(labelsize=7)
        hax.set_yticks([])
        hax.set_title(f"C_histograms ({row['file_hist_bins']} bins); dotted: published bars' extent", fontsize=7)
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=9, frameon=False, bbox_to_anchor=(0.5, 0.06))
    fig.suptitle("Fig. 3c replotted from Fig3.xlsx (Source Data): red = sample values reproduced by "
                 "NumPy RandomState(42); blue = the file's curves and histograms;\n"
                 "dotted lines = extent of the marks and histogram bars measured on the published panel "
                 "(y from its tick labels; x from its '0' and '1' labels)", fontsize=10)
    fig.savefig("overlays/figure_3c_replot.png", dpi=80, bbox_inches="tight")
    plt.close(fig)

    # ---- local-only overlay on the published panel (CC BY-NC-ND: not committed) ----
    os.makedirs("sources/overlays_local", exist_ok=True)
    crop = fitz.Rect(58, 250, 542, 562)
    img = render(page, crop)
    fig, axs = plt.subplots(1, 2, figsize=(22, 7.5))
    for ax in axs:
        ax.imshow(img)
        ax.axis("off")
    ax = axs[1]
    for k in range(12):
        fid = f"S{k + 1}"
        c = cal[fid]
        xy = np.array(samples[fid])
        px = (x_to_pt(c, xy[:, 0]) - crop.x0) * SCALE
        py = (y_to_pt(c, xy[:, 1]) - crop.y0) * SCALE
        ax.scatter(px, py, s=2, color="#d62728", lw=0)
        cv = curves[fid]
        ax.plot((x_to_pt(c, cv[:, 0]) - crop.x0) * SCALE, (y_to_pt(c, cv[:, 1]) - crop.y0) * SCALE,
                color="#1f3fbf", lw=0.8)
    axs[0].set_title("Fig. 3c as published")
    axs[1].set_title("with Fig3.xlsx C_samples (red) and C_curves (blue) drawn on top")
    fig.savefig("sources/overlays_local/figure_3c_overlay.png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    for row in table:
        print(row)


if __name__ == "__main__":
    main()
