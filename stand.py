"""ALTAY maketi sergileme standi (1:72). Cikti: renksiz_STL/8_stand.stl, STEP/8_stand.step
X: tank ekseni (+X namlu), stand merkezi orijinde. Tank, stand_pocket.json'daki yuvalara oturur
(yuva tabani z = H - 0.8, tank z=0 buraya gelir).
Sira: python altay.py . ; python stand_pocket.py ; cad server start (kapaliysa) ; cad run stand.py ;
cad model export <id> STEP/8_stand.step ; cad model export <id> renksiz_STL/8_stand.stl --tolerance 0.005
(<id>: cad run'in yazdigi "id:"; --tolerance STEP ile birlikte verilemez)
cad run STL/STEP yazmaz, disa aktarma ayrica gerekir."""
import json, math, os
import build123d as bd
from cad import model

L, W, H = 170.0, 75.0, 12.0          # duz dikdortgen blok
FOOT = 0.4                           # fil ayagi pahi
EMB = 0.6                            # kabartma
# sag alt kosedeki "OTS" imzasi: dikdortgen cizgilerden kendi harfleri. Arial Black 2 mm'de
# S agzi 0.15 mm'ye kapaniyor, 0.4 mm nozul basamaz.
OTS_H, OTS_W, OTS_S = 2.0, 1.4, 0.4  # buyuk harf yuksekligi, harf eni, cizgi
OTS_GAP, OTS_EMB = 0.4, 0.4          # harf arasi, kabartma
OTS_RIGHT, OTS_BOTTOM = 2.5, 1.5     # blogun sag ve alt kenarindan
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = [r"C:\Windows\Fonts\ariblk.ttf", "/usr/share/fonts/truetype/msttcorefonts/Arial_Black.ttf",
         "/usr/share/fonts/truetype/msttcorefonts/ariblk.ttf", "/Library/Fonts/Arial Black.ttf",
         "/System/Library/Fonts/Supplemental/Arial Black.ttf", os.path.expanduser("~/Library/Fonts/Arial Black.ttf")]
FONT = next((f for f in FONTS if os.path.exists(f)), None)
if FONT is None:
    raise FileNotFoundError("Arial Black (ariblk.ttf) bulunamadi, aranan yollar: " + ", ".join(FONTS))
_pj = os.path.join(HERE, "stand_pocket.json")
_dep = [os.path.join(HERE, "renksiz_STL", f"{n}.stl") for n in ("2_yuruyen_aksam_sol", "3_yuruyen_aksam_sag", "6_kule", "7_top")]
if not os.path.exists(_pj):
    raise FileNotFoundError("stand_pocket.json yok, once python stand_pocket.py calistir")
if any(os.path.exists(f) and os.path.getmtime(_pj) < os.path.getmtime(f) for f in _dep):
    raise RuntimeError("stand_pocket.json parca STL dosyalarindan eski, once python stand_pocket.py calistir")
POCKET = json.load(open(_pj))


def body():
    foot = bd.extrude(bd.Rectangle(L - 2 * FOOT, W - 2 * FOOT), FOOT, taper=-45)
    blk = bd.Pos(0, 0, FOOT) * bd.Box(L, W, H - FOOT, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return foot + blk


def opening(face, r=0.2):
    """0.4 mm'den ince uclari yuvarlayip kalinlastirir."""
    return bd.offset(bd.offset(face, -r, kind=bd.Kind.ARC), r, kind=bd.Kind.ARC)


def star(cx, cy, r, rot_deg):
    pts = []
    for i in range(10):
        a = math.radians(rot_deg + 36 * i)
        rr = r if i % 2 == 0 else r * 0.382
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return bd.Polygon(*pts, align=None)


def emblem(R):
    """Resmi bayrak oranlari: dis R, ic 0.8R, ic merkez 0.25R sagda; yildiz sagda, ucu hilale bakar."""
    crescent = bd.Circle(R) - bd.Pos(0.25 * R, 0) * bd.Circle(0.8 * R)
    st = star(1.15 * R, 0, 0.5 * R, 180)
    return opening(crescent), opening(st)


def relief(flat, emb=EMB, z0=-0.2):
    return bd.extrude(flat, emb - z0).moved(bd.Location((0, 0, z0)))


def lettering():
    txt = bd.Text("ALTAY", 11.2, font_path=FONT, align=(bd.Align.MIN, bd.Align.CENTER))
    tb = txt.bounding_box()
    h = tb.max.Y - tb.min.Y
    cres, st = emblem(4.0)
    eb = (cres + st).bounding_box()
    gap = 5.0
    total = (eb.max.X - eb.min.X) + gap + (tb.max.X - tb.min.X)
    x0 = -total / 2
    flat = [bd.Pos(x0 - eb.min.X, 0, 0) * cres, bd.Pos(x0 - eb.min.X, 0, 0) * st,
            bd.Pos(x0 + (eb.max.X - eb.min.X) + gap - tb.min.X, -(tb.min.Y + tb.max.Y) / 2, 0) * txt]
    return flat, h


def signature():
    w, h, t = OTS_W, OTS_H, OTS_S
    m = (h - t) / 2
    glyphs = [  # (x0, y0, x1, y1)
        [(0, 0, w, t), (0, h - t, w, h), (0, 0, t, h), (w - t, 0, w, h)],                          # O
        [(0, h - t, w, h), ((w - t) / 2, 0, (w + t) / 2, h)],                                      # T
        [(0, 0, w, t), (0, m, w, m + t), (0, h - t, w, h), (0, m, t, h), (w - t, 0, w, m + t)],    # S
    ]
    x0 = L / 2 - OTS_RIGHT - 3 * w - 2 * OTS_GAP
    v0 = -H / 2 + OTS_BOTTOM
    flat = []
    for i, rects in enumerate(glyphs):
        face = None
        for a, b, c, d in rects:
            r = bd.Pos(x0 + i * (w + OTS_GAP) + a, v0 + b, 0) * bd.Rectangle(c - a, d - b, align=(bd.Align.MIN, bd.Align.MIN))
            face = r if face is None else face + r
        flat.append(face)
    return flat


def lettering_solid():
    flat, h = lettering()
    print('harf yuksekligi', round(h, 2))
    # on yuz: y=-W/2, dikey; x yatay, v yukari, n -Y
    plane = bd.Plane(origin=(0, -W / 2, H / 2), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    parts = [plane.location * relief(f) for f in flat]
    parts += [plane.location * relief(f, OTS_EMB) for f in signature()]
    return parts


def stand_shape():
    s = body()
    pk = None
    for poly in POCKET["polys"]:
        f = bd.Polygon(*[tuple(p) for p in poly], align=None)
        pk = f if pk is None else pk + f
    cut = bd.Pos(0, 0, H - POCKET["depth"]) * bd.extrude(pk, POCKET["depth"] + 1)
    s = s - cut
    for p in lettering_solid():
        s = s + p
    s = s.clean() if hasattr(s, "clean") else s
    s.label = "stand"
    s.color = "#3a3d40"
    json.dump({"H": H, "W": W}, open(os.path.join(HERE, "stand_olcu.json"), "w"))
    return s


@model
def stand():
    return stand_shape()


if __name__ == "__main__":
    stand()
