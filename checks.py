"""Supporting observations for the Figure 10 reproduction. Needs NumPy (and PyMuPDF for item 6, which
reads sources/10.1155--2013--360705.pdf when present). Run replay.py first only for compare.csv; this
script reads the points CSV and the draws file."""
import csv
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv"
PDF = HERE / "sources" / "10.1155--2013--360705.pdf"
TOL = 0.02
SEGMENTS = [(1, 50, -15, 15), (51, 65, -10, 10), (66, 100, -10, 5), (101, 200, -7, 5), (201, 300, -3, 5)]

z = np.loadtxt(HERE / "matlab_v5_randn_seed0_draws.txt")
rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
pub = np.array([float(r["Deformation values"]) for r in rows])
ypt = np.array([float(r["y_pt"]) for r in rows])
xm = np.array([float(r["Tunneling distance (m)"]) for r in rows])
zz = z[3000:3300]
mean = np.concatenate([np.full(b - a + 1, m, float) for a, b, m, s in SEGMENTS])
sd = np.concatenate([np.full(b - a + 1, s, float) for a, b, m, s in SEGMENTS])
gen = mean + sd * zz

print("1. Reading the PDF")
ax = list(csv.DictReader(open(HERE / "axes.csv")))
for axis in "xy":
    t = [(float(r["tick_coordinate_pt"]), float(r["tick_label"])) for r in ax if r["axis"] == axis]
    b, a = np.polyfit([c for c, v in t], [v for c, v in t], 1)
    print(f"   {axis} axis: {len(t)} ticks, largest residual of the straight-line calibration "
          f"{max(abs(a + b * c - v) for c, v in t):.4f} axis units")
print(f"   300 points; distance between neighbouring points {np.diff(xm).min():.3f} to {np.diff(xm).max():.3f} m "
      f"(2 m expected); first and last point at {xm[0]:.2f} and {xm[-1]:.2f} m")

print("2. Unconstrained fit of each segment: published = a + b * z (z = draws 3000-3299 of randn('state',0))")
for a_, b_, m, s in SEGMENTS:
    sl = slice(a_ - 1, b_)
    A = np.vstack([np.ones(b_ - a_ + 1), zz[sl]]).T
    (c0, c1), *_ = np.linalg.lstsq(A, pub[sl], rcond=None)
    print(f"   points {a_}-{b_}: a = {c0:.3f}, b = {c1:.3f}   (recipe {m:+d} + {s} z), "
          f"largest residual {np.abs(pub[sl] - A @ [c0, c1]).max():.4f}")

print("3. Same recipe applied to every other start position of the 3,300 exported draws")
counts = []
for k in range(0, 3300 - 300 + 1):
    g = mean + sd * z[k:k + 300]
    counts.append(int((np.abs(pub - g) <= TOL).sum()))
counts = np.array(counts)
print(f"   start position 3000: {counts[3000]} of 300 points within {TOL}; the most at any of the other "
      f"{len(counts) - 1} start positions (0-2999): {np.delete(counts, 3000).max()}")

print("4. Rounding of the generated values (largest distance of a point from the model, in PDF pt, after refitting the axis)")
for dec in (3, 2, 1, 0):
    g = np.round(gen, dec)
    B, A = np.polyfit(g, ypt, 1)
    print(f"   generated values rounded to {dec} decimals: largest residual {np.abs(ypt - (A + B * g)).max():.4f} pt")
print("   (unrounded: see item 5, 0.0018 pt; rounding to 2 decimals or fewer leaves a larger residual than the PDF's 3-decimal storage explains)")

print("5. Position of the points against the model, free axis calibration")
B, A = np.polyfit(gen, ypt, 1)
r = ypt - (A + B * gen)
print(f"   y_pt = {A:.4f} + {B:.5f} * generated; largest residual {np.abs(r).max():.4f} pt "
      f"(PDF coordinates are stored with 3 decimals)")

print("6. Markers")
if PDF.exists():
    import fitz
    page = fitz.open(str(PDF))[8]
    mk = [d for d in page.get_drawings() if d["type"] == "fs" and d["rect"].width < 1 and 60 < d["rect"].y0 < 140]
    cy = np.array([(d["rect"].y0 + d["rect"].y1) / 2 for d in mk])
    print(f"   {len(mk)} small filled markers are drawn, one on each of the first {len(mk)} vertices of the line; "
          f"largest distance between a marker centre and its vertex's y: {np.abs(cy - ypt[:len(mk)]).max():.4f} pt; "
          f"the other {300 - len(mk)} vertices have no marker")
else:
    print("   (skipped: sources/10.1155--2013--360705.pdf not present)")

print("7. The text of Section 6.3 against the plotted values")
first = pub[xm <= 101]
rest = pub[xm > 101]
print(f"   points up to 100 m: range {first.min():.1f} to {first.max():.1f}; text: 'between -30 mm and 10 mm'; "
      f"{int(((first >= -30) & (first <= 10)).sum())} of {len(first)} points lie inside it")
print(f"   points beyond 100 m: range {rest.min():.1f} to {rest.max():.1f}; text: 'around -20 mm to 10 mm'; "
      f"{int(((rest >= -20) & (rest <= 10)).sum())} of {len(rest)} lie inside it, "
      f"{int(((rest >= -10) & (rest <= 5)).sum())} lie in 'most of them ... -10 mm to 5 mm'")

print("8. Figure 11 (Values of segment uplifting)")
u = np.loadtxt(HERE / "screen" / "fig11_uplifting.csv", skiprows=1)
best = (0, None)
for st in range(0, 53, 4):
    blk = u[st:st + 10]
    blk = (blk - blk.mean()) / blk.std()
    for rec in ("randn",):
        for k in range(0, 3300 - 9):
            w = z[k:k + 10]
            c = abs(np.dot(blk, (w - w.mean()) / w.std())) / 10
            if c > best[0]:
                best = (c, (st, k))
print(f"   {len(u)} markers; best |r| between 10 consecutive markers and 10 consecutive randn('state',0) draws "
      f"(blocks starting at every 4th marker, every start position 0-3290): {best[0]:.3f} (a reproduced block gives 1.000)")
print("   the independent rngdetect screen of the 62 values (screen/out_fig11) reports no hit; the same screen of the "
      "300 Figure 10 values (screen/out_fig10) reports the 5 blocks of the recipe")
