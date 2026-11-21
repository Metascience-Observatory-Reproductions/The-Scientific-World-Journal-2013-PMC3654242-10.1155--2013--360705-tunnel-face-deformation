"""Read the 300 plotted points of Figure 10 (frontal soil deformation values) out of the article PDF.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as sources/10.1155--2013--360705.pdf
(open access, not redistributed with this repository). Writes

  axes.csv     the tick marks of the figure's two axes (PDF coordinate and printed label)
  <name>.csv   one row per plotted point of the line: PDF x and y (pt), and the values read off
               the two axes (Tunneling distance in m; Deformation values)

How it works: Figure 10 (page 9) is one vector path of 299 Bezier segments; the end points of the
segments are the data points (300). The two axes are calibrated from the tick marks (a short line
next to a numeric label): value = a + b * coordinate, fitted by least squares over the ticks.
Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
DOI = "10.1155--2013--360705"
PDF = HERE / "sources" / f"{DOI}.pdf"
OUT = HERE / "The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv"
AXES = HERE / "axes.csv"
PAGE = 9                      # Figure 10 is on page 9, top panel (y < 140 pt)
PANEL_BOTTOM = 140.0


def number(text):
    return float(text.replace("−", "-"))


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    draws = [d for d in page.get_drawings() if d["rect"].y1 < PANEL_BOTTOM + 5 and d["rect"].y0 > 60]
    words = [w for w in page.get_text("words") if w[1] < PANEL_BOTTOM + 10 and re.fullmatch("[−-]?\\d+", w[4])]

    # the data path: the one stroked path with more than 100 Bezier segments
    paths = [d for d in draws if d["type"] == "s" and len(d["items"]) > 100]
    assert len(paths) == 1, len(paths)
    items = paths[0]["items"]
    assert all(it[0] == "c" for it in items)
    pts = [(items[0][1].x, items[0][1].y)] + [(it[4].x, it[4].y) for it in items]

    # tick marks: horizontal ticks left of the y axis, vertical ticks below the x axis
    yticks, xticks = [], []
    for d in draws:
        for it in d["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if abs(a.y - b.y) < 1e-3 and 0.5 < abs(a.x - b.x) < 1.5 and max(a.x, b.x) < 84:
                yticks.append(a.y)
            if abs(a.x - b.x) < 1e-3 and 0.5 < abs(a.y - b.y) < 1.5 and min(a.y, b.y) > 130:
                xticks.append(a.x)

    def label_for(c, axis):
        if axis == "y":
            w = [w for w in words if w[2] < 80 and abs((w[1] + w[3]) / 2 - c) < 1.5]
        else:
            w = [w for w in words if w[1] > 135 and abs((w[0] + w[2]) / 2 - c) < 3]
        return number(w[0][4]) if len(w) == 1 else None

    axes_rows, fit = [], {}
    for axis, ticks in (("y", yticks), ("x", xticks)):
        lab = [(c, label_for(c, axis)) for c in sorted(set(round(t, 3) for t in ticks))]
        lab = [(c, v) for c, v in lab if v is not None]
        c = np.array([t[0] for t in lab])
        v = np.array([t[1] for t in lab])
        b, a = np.polyfit(c, v, 1)
        fit[axis] = (a, b)
        print(f"{axis} axis: {len(lab)} labelled ticks, value = {a:.5f} + {b:.6f} * coordinate, "
              f"largest tick residual {np.abs(a + b * c - v).max():.4f}")
        for cc, vv in lab:
            axes_rows.append({"axis": axis, "tick_coordinate_pt": f"{cc:.3f}", "tick_label": f"{vv:g}"})

    rows = []
    for i, (x, y) in enumerate(pts, 1):
        rows.append({"point": i, "x_pt": f"{x:.3f}", "y_pt": f"{y:.3f}",
                     "Tunneling distance (m)": f"{fit['x'][0] + fit['x'][1] * x:.3f}",
                     "Deformation values": f"{fit['y'][0] + fit['y'][1] * y:.4f}"})
    for path, data in ((OUT, rows), (AXES, axes_rows)):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    print(f"wrote {OUT.name}: {len(rows)} points; wrote {AXES.name}: {len(axes_rows)} ticks")


if __name__ == "__main__":
    main()
