"""Regenerate the 300 plotted values of Figure 10 of Lu et al. (2013), The Scientific World Journal,
article 360705, and compare them point by point.

The stream is MATLAB's legacy normal generator `randn('state', 0)` (the MATLAB 5 generator, the
start-up default up to R2006b). It cannot be rebuilt from a short published recipe, so its first
3,300 draws are in `matlab_v5_randn_seed0_draws.txt`, one per line at full precision, exported from
MATLAB R2026b (`randn('state',0); randn(3300,1)`). `replay.m` regenerates them in MATLAB itself.
NumPy only; no other file is needed besides the points read from the PDF
(`The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv`).

Recipe (0-based stream positions; z[k] is the draw at position k). Point i (1-based, tunnelling
distance 2 * i m) is the draw at position 3000 + i - 1, as  mean + sd * z:

    points   1- 50 (  2- 100 m)  -15 + 15 * z     draws 3000-3049
    points  51- 65 (102- 130 m)  -10 + 10 * z     draws 3050-3064
    points  66-100 (132- 200 m)  -10 +  5 * z     draws 3065-3099
    points 101-200 (202- 400 m)   -7 +  5 * z     draws 3100-3199
    points 201-300 (402- 600 m)   -3 +  5 * z     draws 3200-3299

The published values are positions read off a vector figure, not printed digits, so the match is
to the figure's resolution: TOL = 0.02 axis units (0.016 pt, about 1/500 of the plotted range).
Writes compare.csv (published, generated = exact output before any rounding, diff = published -
generated). Exits non-zero unless every point is within TOL.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv"
TOL = 0.02
FIRST_DRAW = 3000

# (first point, last point, mean, sd), 1-based inclusive
SEGMENTS = [(1, 50, -15, 15), (51, 65, -10, 10), (66, 100, -10, 5), (101, 200, -7, 5), (201, 300, -3, 5)]


def main():
    z = np.loadtxt(HERE / "matlab_v5_randn_seed0_draws.txt")
    assert z.shape == (3300,)
    gen = np.empty(300)
    seg_of = np.empty(300, dtype=int)
    for k, (a, b, mean, sd) in enumerate(SEGMENTS):
        for i in range(a, b + 1):
            gen[i - 1] = mean + sd * z[FIRST_DRAW + i - 1]
            seg_of[i - 1] = k

    rows = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    assert len(rows) == 300
    out, ok, worst = [], 0, 0.0
    for r in rows:
        i = int(r["point"])
        pub, g = float(r["Deformation values"]), float(gen[i - 1])
        d = pub - g
        worst = max(worst, abs(d))
        ok += abs(d) <= TOL
        out.append({"point": i, "Tunneling distance (m)": 2 * i, "stream_position": FIRST_DRAW + i - 1,
                    "published": r["Deformation values"], "generated": repr(g),
                    "diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    for k, (a, b, mean, sd) in enumerate(SEGMENTS):
        sel = [abs(float(o["published"]) - float(o["generated"])) for o in out[a - 1:b]]
        print(f"points {a}-{b} ({mean:+d} + {sd} z, draws {FIRST_DRAW + a - 1}-{FIRST_DRAW + b - 1}): "
              f"{sum(s <= TOL for s in sel)} of {len(sel)} within {TOL}, largest {max(sel):.4f}")
    print(f"largest |published - generated| = {worst:.4f} axis units")
    print(f"\n{ok} of 300 Figure 10 deformation values within {TOL} of randn('state',0) draws 3000-3299")
    sys.exit(0 if ok == 300 else 1)


if __name__ == "__main__":
    main()
