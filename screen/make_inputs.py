"""Write the CSV files that were fed to `rngdetect screen` (run from the repository root).

fig10_deformation.csv  the 300 Figure 10 values read from the PDF (Deformation values)
fig11_uplifting.csv    the 62 plotted markers of Figure 11 (Values of segment uplifting), read as the
                       centres of the 4.8 pt marker images of page 9 and calibrated on the y axis ticks
                       (60, 40, 20, 0, -20), in the left-to-right order of the markers
"""
import csv
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
page = fitz.open(str(ROOT / "sources" / "10.1155--2013--360705.pdf"))[8]

rows = list(csv.DictReader(open(ROOT / "The-Scientific-World-Journal-2013-PMC3654242-10.1155--2013--360705-tunnel-face-deformation.csv")))
with open(HERE / "fig10_deformation.csv", "w", newline="") as f:
    f.write("Deformation values\n")
    f.writelines(r["Deformation values"] + "\n" for r in rows)

# Figure 11 y-axis ticks: short horizontal strokes left of the axis, y > 200 pt
ticks = sorted(d["rect"].y0 + d["rect"].height / 2 for d in page.get_drawings()
               if d["rect"].y0 > 200 and 0.6 < d["rect"].width < 1.1 and d["rect"].height < 0.6 and d["rect"].x0 < 84)
assert len(ticks) == 5, ticks
b, a = np.polyfit(ticks, [60, 40, 20, 0, -20], 1)
mk = sorted(((i["bbox"][0] + i["bbox"][2]) / 2, (i["bbox"][1] + i["bbox"][3]) / 2) for i in page.get_image_info()
            if 4.7 < i["bbox"][2] - i["bbox"][0] < 4.9 and i["bbox"][1] > 200)
with open(HERE / "fig11_uplifting.csv", "w", newline="") as f:
    f.write("Uplifting values of segment\n")
    f.writelines(f"{a + b * y:.4f}\n" for x, y in mk)
print(len(rows), len(mk))
