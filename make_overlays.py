"""Overlay the generated values on Figure 10 of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every plotted point that replay.py reproduces,
  - a black + at the generated value (mean + sd * z of randn('state',0)), at the point's own x position
    and the y position of the generated value (same axis calibration as extract_figure_points.py),
  - a grey ring around every extracted point that is not reproduced (none expected),
  - a label on each reproduced group: its draws and constants.
Also writes a close-up of points 1-30. Needs PyMuPDF, NumPy and matplotlib; run replay.py first (it writes
compare.csv) and save the article PDF as sources/10.1155--2013--360705.pdf.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from replay import POINTS, SEGMENTS, TOL  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1155--2013--360705.pdf"
OUT = HERE / "overlays"
ZOOM = 6  # pixels per pt
RED = "#d62728"


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    pts = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    cmp_ = list(csv.DictReader(open(HERE / "compare.csv")))
    x = np.array([float(r["x_pt"]) for r in pts])
    y = np.array([float(r["y_pt"]) for r in pts])
    val = np.array([float(r["Deformation values"]) for r in pts])
    gen = np.array([float(r["generated"]) for r in cmp_])
    diff = np.array([float(r["diff"]) for r in cmp_])
    ok = np.abs(diff) <= TOL
    # y position (pt) of a value: the same straight-line calibration as extract_figure_points.py
    ticks = list(csv.DictReader(open(HERE / "axes.csv")))
    t = [(float(r["tick_coordinate_pt"]), float(r["tick_label"])) for r in ticks if r["axis"] == "y"]
    b, a = np.polyfit([v for c, v in t], [c for c, v in t], 1)       # y_pt = a + b * value
    ygen = a + b * gen

    page = fitz.open(str(PDF))[8]
    crops = {"figure_10_overlay.png": (fitz.Rect(48, 58, 296, 162), "Figure 10", True),
             "figure_10_zoom_points_1-30.png": (fitz.Rect(80, 76, 103.2, 136), "Points 1-30", False)}
    for name, (clip, title, full) in crops.items():
        img = render(page, clip)
        w_in = 7.5 if full else 3.2
        h_in = w_in * clip.height / clip.width
        fig, axes = plt.subplots(1, 2, figsize=(2 * w_in + 0.3, h_in + 1.0), dpi=200)
        for ax in axes:
            ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
            ax.set_xlim(clip.x0, clip.x1)
            ax.set_ylim(clip.y1, clip.y0)
            ax.axis("off")
        sel = (x >= clip.x0) & (x <= clip.x1)
        ring = 14 if full else 55
        cross = 8 if full else 40
        axes[0].set_title(f"{title} as published", fontsize=9)
        if full:
            axes[1].set_title(f"Figure 10: {int(ok.sum())} of {len(ok)} points reproduced by MATLAB randn('state',0)", fontsize=9)
        else:
            axes[1].set_title(f"{title}: {int((ok & sel).sum())} of {int(sel.sum())} reproduced\nby MATLAB randn('state',0)", fontsize=7)
            axes[0].set_title(f"Figure 10, {title.lower()}, as published", fontsize=7)
        ax = axes[1]
        if (~ok & sel).any():
            ax.scatter(x[~ok & sel], y[~ok & sel], s=ring, facecolors="none", edgecolors="0.55", linewidths=0.5)
        ax.scatter(x[ok & sel], y[ok & sel], s=ring, facecolors="none", edgecolors=RED, linewidths=0.5)
        ax.scatter(x[ok & sel], ygen[ok & sel], s=cross, marker="+", color="black", linewidths=0.45)
        labels = []
        for a_, b_, m, s in SEGMENTS:
            xs = x[a_ - 1:b_]
            lab = f"draws {3000 + a_ - 1}-{3000 + b_ - 1}\n{m:+d} + {s} z".replace("+-", "-").replace("+ -", "- ")
            lab = lab.replace(f"{m:+d} +", f"{m} +")
            labels.append((xs.mean(), lab))
        for k, (xm, lab) in enumerate(labels):
            if not (clip.x0 < xm < clip.x1):
                continue
            ytxt = clip.y1 - 4 if not full else clip.y0 + (3.0 if k % 2 == 0 else 12.0)
            ax.annotate(lab, (xm, ytxt), ha="center", va="bottom" if not full else "top",
                        fontsize=3.6 if full else 4.5, color=RED,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.3, alpha=0.9),
                        annotation_clip=False)
        handles = [Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published point, reproduced"),
                   Line2D([], [], ls="", marker="+", color="black", label="generated value (mean + sd z)"),
                   Line2D([], [], ls="", marker="o", mfc="none", mec="0.55", label="extracted point, not reproduced")]
        fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=7, frameon=False)
        fig.text(0.5, 0.005 + 0.06, f"largest |published - generated| in this crop: {np.abs(diff[sel]).max():.4f} axis units",
                 ha="center", fontsize=6.5, color="0.3")
        fig.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.2 if full else 0.15, wspace=0.03)
        fig.savefig(OUT / name)
        plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
