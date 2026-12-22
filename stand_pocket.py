"""Monte konumdaki yuruyen aksamlardan (altay.ASM) palet/zemin temas alani: z=0..0.8 mm kesitlerinin birlesimi + 0.3 mm boşluk.
Cikti: stand_pocket.json (stand koordinatlari: x, tank bbox ortasina gore; mm)."""
import json, os, sys
import numpy as np
from manifold3d import Manifold, OpType, CrossSection, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import altay            # parcalari monte konumunda (mm) verir

DEPTH, GAP = 0.8, 0.3
g = altay.ASM["2_yuruyen_aksam_sol"] + altay.ASM["3_yuruyen_aksam_sag"]
bb = Manifold.batch_boolean(list(altay.ASM.values()), OpType.Add).bounding_box()
xmin, xmax = float(bb[0]), float(bb[3])
xc = (xmin + xmax) / 2
sec = CrossSection()
for z in np.linspace(0.01, DEPTH, 9):
    sec = sec + g.slice(float(z))
sec = sec.offset(GAP, JoinType.Round, 2, 24).simplify(0.04)
polys = [(p - [xc, 0]).round(3).tolist() for p in sec.to_polygons()]
json.dump({"xc": xc, "x_min": xmin - xc, "x_max": xmax - xc, "polys": polys, "depth": DEPTH, "gap": GAP},
          open(os.path.join(HERE, "stand_pocket.json"), "w"))
print("xc", xc, "x", xmin - xc, xmax - xc, "poly", [len(p) for p in polys], "area", sec.area())
