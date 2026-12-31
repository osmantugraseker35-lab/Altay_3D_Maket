"""ALTAY ana muharebe tanki - 1:72 basilabilir maket.
Olculer: govde 7.3 m, genislik 3.9 m, yukseklik 2.6 m (Wikipedia); oranlar BMC'nin yandan
urun fotografindan (1 piksel ~ 0.0126 m). Model gercek metre ile kurulur, sonda 1:72 (mm) olceklenir.
X: govde arkasindan one (+X = on), Y: sol (+Y), Z: yukari.
Yedi parca, hepsi destek olmadan kendi yuzunde basilir ve pim + yapistiriciyla birlesir:
1_govde, 2/3 yuruyen aksam sol/sag, 4/5 yan etek sol/sag, 6_kule, 7_top.
Kule, govdedeki kule yataginin ustundeki pime takilir ve doner.
"""
import struct, os, sys, json
import numpy as np
from manifold3d import Manifold, CrossSection, OpType, JoinType

S = 1000.0 / 72.0   # m -> mm (1:72)
SEG = 40
MM = 1 / S          # modelde 1 mm, metre cinsinden

# ------------------------------------------------------------ yardimcilar
def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    return Manifold.cube((hi - lo).tolist()).translate(lo.tolist())

def hull(*p):
    return Manifold.batch_hull(list(p))

def rot_mat(ax, deg):
    a = np.radians(deg); x, y, z = ax; c, s = np.cos(a), np.sin(a); C = 1 - c
    R = np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s],
                  [y*x*C + z*s, c + y*y*C, y*z*C - x*s],
                  [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
    return np.hstack([R, np.zeros((3, 1))]).tolist()

def cyl(p0, p1, r0, r1=None, seg=SEG):
    """p0'dan p1'e silindir/koni."""
    r1 = r0 if r1 is None else r1
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); d /= L
    m = Manifold.cylinder(L, r0, r1, seg)
    ax = np.cross([0, 0, 1], d)
    if np.linalg.norm(ax) < 1e-9:
        if d[2] < 0: m = m.rotate([180, 0, 0])
    else:
        ax /= np.linalg.norm(ax)
        m = m.transform(rot_mat(ax, np.degrees(np.arccos(np.clip(d[2], -1, 1)))))
    return m.translate(p0.tolist())

def ycyl(x, z, y0, y1, r, seg=SEG):
    """Y ekseni boyunca silindir (tekerlekler)."""
    return cyl([x, y0, z], [x, y1, z], r, r, seg)

def cs(pts):
    pts = [list(map(float, p)) for p in pts]
    c = CrossSection([pts])
    if c.area() <= 0:
        c = CrossSection([pts[::-1]])
    return c

def prism_xz(pts, y0, y1):
    """XZ (yandan gorunus) poligonunu y0..y1 arasinda kalinlastir."""
    return cs(pts).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

def prism_xy(pts, z0, z1):
    """XY (ustten gorunus) poligonunu z0..z1 arasinda kalinlastir."""
    return cs(pts).extrude(z1 - z0).translate([0, 0, z0])

def mirror_y(m):
    return m.mirror([0, 1, 0])

def both(m):
    """+Y tarafinda kurulan parcayi -Y'ye aynala, ikisini birlestir."""
    return m + mirror_y(m)

def merge(m):
    """Ust uste binen ama ayri kalan kabuklari birlestir, hacimsiz kirintilari at."""
    for _ in range(4):
        p = m.decompose()
        if len(p) <= 1:
            break
        m2 = Manifold.batch_boolean(p, OpType.Add)
        if len(m2.decompose()) == len(p):
            break
        m = m2
    p = m.decompose()
    if len(p) > 1:
        m = Manifold.batch_boolean([q for q in p if q.volume() > 1e-6], OpType.Add)
    return m

# yuzey detayi: cizgi >= 0.45 mm, derinlik 0.28 mm, kabartma 0.42 mm, civata O0.5 mm
GD, KH, BR, LW = 0.02, 0.03, 0.018, 0.032

def kabuk(m, v, h):
    """m'in v yonune bakan yuzlerinde h kalinliginda dis deri (yuzeye oturan kabartma icin)."""
    return m.translate([v[0] * h, v[1] * h, v[2] * h]) - m

def oyuk(m, v, h=GD):
    """ayni yonde ic deri (cizgi/girinti icin)."""
    return m - m.translate([-v[0] * h, -v[1] * h, -v[2] * h])

def nokta(p, eksen, boy=(-0.25, 0.25), r=BR, seg=10):
    """p'den eksen boyunca ayak izi silindiri (civata)."""
    p, e = np.array(p, float), np.array(eksen, float)
    return cyl(p + e * boy[0], p + e * boy[1], r, r, seg)

def topla(l):
    return Manifold.batch_boolean(l, OpType.Add)

def cerceve(x0, x1, y0, y1, z0, z1, w=LW):
    return box([x0, y0, z0], [x1, y1, z1]) - box([x0 + w, y0 + w, z0 - 1], [x1 - w, y1 - w, z1 + 1])

# ------------------------------------------------------------ YURUYEN AKSAM (+Y tarafi)
TYC = 1.29                        # palet merkez y (referans)
TY1 = TYC + 0.35                  # palet dis yuzu
Y_IN = 1.10                       # govde yan duvari = yuruyen aksam levhasinin ic yuzu
TT = 0.10                         # palet kalinligi
WR = 0.315                        # yol tekerlegi yaricapi (lastik dahil, O0.63 m)
WZ = TT + WR - 0.005              # tekerlek merkezi: paletin alt koluna hafif gomulu
WHEELS = [1.45, 2.20, 2.95, 3.70, 4.45, 5.20, 5.95]          # 7 yol tekerlegi, aralik 0.75 m
SPR = (0.75, 0.68, 0.325)         # arka zincir dislisi (x, z, r) - tahrik arkada
IDL = (6.65, 0.68, 0.29)          # on avare teker

def circle_xz(x, z, r, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [[x + r * np.cos(t), z + r * np.sin(t)] for t in a]

def loop_cs(extra):
    pts = []
    for x in WHEELS:
        pts += circle_xz(x, WZ, WR - 0.005 + extra)
    pts += circle_xz(SPR[0], SPR[1], SPR[2] + extra)
    pts += circle_xz(IDL[0], IDL[1], IDL[2] + extra)
    return CrossSection([pts]).hull()

def cs_prism_xz(c, y0, y1):
    return c.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

def prism_yz(pts, x0, x1):
    """YZ (arkadan gorunus) poligonunu x0..x1 arasinda kalinlastir."""
    return cs(pts).extrude(x1 - x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])

# palet: dis hull - ic hull = halka
track = cs_prism_xz(loop_cs(TT) - loop_cs(0.0), Y_IN, TY1)
# palet pabuclari: dis yuzeyde enine oluklar (stand yuvasinin icinde kalir)
pad = Manifold()
for x in np.arange(0.48, 7.10, 0.16):
    pad += box([x, Y_IN - 0.1, -0.1], [x + LW, TY1 + 0.1, 1.4])
track = track - (pad ^ cs_prism_xz(loop_cs(TT + 0.01) - loop_cs(TT - GD), Y_IN - 0.1, TY1 + 0.1))
# palet baklalari: dis yan yuzde dikey oluklar (adim 0.16 m, 0.035 genis, 0.03 derin)
links = Manifold()
for x in np.arange(0.40, 7.10, 0.16):
    links += box([x, TY1 - 0.04, -0.01], [x + 0.045, TY1 + 0.01, 1.20])
track = track - (links ^ cs_prism_xz(loop_cs(TT + 0.01) - loop_cs(0.02), TY1 - 0.04, TY1 + 0.02))

# yol tekerlekleri: yesil jant + iki lastik bandaj (cift teker, toplam 0.40 m)
WY0, WY1 = TYC - 0.20, TYC + 0.20
rims = Manifold(); tires = Manifold()
RIM = 0.255
for x in WHEELS:
    rims += ycyl(x, WZ, WY0, WY1 - 0.03, RIM)
    rims += ycyl(x, WZ, TYC - 0.04, TYC + 0.04, RIM + 0.02)       # iki bandaj arasi
    rims += ycyl(x, WZ, WY1 - 0.03, WY1 + 0.03, 0.11, 24)          # gobek kapagi
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):         # 7 civata
        rims += ycyl(x + 0.17 * np.cos(a), WZ + 0.17 * np.sin(a), WY1 - 0.03, WY1 + 0.02, 0.03, 10)
    for a0, a1 in ((WY0, TYC - 0.02), (TYC + 0.02, WY1)):
        tires += ycyl(x, WZ, a0, a1, WR) - ycyl(x, WZ, a0 - 0.01, a1 + 0.01, RIM - 0.003)

# jant yuzunde halka oluk, basamakli gobek ve gobek civatalari
for x in WHEELS:
    rims -= ycyl(x, WZ, WY1 - 0.05, WY1 - 0.02, 0.237) - ycyl(x, WZ, WY1 - 0.06, WY1 - 0.01, 0.204)
    rims += ycyl(x, WZ, WY1, WY1 + 0.065, 0.045, 16)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        rims += ycyl(x + 0.078 * np.cos(a), WZ + 0.078 * np.sin(a), WY1 + 0.02, WY1 + 0.058, BR, 8)

# zincir dislisi: 12 disli iki disk + gobek, agirlik azaltma delikleri
def gear_xz(x, z, r_out, r_in, n):
    pts = []
    for i in range(n * 2):
        a = np.pi * i / n
        r = r_out if i % 2 == 0 else r_in
        for da in (-0.12, 0.12):
            pts.append([x + r * np.cos(a + da / (2 if r == r_out else 1)), z + r * np.sin(a + da / (2 if r == r_out else 1))])
    return pts
sprocket = Manifold()
for y0, y1 in ((TYC - 0.26, TYC - 0.10), (TYC + 0.10, TYC + 0.26)):
    sprocket += prism_xz(gear_xz(SPR[0], SPR[1], SPR[2] + 0.03, SPR[2] - 0.04, 12), y0, y1)
sprocket += ycyl(SPR[0], SPR[1], TYC - 0.31, TYC + 0.31, 0.16, 24) + ycyl(SPR[0], SPR[1], TYC + 0.30, TYC + 0.34, 0.10, 6)
for a in np.linspace(0, 2 * np.pi, 6, endpoint=False) + 0.26:
    sprocket -= ycyl(SPR[0] + 0.22 * np.cos(a), SPR[1] + 0.22 * np.sin(a), TYC - 0.28, TYC + 0.28, 0.045, 12)
# iki disk arasi 45 derece konik (deliklerden sonra, ada kalmasin): dis disk baskida havada kalmaz
sprocket += cyl([SPR[0], TYC - 0.02, SPR[1]], [SPR[0], TYC + 0.105, SPR[1]], 0.16, SPR[2] - 0.04)
# avare teker
idler = ycyl(IDL[0], IDL[1], TYC - 0.25, TYC + 0.25, IDL[2] + 0.004) - ycyl(IDL[0], IDL[1], TYC + 0.21, TYC + 0.26, IDL[2] - 0.06)
idler += ycyl(IDL[0], IDL[1], TYC - 0.31, TYC + 0.31, 0.10, 24)

for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):         # dislide ve avarede gobek civatalari
    sprocket += ycyl(SPR[0] + 0.125 * np.cos(a), SPR[1] + 0.125 * np.sin(a), TYC + 0.28, TYC + 0.34, BR, 8)
    idler -= ycyl(IDL[0] + 0.165 * np.cos(a), IDL[1] + 0.165 * np.sin(a), TYC + 0.17, TYC + 0.30, 0.028, 10)
    idler += ycyl(IDL[0] + 0.07 * np.cos(a), IDL[1] + 0.07 * np.sin(a), TYC + 0.30, TYC + 0.34, BR, 8)

# her sey govde duvarindan (Y_IN) disarida kalir
CLIP = box([-2, Y_IN, -1], [9, 3, 4])
rims, tires, sprocket, idler = rims ^ CLIP, tires ^ CLIP, sprocket ^ CLIP, idler ^ CLIP

# gizli ic levha (palet halkasinin dis hatti) + paletin ust kolunu tasiyan 3 donus rulosu
RR = 0.145                         # pim deligi cevresinde >= 0.9 mm et
ROLL_Z = WZ + WR - 0.005 - RR + 0.01
PLATE_T = 0.06                     # ic levha 0.83 mm
ROLL_X = (1.825, 3.325, 5.575)     # tekerlekler arasi bosluk ortalari, on-arka simetrik degil
plate = cs_prism_xz(loop_cs(TT), Y_IN, Y_IN + PLATE_T)
for x in WHEELS:                   # suspansiyon kollari (tekerlegin arkasinda, levhaya kaynasik)
    ya, yb = Y_IN + PLATE_T - 0.01, Y_IN + 0.19
    plate += hull(ycyl(x + 0.33, WZ + 0.14, ya, yb, 0.075, 20), ycyl(x, WZ, ya, yb + 0.02, 0.10, 24))
    plate += ycyl(x + 0.33, WZ + 0.14, ya, yb + 0.03, 0.045, 16)
# pim/delik olculeri (Ø2.0 pim, Ø2.2 delik, delik 0.4 mm derin)
SP_R, SP_H = 1.0 * MM, 3.0 * MM
SH_R, SH_D = 1.1 * MM, 3.4 * MM
# yuruyen aksamda yalniz arka ve on rulo: (x, z, pim r, delik r). Arka pim ince (O1.6/1.8) ve 1.5 mm
# yukarida, on pim kalin (O2.4/2.6): aksam bas asagi, ters ya da karsi tarafa takilamaz
GEAR_PINS = ((ROLL_X[0], ROLL_Z + 1.5 * MM, 0.8 * MM, 0.9 * MM), (ROLL_X[2], ROLL_Z, 1.2 * MM, 1.3 * MM))
rollers = Manifold()
for x in ROLL_X:
    rollers += ycyl(x, ROLL_Z, Y_IN, Y_IN + SH_D + 1.0 * MM, RR, 32)
gear_holes = Manifold()
for x, z, _, r in GEAR_PINS:
    ya, yb = Y_IN, Y_IN + SH_D + 1.0 * MM
    rollers += hull(ycyl(x, ROLL_Z, ya, yb, RR, 32), ycyl(x, z, ya, yb, r + 0.7 * MM, 32))   # kaydirilan delige cidar
    gear_holes += ycyl(x, z, Y_IN - 0.01, Y_IN + SH_D, r, 32)

# ------------------------------------------------------------ GOVDE
DECK = 1.50
GL0, GL1 = 5.20, 7.11             # ust glasis: DECK'ten (GL1, 1.25)'e
HULL_XZ = [[0.08, DECK], [0.0, 0.95], [0.50, 0.45], [6.75, 0.45], [6.90, 0.60], [7.20, 0.95],
           [7.25, 1.02], [GL1, 1.25], [GL0, DECK]]

def deckz(x):
    return DECK - max(0.0, x - GL0) * (DECK - 1.25) / (GL1 - GL0)

HULL_PLAN = [[-1, -1.65], [6.85, -1.65], [7.30, -1.25], [7.30, 1.25], [6.85, 1.65], [-1, 1.65]]
HULL_FULL = prism_xz(HULL_XZ, -1.65, 1.65) ^ prism_xy(HULL_PLAN, -1, 3)
hull_lo = HULL_FULL ^ box([-2, -Y_IN, -1], [9, Y_IN, 4])         # govde govdesi +-1.10 m, yanlar yuruyen aksam ve etek parcalari
HZ0 = 0.45                                                       # govde karni = baski tablasi

# yan etekler: arka yari kafes (cepli panel), on yari 9 panelli ERA modulu
SK0, SK1 = 1.672, 1.92              # SK0: paletin dis yuzunden (TY1) 0.44 mm bosluk
SKT = 1.44
SKB = 0.82                        # etek alt kenari: tekerlek ustunun hemen uzerinde, 7 teker acik
SKIRT_XZ = [[-0.18, SKB], [6.82, SKB], [7.30, 1.03], [GL1, 1.25], [GL0, SKT], [-0.18, SKT]]
skirt = prism_xz(SKIRT_XZ, SK0, SK1) - prism_yz([[1.77, SKB - 0.01], [2.0, SKB - 0.01], [2.0, SKB + 0.22]], -1, 9)
def sk_top(x):
    return SKT - max(0.0, x - GL0) * (SKT - 1.25) / (GL1 - GL0)
CAGE_X1 = 3.13
RELIEF = 0.06                     # slat kabartmasi (0.8 mm)
skirt -= box([-0.3, SK1 - RELIEF, 0.0], [CAGE_X1, SK1 + 0.1, 2.0])
# arka yari: dolu panel uzerinde ince dikey slatlar, ust ve alt rayla kaynasik
for x in np.arange(-0.14, CAGE_X1 - 0.06, 0.12):
    skirt += box([x, SK1 - RELIEF - 0.01, SKB + 0.04], [x + 0.05, SK1, SKT - 0.04])
for z0 in (SKB + 0.04, (SKB + SKT) / 2 - 0.025, SKT - 0.09):
    skirt += box([-0.14, SK1 - RELIEF - 0.01, z0], [CAGE_X1 - 0.06, SK1, z0 + 0.05])
# ERA panelleri: 6 dar + 2 genis + ok basi burun, ek oluklari
ERA_X = [CAGE_X1, 3.42, 3.71, 4.00, 4.29, 4.57, 4.85, 5.79, 6.74, 7.30]
for xs in ERA_X[:-1]:
    skirt -= box([xs - 0.015, SK1 - 0.03, 0.50], [xs + 0.015, SK1 + 0.1, 1.50])
skirt -= box([CAGE_X1, SK1 - 0.03, 1.135], [6.74, SK1 + 0.1, 1.165])
for x0, x1 in zip(ERA_X[:-1], ERA_X[1:]):
    cx = (x0 + x1) / 2
    xs_ = [cx] if x1 - x0 < 0.4 else ([x0 + 0.14, x1 - 0.14] if x1 < 7.0 else [x0 + 0.20])
    for bx in xs_:
        for bz in ((1.02, 1.29) if x1 < 7.0 else (1.06,)):
            if bz + 0.06 < sk_top(bx):
                skirt -= ycyl(bx, bz, SK1 - 0.025, SK1 + 0.03, 0.03, 10)   # civata: basida duz kalsin diye girinti

hull_det = Manifold()
hcuts = Manifold()
# kule yatagi bileziği (kule bunun ustunde doner)
TUR_X = 3.50
RING_TOP = 1.573                  # kule tabani 1.575: monte goruntude arada isik kalmasin
hull_det += cyl([TUR_X, 0, DECK - 0.02], [TUR_X, 0, RING_TOP], 1.05, 1.05, 72)
# izgara arasinda iki ince cita: yandan bakinca kule altindan arka plan gorunmesin (tepesi yatakla ayni, kule rahat doner)
for sy in (1, -1):
    hull_det += box([0.72, sy * 0.04, deckz(5.70) - 0.02], [5.70, sy * 0.078, RING_TOP])
# pim: kule bunun uzerine takilir (O4 mm, 3 mm)
PIN_R, PIN_H = 2.0 * MM, 3.0 * MM
hull_det += cyl([TUR_X, 0, RING_TOP - 0.01], [TUR_X, 0, RING_TOP + PIN_H], PIN_R, PIN_R, 32)
# surucu kapagi ve 3 periskop penceresi (on guverte ortasi); tepe 1.558: kule tabaninin 0.2 mm+ altinda
HX = 6.15
hull_det += cyl([HX, 0.0, deckz(HX) - 0.10], [HX, 0.0, 1.505], 0.29, 0.27, 40)
hull_det += cyl([HX, 0.0, 1.50], [HX, 0.0, 1.528], 0.20, 0.19, 40)
hull_det += box([HX - 0.07, -0.03, 1.52], [HX + 0.07, 0.03, 1.558])
hull_det += hull(box([HX + 0.18, -0.40, deckz(HX + 0.2) - 0.10], [HX + 0.30, 0.40, 1.52]),
                 box([HX + 0.18, -0.36, deckz(HX + 0.2) - 0.10], [HX + 0.38, 0.36, 1.46]))
for dy in (-0.26, 0.0, 0.26):
    hcuts += box([HX + 0.31, dy - 0.08, 1.37], [HX + 0.40, dy + 0.08, 1.45])
# on alt plaka: iki cekme kulagi (alti 45 derece, desteksiz), orta kucuk lamba
for sy in (1, -1):
    ear = prism_xz([[6.84, 0.59], [6.90, 0.59], [7.17, 0.865], [7.17, 0.90], [7.12, 0.93], [6.95, 0.75]], sy * 0.85 - 0.03, sy * 0.85 + 0.03)
    hull_det += ear - ycyl(7.085, 0.86, sy * 0.85 - 0.04, sy * 0.85 + 0.04, 0.03, 16)
hull_det += box([6.92, -0.10, 1.23], [7.04, 0.10, deckz(7.0) + 0.04])
hcuts += box([7.02, -0.07, 1.25], [7.06, 0.07, 1.285])
# farlar + lens oyuklari + koruma kafesi (ust glasis dis koseleri)
for sy in (1, -1):
    yc = sy * 0.95
    hull_det += box([6.55, yc - 0.09, 1.24], [6.85, yc + 0.09, 1.42])
    hcuts += box([6.82, yc - 0.06, 1.30], [6.86, yc + 0.06, 1.37])
    for dy in (-0.065, 0.065):                                   # cubuk O0.9 mm: 0.4 ucla basilir
        hull_det += cyl([6.91, yc + dy, 1.26], [6.91, yc + dy, 1.44], 0.034, 0.034, 12)
    hull_det += box([6.876, yc - 0.10, 1.40], [6.944, yc + 0.10, 1.46])
# camurluk panel cizgileri (guverte ustu, palet ustu)
for x in (0.80, 1.55, 2.30, 3.05, 3.80, 4.55):
    for sy in (1, -1):
        hcuts += box([x, min(sy * 1.02, sy * 1.55), DECK - 0.03], [x + 0.03, max(sy * 1.02, sy * 1.55), DECK + 0.05])
# arka plaka: panjurlu motor izgarasi (8 yuva)
for z in np.arange(0.98, 1.47, 0.065):
    hcuts += box([-0.2, -1.0, z], [0.08 * (z + 0.0175 - 0.95) / (DECK - 0.95) + 0.04, 1.0, z + 0.035])
# arka plaka: 45 derece alt plakada kanca plakasi + halka, iki kablo kelepcesi
def rear_plate(z0, z1, y0, y1, off=0.03):
    n = np.array([-1.0, -1.0]) / np.sqrt(2)
    a, b = np.array([0.95 - z1, z1]), np.array([0.95 - z0, z0])
    up = np.array([-1.0, 1.0]) / np.sqrt(2)         # alt uc pahli: havada baslamaz
    return prism_xz([a - n * 0.01, b - n * 0.01, b + n * off + up * 0.07, a + n * off], y0, y1)
hull_det += rear_plate(0.58, 0.82, -0.20, 0.20)
ear = prism_xz([[0.42, 0.53], [0.16, 0.75], [0.16, 0.80], [0.20, 0.80], [0.30, 0.70]], -0.03, 0.03)
hull_det += ear - ycyl(0.21, 0.74, -0.04, 0.04, 0.025, 16)
for sy in (1, -1):
    hull_det += rear_plate(0.60, 0.72, sy * 0.80 - 0.06, sy * 0.80 + 0.06)
# arka kose kutulari + stop lambasi oyuklari
side_det = box([0.0, Y_IN, 1.30], [0.45, SK1, 1.72]) + box([-0.04, 1.42, 1.52], [0.01, 1.78, 1.68])   # etek parcasina gider
hcuts += both(box([-0.05, 1.47, 1.57], [-0.015, 1.73, 1.63]))
# egzoz (sol arka, plaka uzerinde halka + oyuk)
EXY, EXZ = 1.38, 1.12
side_det += cyl([-0.035, EXY, EXZ], [0.06, EXY, EXZ], 0.125, 0.125, 32)
hcuts += cyl([-0.05, EXY, EXZ], [0.04, EXY, EXZ], 0.08, 0.08, 32)
# motor guvertesi izgaralari (arka guverte): iki panel, enine oluklar
grille = Manifold()
for x in np.arange(0.30, 2.35, 0.11):
    grille += box([x, -0.95, DECK - 0.03], [x + 0.05, -0.08, DECK + 0.01])
    grille += box([x, 0.08, DECK - 0.03], [x + 0.05, 0.95, DECK + 0.01])

# motor guvertesi cerceveleri, yakit kapaklari, cekme halatlari, mapalar, siper
for sy in (1, -1):
    y0, y1 = sorted((sy * 0.05, sy * 0.98))
    hull_det += cerceve(0.27, 2.38, y0, y1, DECK - 0.02, DECK + KH)
    hull_det += cyl([2.55, sy * 0.78, DECK - 0.02], [2.55, sy * 0.78, DECK + KH], 0.085, 0.085, 24)
    hull_det += cyl([2.55, sy * 0.78, DECK - 0.02], [2.55, sy * 0.78, DECK + 0.05], 0.04, 0.04, 12)
    hull_det += box([0.40, sy * 1.04 - 0.025, DECK - 0.02], [2.30, sy * 1.04 + 0.025, DECK + 0.035])       # halat
    for x in (0.38, 2.32):
        hull_det += (cyl([x, sy * 1.02, DECK - 0.02], [x, sy * 1.02, DECK + 0.045], 0.065, 0.065, 20)
                     - cyl([x, sy * 1.02, DECK], [x, sy * 1.02, DECK + 0.1], 0.03, 0.03, 12))
    for x in (0.95, 1.75):
        hull_det += box([x, sy * 1.04 - 0.05, DECK - 0.02], [x + 0.06, sy * 1.04 + 0.05, DECK + 0.045])    # kelepce
    for x in (0.16, 5.30):
        hull_det += box([x, sy * 0.80 - 0.03, deckz(x) - 0.03], [x + 0.11, sy * 0.80 + 0.03, deckz(x) + 0.06])
        hcuts += ycyl(x + 0.055, deckz(x) + 0.025, sy * 0.80 - 0.05, sy * 0.80 + 0.05, 0.02, 10)
# surucu kapagi: mentese cizgisi (kule ustunden gectigi icin cikinti yok), tutamak, periskop cerceveleri
hcuts += box([HX - 0.25, -0.14, 1.505 - GD], [HX - 0.25 + LW, 0.14, 1.70])
for sy in (1, -1):
    hull_det += box([HX - 0.05, sy * 0.13 - 0.018, 1.50], [HX + 0.07, sy * 0.13 + 0.018, 1.558])
for dy in (-0.26, 0.0, 0.26):
    hull_det += box([HX + 0.28, dy - 0.11, 1.45], [HX + 0.36, dy + 0.11, 1.549])     # blok ustunde 0.4 mm
green_hull = hull_lo + hull_det
green_hull = green_hull - grille - hcuts

# govde civatalari, ek cizgileri, V siper (yalniz |y| < 1.1: govde parcasi)
UP, BACK = (0, 0, 1), (-1, 0, 0)
on = []
for sy in (1, -1):
    on.append(prism_xy([(6.80, 0), (6.74, 0), (6.52, sy * 0.80), (6.58, sy * 0.80)], 1.0, 1.7))
    on += [nokta((x, sy * 1.02, 1.45), UP) for x in np.arange(5.45, 6.50, 0.18)]
    on += [nokta((x, sy * 0.62, 1.45), UP) for x in np.arange(5.30, 5.80, 0.15)]
    on.append(nokta((0.20, sy * 0.99, 1.5), UP, (-0.1, 0.1)))
    on += [nokta((x, sy * 0.015, 1.5), UP, (-0.1, 0.1)) for x in np.arange(0.35, 2.35, 0.20)]
ciz = []
for x0, y0, x1, y1 in ((5.22, -1.08, 5.25, 1.08), (6.40, -0.9, 6.43, -0.33), (6.40, 0.33, 6.43, 0.9),
                       (2.42, -0.6, 2.45, 0.6), (0.12, -0.9, 0.15, 0.9)):
    ciz.append(box([x0, y0, 1.0], [x1, y1, 1.8]))
for sy in (1, -1):
    ciz.append(cerceve(5.40, 5.90, sy * 0.60 - 0.22, sy * 0.60 + 0.22, 1.0, 1.8))
ust = green_hull ^ box([-1, -1.09, 1.0], [8, 1.09, 1.8])
arka = [nokta((0.0, y, z), (1, 0, 0), (-0.2, 0.2)) for y in (-1.05, 1.05) for z in np.arange(1.02, 1.48, 0.11)]
arka += [nokta((0.0, y, 0.955), (1, 0, 0), (-0.2, 0.2)) for y in np.arange(-0.9, 0.95, 0.18)]
green_hull = (green_hull + (kabuk(ust, UP, KH) ^ topla(on)) + (kabuk(green_hull ^ box([-0.5, -1.09, 0.9], [0.3, 1.09, 1.5]), BACK, KH) ^ topla(arka))
              - (oyuk(ust, UP) ^ topla(ciz)))

# arka kafes sepeti: disa egimli ince cubuklu arka duvar + yan cerceveler, ustu acik
BK_Y, BK_X = 1.92, 0.46
BK_Z0, BK_Z1, BK_Z2 = 0.98, 1.46, 1.64     # egimli bolum + dik ust kenar
BK_T, BK_W = 0.07, 0.05
BK_L = float(np.hypot(BK_X, BK_Z1 - BK_Z0))
bk_v = np.array([-BK_X, 0.0, BK_Z1 - BK_Z0]) / BK_L
bk_n = np.array([BK_Z1 - BK_Z0, 0.0, BK_X]) / BK_L
BK_YS = list(np.linspace(-BK_Y + BK_W / 2, BK_Y - BK_W / 2, 17))
BK_UC = [-1.605, 1.605]           # govdede kalan raylarin uc cubuklari
lat = Manifold()
for y in BK_YS + BK_UC:
    lat += box([y - BK_W / 2, -0.04, 0], [y + BK_W / 2, BK_L, BK_T])
for v in (0.0, 0.25, 0.50, BK_L - BK_W):
    lat += box([-BK_Y, v, 0], [BK_Y, v + BK_W, BK_T])
basket = lat.transform(np.column_stack([[0, 1, 0], bk_v, bk_n, [0, 0, BK_Z0]]).tolist())
for y in BK_YS + BK_UC:
    basket += box([-BK_X, y - BK_W / 2, BK_Z1 - 0.04], [-BK_X + BK_T, y + BK_W / 2, BK_Z2])
basket += box([-BK_X, -BK_Y, BK_Z2 - BK_W], [-BK_X + BK_T, BK_Y, BK_Z2])
bk_q = cs([(0.03, BK_Z0), (0.0, BK_Z0), (-BK_X, BK_Z1), (-BK_X, BK_Z2), (0.03, BK_Z2)])
bk_win = bk_q.offset(-BK_W, JoinType.Miter, 4.0)
for z in (1.19, 1.39, BK_Z2 - 0.14):
    bk_win -= CrossSection.square([1, BK_W]).translate([-0.6, z])
bk_side = bk_q - bk_win
basket += cs_prism_xz(bk_side, BK_Y - BK_W, BK_Y) + cs_prism_xz(bk_side, -BK_Y, -BK_Y + BK_W)
cage_all = basket
# kafes: |y| < 1.63 govdede kalir, dis yan cerceveler etek parcasina gider
cage_in = cage_all ^ box([-1, -1.63, -1], [1, 1.63, 4])
cage_out = cage_all ^ box([-1, 1.65, -1], [1, 3, 4])
for sy in (1, -1):                  # govde yanindan disarida kalan sepet ucu icin 45 derece konsol (tabladan baslar)
    konsol = [(1.02, HZ0), (1.10, HZ0), (1.10 + BK_Z0 - HZ0, BK_Z0), (1.63, 0.985), (1.02, 0.985)]
    cage_in += prism_yz([(sy * y, z) for y, z in konsol], 0.03, 0.08)
uc = Manifold()                      # yan uclarda cubuk altlari konsola girsin, havada baslamasin
for y in [y for y in BK_YS + BK_UC if 1.1 < abs(y) < 1.63]:
    uc += box([y - BK_W / 2, -0.06, 0], [y + BK_W / 2, 0.0, BK_T])
uc = uc.transform(np.column_stack([[0, 1, 0], bk_v, bk_n, [0, 0, BK_Z0]]).tolist())

# pimler ve delikler: govdede yuruyen aksam pimleri (disari) ve etek delikleri (ice)
SKP_X, SKP_Z = (1.5, 5.0), 1.33       # delik ustunde izgara olugu altinda >= 0.8 mm et
hull_pins, hull_holes = Manifold(), Manifold()
for x, z, r, _ in GEAR_PINS:
    hull_pins += ycyl(x, z, Y_IN - 0.01, Y_IN + SP_H, r, 32)
for x in SKP_X:
    hull_holes += ycyl(x, SKP_Z, Y_IN + 0.01, Y_IN - SH_D, SH_R, 32)
govde_p = green_hull + cage_in + uc + both(hull_pins) - both(hull_holes)

# yuruyen aksam (+Y): levha, rulolar, tekerlek jantlari, dislli, avare; pim delikleri
gear_g = (plate + rollers + rims + sprocket + idler) - gear_holes
gear_t = track - gear_holes
gear_r = tires - gear_holes

# yan etek + camurluk rafi (+Y): raf govde yan duvarindan (Y_IN) etegin icine kadar, ayni parca
SHELF = prism_xz([[-1, 1.18], [GL0, 1.18], [GL1, 1.10], [7.5, 0.95], [7.5, 2.0], [-1, 2.0]], 1.0, 2.0)
shelf = (HULL_FULL ^ box([-1, Y_IN, -1], [9, SK0, 4])) ^ SHELF
shelf += prism_xz(SKIRT_XZ, SK0 - 0.05, 1.80) ^ SHELF
shelf += prism_xz(HULL_XZ, Y_IN, SK0 + 0.01) ^ box([-1, Y_IN, 1.0], [0.40, SK0 + 0.01, 4])                     # arka kose (egzoz ve stop yuvasi buraya oturur)
shelf += prism_yz([[1.649, 1.44], [1.71, 1.44], [1.649, 1.50]], -1, 9) ^ prism_xz(HULL_XZ, 1.0, 2.0)        # raf ucu 45 derece
skirt_pins = Manifold()
for x in SKP_X:
    skirt_pins += ycyl(x, SKP_Z, Y_IN + 0.01, Y_IN - SP_H, SP_R, 32)
skirt_p = skirt + shelf + side_det + cage_out + skirt_pins
for x in (1.70, 5.98):             # etek alti basamaklari
    skirt_p += box([x - 0.17, SK1 - 0.09, SKB - 0.17], [x + 0.17, SK1, SKB + 0.16]) - box([x - 0.11, 1.0, SKB - 0.11], [x + 0.11, 3, SKB - 0.01])
skirt_p += box([-0.18, SK0, 0.56], [-0.11, SK1, SKB + 0.05])                                     # arka pacalik
skirt_p += prism_xz([[7.07, 0.76], [7.14, 0.76], [7.24, 1.03], [7.10, 1.03]], SK0, SK1)         # on pacalik
# etek yandan (Y) kayarak takilir: govdedeki kafesin XZ izdusumu + 0.2 mm bosluk, Y boyunca oyulur
cage_xz = (cage_in ^ box([-2, Y_IN, -1], [9, 3, 4])).rotate([-90, 0, 0]).project()
# panel cerceveleri, civata yuvalari, camurluk takim kutulari
oy = []
for x0, x1 in zip(ERA_X[:-2], ERA_X[1:-1]):
    ust_z = min(sk_top(x1) - 0.07, 1.37)
    xs_ = (x0 + 0.07, x1 - 0.07)
    oy += [ycyl(x, z, SK1 - GD, SK1 + 0.05, BR, 8) for x in xs_ for z in (0.93, ust_z)]
for x in np.arange(0.02, CAGE_X1 - 0.1, 0.48):                 # slat baglanti civatalari
    oy += [ycyl(x + 0.085, z, SK1 - GD, SK1 + 0.05, BR, 8) for z in (SKB + 0.065, SKT - 0.065)]
for x0, x1 in ((0.55, 1.35), (2.45, 3.25), (4.65, 5.15)):
    oy.append(cerceve(x0, x1, 1.20, 1.60, DECK - GD, DECK + 0.1))
    oy += [box([x, 1.56, DECK - GD], [x + 0.07, 1.64, DECK + 0.1]) for x in (x0 + 0.1, x1 - 0.17)]
for x in (0.14, 1.95, 3.45, 5.45):
    oy += [nokta((x, y, DECK), (0, 0, 1), (-GD, 0.1), 0.022) for y in (1.18, 1.62)]
oy.append(box([6.30, SK1 - GD, 0.5], [6.30 + LW, SK1 + 0.1, 1.6]))
skirt_p -= topla(oy)
skirt_p -= hcuts
skirt_p += box([-0.04, EXY - 0.10, EXZ + 0.02], [-0.01, EXY + 0.10, EXZ + 0.05])   # egzoz panjuru (alt yarisi sepet boslugunda)
skirt_p -= cs_prism_xz(cage_xz.offset(0.22 * MM, JoinType.Round, 2.0, 24), Y_IN - 0.02, 1.63 + 0.22 * MM)
skirt_p = Manifold.batch_boolean([q for q in skirt_p.decompose() if q.volume() > 0.01 * MM ** 3], OpType.Add)   # oyuktan kalan kirinti

# ------------------------------------------------------------ KULE (+X one bakar)
TZ0, TZ1 = 1.575, 2.27            # kule tabani (yatak ustu + bosluk) ve tavani
BZ1 = 2.15                        # bustle tavani
MINW = 0.4 * 72 / 1000            # 0.4 mm nozul genisligi (metre, olcekten once)
GW = 0.04                         # panel arasi oluk genisligi
ZB = TZ0 + 0.17                   # alt pah (45 derece) bitisi

def fat(v):
    return max(v, MINW)

def rad(r):
    return max(r, MINW / 2)

def wall_ins(z, ztop):
    """Yan duvarin z'deki iceri kacikligi: alt 45 pah, duvar egimi, ust pah."""
    return float(np.interp(z, [TZ0, ZB, ztop - 0.20, ztop], [0.17, 0.0, 0.10, 0.30]))

def tbody(pts, ztop, out=0.0):
    sl = []
    for z in (TZ0, ZB, ztop - 0.20, ztop):
        c = cs(pts).offset(out - wall_ins(z, ztop), JoinType.Miter, 4.0)
        z0 = z - 0.002 if z == ztop else z
        sl.append(c.extrude(0.002).translate([0, 0, z0]))
    return hull(*sl)

def roofz(x):
    return TZ1 - max(0.0, x - 4.60) * (TZ1 - 1.92) / (5.77 - 4.60)

def xcyl(x0, x1, y, z, r0, r1=None, seg=SEG):
    return cyl([x0, y, z], [x1, y, z], r0, r0 if r1 is None else r1, seg)

def mir_pts(h):
    return h + [(x, -y) for x, y in reversed(h)]

MAIN = mir_pts([(5.77, 1.15), (5.52, 1.52), (4.05, 1.62), (3.20, 1.62), (2.70, 1.42), (2.55, 1.25)])
BUST = mir_pts([(2.80, 1.25), (0.85, 1.25), (0.70, 1.05)])
ROOF = prism_xz([[0, TZ0 - 0.1], [6.2, TZ0 - 0.1], [6.2, roofz(6.2)], [4.60, TZ1], [4.60, TZ1 + 1], [0, TZ1 + 1]], -3, 3)

main0 = tbody(MAIN, TZ1) ^ ROOF
bust0 = tbody(BUST, BZ1)
core = main0 + bust0
shell_main = (tbody(MAIN, TZ1, 0.04) ^ ROOF) - main0
band_bust = bust0 - tbody(BUST, BZ1, -0.03)

# oluklar: gaga uzerinde ve bustle tavaninda enine, bustle arka kapak cizgileri
for x in (4.95, 5.30):
    core -= box([x, -1.0, roofz(x + GW) - 0.03], [x + GW, 1.0, TZ1 + 1])
for x in (1.25, 1.65, 2.05):
    core -= box([x, -0.8, BZ1 - 0.03], [x + GW, 0.8, BZ1 + 1])
door = Manifold()
for yv in (-0.55, 0.55):
    door += box([0, yv - GW / 2, TZ0 + 0.22], [1.3, yv + GW / 2, 2.05])
for zv in (TZ0 + 0.22, 1.95):
    door += box([0, -0.55, zv], [1.3, 0.55, zv + GW])
for x in (1.475, 1.925, 2.375):
    door += box([x, -2, TZ0 + 0.25], [x + GW, 2, 2.05])
core -= band_bust ^ door

parts = []
cuts = []
glass_parts = []

# yan/on ERA modul levhalari (kenarlar kule egimini izler) + civata baslari
PZ0, PZ1 = TZ0 + 0.19, TZ1 - 0.16
FZ1 = 1.88
side_plates = Manifold()
for i in range(5):
    x0 = 3.22 + 0.40 * i
    side_plates += shell_main ^ box([x0, 1.0, PZ0], [x0 + 0.36, 3, PZ1])
    if i in (0, 4):
        bx, bz = x0 + 0.18, 1.95
        yw = float(np.interp(bx, [3.20, 4.05, 5.52], [1.62, 1.62, 1.52])) - wall_ins(bz, TZ1) + 0.04
        side_plates += cyl([bx, yw - 0.02, bz], [bx, yw + 0.03, bz], 0.03, 0.03, 10)
for x0, x1 in ((5.27, 5.50), (5.54, 5.75)):
    side_plates += shell_main ^ box([x0, 0.87, 1.76], [x1, 3, FZ1])
parts.append(both(side_plates))
# bustle yan kafesi: 5 ray + dikmeler (gusset); ust kenar boyunca her yanda 8 sis havani
CB0, CB1 = ZB + 0.01, 2.24
cage = Manifold()
for x in (0.90, 1.35, 1.80, 2.20, 2.60):
    cage += hull(box([x, 0.95, CB0], [x + 0.05, 1.30, CB1]), box([x, 1.40, CB0 + 0.12], [x + 0.05, 1.44, CB1]))
for z in np.linspace(CB0 + 0.12, CB1 - 0.05, 5):
    cage += box([0.90, 1.40, z], [2.65, 1.44, z + fat(0.04)])
zr = CB0 + 0.12              # alt ray duvardan 45 derece kusakla desteklenir
cage += hull(box([0.90, 1.08, zr - 0.27], [2.65, 1.12, zr - 0.23]), box([0.90, 1.40, zr], [2.65, 1.44, zr + fat(0.04)]))
parts.append(both(cage))
parts.append(box([1.12, -0.72, 2.10], [1.42, 0.72, 2.22]))
for sy in (1, -1):
    parts.append(box([1.15, sy * 1.12 - 0.09, BZ1 - 0.04], [2.42, sy * 1.12 + 0.09, BZ1 + 0.05]))
    parts.append(hull(box([1.15, sy * 1.12 - 0.09, BZ1 - 0.04], [2.42, sy * 1.12 + 0.09, BZ1 - 0.02]),
                      box([1.15, sy * 1.02, BZ1 - 0.24], [2.42, sy * 1.08, BZ1 - 0.22])))
    d = np.array([0.0, sy * np.sin(np.radians(30)), np.cos(np.radians(30))])
    for x in np.linspace(1.22, 2.34, 8):
        b = np.array([x, sy * 1.12, BZ1 + 0.03])
        parts.append(cyl(b - d * 0.02, b + d * 0.26, 0.060, 0.060, 16))
        cuts.append(cyl(b + d * 0.18, b + d * 0.27, 0.03, 0.03, 12))

# tutamaklar
def handle(x0, x1, y0, y1, z, h=0.08):
    w = 0.066                       # ayak ve kol eni 0.9 mm
    m = box([x0, y0, z - 0.01], [x0 + w if x1 - x0 > y1 - y0 else x1, y0 + w if x1 - x0 <= y1 - y0 else y1, z + h])
    m += box([x1 - w if x1 - x0 > y1 - y0 else x0, y1 - w if x1 - x0 <= y1 - y0 else y0, z - 0.01], [x1, y1, z + h])
    return m + box([x0, y0, z + h - fat(0.04)], [x1, y1, z + h])
for sy in (1, -1):
    parts.append(handle(2.95, 3.30, sy * 1.10 - 0.033, sy * 1.10 + 0.033, TZ1 - 0.005))
parts.append(handle(1.787, 1.853, -0.65, -0.35, BZ1 - 0.005))
parts.append(handle(1.787, 1.853, 0.35, 0.65, BZ1 - 0.005))

# kalkan (mantolet) + top
GZ = 1.96
parts.append(hull(box([5.50, -0.90, TZ0], [5.80, 0.90, 2.26]), box([5.92, -0.84, 1.84], [5.97, 0.84, 2.22])))
for by in (-0.72, 0.72):
    for bz in (GZ - 0.10, GZ + 0.19):
        parts.append(xcyl(5.95, 6.00, by, bz, 0.03, 0.03, 10))
parts.append(xcyl(5.95, 6.00, 0.33, GZ, 0.075, 0.075, 20))
cuts.append(xcyl(5.88, 6.02, 0.33, GZ, 0.04, 0.04, 16))
gun = Manifold()
for x in np.arange(5.97, 6.29, 0.08):                                             # korme: yuva cevresinde >= 1.2 mm et
    gun += xcyl(x, x + 0.04, 0, GZ, 0.21, 0.21, 32) + xcyl(x + 0.04, x + 0.08, 0, GZ, 0.19, 0.19, 32)
gun += xcyl(6.10, 7.10, 0, GZ, 0.14, 0.137, 40)                                   # termal kilif, arka segment
gun += xcyl(7.05, 7.10, 0, GZ, 0.17, 0.17) + xcyl(7.63, 7.68, 0, GZ, 0.17, 0.17)  # kelepce
gun += xcyl(7.10, 7.20, 0, GZ, 0.14, 0.19) + xcyl(7.20, 7.53, 0, GZ, 0.19, 0.19) + xcyl(7.53, 7.63, 0, GZ, 0.19, 0.14)  # duman tahliye
gun += xcyl(7.63, 9.85, 0, GZ, 0.137, 0.12, 40)                                   # termal kilif, uzun segment
gun += xcyl(8.75, 8.80, 0, GZ, 0.162, 0.162) + xcyl(9.80, 9.85, 0, GZ, 0.15, 0.15)   # ek bantlari
gun += xcyl(9.80, 10.30, 0, GZ, 0.085, 0.085, 32)                                 # cipak namlu
gun += hull(box([9.95, -0.11, GZ - 0.06], [10.10, 0.11, GZ + 0.11]), box([9.95, -0.05, GZ - 0.12], [10.10, 0.05, GZ - 0.06]))  # MRS kutusu
glass_gun = box([10.10, -0.07, GZ - 0.01], [10.13, 0.07, GZ + 0.08])
# kalkandaki yamuk pim (alt 2.8, ust 0.8, boy 1.4 mm, 3.6 mm cikar) namlu arkasindaki yuvaya (0.2 bosluk,
# 4.0 mm) yalniz genis yuzu alttayken girer
MANT_X = 5.97
YAMUK = CrossSection([[[-1.4 * MM, -0.7 * MM], [1.4 * MM, -0.7 * MM], [0.4 * MM, 0.7 * MM], [-0.4 * MM, 0.7 * MM]]])
def yamuk_prizma(kesit, x0, x1):
    """GZ ekseninde x0..x1 arasi prizma."""
    return kesit.translate([0.0, GZ]).extrude(x1 - x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])
parts.append(yamuk_prizma(YAMUK, MANT_X - 0.01, MANT_X + 3.6 * MM))
gun -= yamuk_prizma(YAMUK.offset(0.2 * MM, JoinType.Miter, 4.0), MANT_X - 0.01, MANT_X + 4.0 * MM)
gun -= xcyl(10.10, 10.31, 0, GZ, 0.05, 0.05, 24)

for x, r in ((6.45, 0.139), (8.15, 0.133), (9.30, 0.126)):      # kilif bantlari (alt yuzu 45 derece)
    gun += xcyl(x - 0.03, x, 0, GZ, r, r + 0.03) + xcyl(x, x + 0.05, 0, GZ, r + 0.03)
for x0, x1, r in ((6.50, 7.02, 0.138), (7.75, 8.10, 0.134), (8.22, 8.70, 0.131), (8.85, 9.25, 0.127)):
    for a in (0, 90, 270):                                      # kilif ek cizgileri
        gun -= box([x0, -LW / 2, GZ + r - GD], [x1, LW / 2, GZ + 0.3]).translate([0, 0, -GZ]).rotate([a, 0, 0]).translate([0, 0, GZ])
for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):            # namlu kokunde civata halkasi
    gun += xcyl(7.05, 7.10 + KH, 0.155 * np.cos(a), GZ + 0.155 * np.sin(a), BR, seg=8)

# komutan ve yukleyici kapaklari (halka, kapak, tutamak, menteset, periskoplar)
def hatch(cx, cy):
    h = cyl([cx, cy, TZ1 - 0.01], [cx, cy, TZ1 + 0.05], 0.31, 0.31, 40)
    h += cyl([cx, cy, TZ1 + 0.04], [cx, cy, TZ1 + 0.085], 0.265, 0.255, 40)
    h += box([cx - 0.09, cy - 0.02, TZ1 + 0.08], [cx + 0.09, cy + 0.02, TZ1 + 0.115])
    h += box([cx - 0.36, cy - 0.09, TZ1 + 0.02], [cx - 0.26, cy + 0.09, TZ1 + 0.10])
    for dy in (-0.14, 0.0, 0.14):
        h += box([cx + 0.28, cy + dy - 0.05, TZ1 - 0.01], [cx + 0.36, cy + dy + 0.05, TZ1 + 0.075])
        glass_parts.append(box([cx + 0.35, cy + dy - 0.035, TZ1 + 0.03], [cx + 0.385, cy + dy + 0.035, TZ1 + 0.065]))
    return h
parts.append(hatch(3.05, -0.62))
parts.append(hatch(3.05, 0.62))
for sy in (1, -1):                # mentese kulagi tavan arkasindan tasar: alti 45 derece
    parts.append(hull(box([2.69, sy * 0.62 - 0.11, TZ1 + 0.02], [2.79, sy * 0.62 + 0.11, TZ1 + 0.04]),
                      box([2.80, sy * 0.62 - 0.11, TZ1 - 0.12], [2.84, sy * 0.62 + 0.11, TZ1 - 0.10])))

# komutan panoramik nisangahi
PX, PY = 3.62, -0.38
parts.append(cyl([PX, PY, TZ1 - 0.01], [PX, PY, TZ1 + 0.31], 0.22, 0.20, 32))
parts.append(cyl([PX, PY, TZ1 + 0.29], [PX, PY, TZ1 + 0.46], 0.17, 0.17, 32))
parts.append(hull(box([PX - 0.10, PY - 0.20, TZ1 + 0.28], [PX + 0.20, PY + 0.20, TZ1 + 0.40]), box([PX + 0.12, PY - 0.14, TZ1 + 0.36], [PX + 0.22, PY + 0.14, TZ1 + 0.46])))
glass_parts.append(box([PX + 0.21, PY - 0.11, TZ1 + 0.38], [PX + 0.25, PY + 0.11, TZ1 + 0.44]))
glass_parts.append(box([PX - 0.20, PY - 0.11, TZ1 + 0.36], [PX - 0.16, PY + 0.11, TZ1 + 0.42]))
glass_parts.append(box([PX - 0.05, PY - 0.215, TZ1 + 0.36], [PX + 0.05, PY - 0.19, TZ1 + 0.42]))

# nisanci nisangahi (sag on tavan, kutu + yaka)
GX, GY = 4.70, -0.78
parts.append(cyl([GX, GY, TZ1 - 0.04], [GX, GY, TZ1 + 0.10], 0.25, 0.24, 32))
parts.append(box([GX - 0.225, GY - 0.25, TZ1 - 0.12], [GX + 0.225, GY + 0.25, TZ1 + 0.30]))
parts.append(box([GX - 0.10, GY - 0.12, TZ1 + 0.29], [GX + 0.10, GY + 0.12, TZ1 + 0.34]))
for dy in (-0.12, 0.12):
    glass_parts.append(box([GX + 0.22, GY + dy - 0.08, TZ1 + 0.12], [GX + 0.255, GY + dy + 0.08, TZ1 + 0.24]))

# on tavan saklama kutusu
parts.append(box([4.15, 0.45, TZ1 - 0.05], [4.50, 0.65, TZ1 + 0.12]))

# Akkor: direk ustunde donen basli 2 firlatici (sag onde, sol geride), tupler geri-disa bakar
for px, py, sy in ((3.52, 0.92, 1), (3.98, -0.88, -1)):
    zc = TZ1 + 0.50
    parts.append(cyl([px, py, TZ1 - 0.04], [px, py, TZ1 + 0.09], 0.18, 0.17, 24))
    parts.append(cyl([px, py, TZ1 + 0.07], [px, py, zc], 0.11, 0.10, 20))
    e, a = np.radians(18), np.radians(35)
    d = np.array([-np.cos(e) * np.cos(a), sy * np.cos(e) * np.sin(a), np.sin(e)])
    n = np.array([np.sin(a), sy * np.cos(a), 0.0])
    b = np.array([px, py, zc])
    parts.append(cyl(b - n * 0.15, b + n * 0.15, 0.13, 0.13, 24))
    for off in (-0.072, 0.072):
        o = b + n * off
        parts.append(cyl(o - d * 0.10, o + d * 0.38, 0.08, 0.08, 20))
        cuts.append(cyl(o + d * 0.28, o + d * 0.39, 0.045, 0.045, 14))
    # tuplerin altinda destek gerektirmeyen kusak
    dn = np.array([0.0, 0.0, 0.06])
    parts.append(hull(cyl(b - dn, b + d * 0.34 - dn, 0.035, 0.035, 10),
                      cyl([px, py, TZ1 + 0.02], [px, py, TZ1 + 0.10], 0.035, 0.035, 10)))

# APS/LWR kutulari (on koseler: tavan kenari, arka: bustle)
for sy in (1, -1):
    yc = sy * 1.15
    parts.append(box([4.90, yc - 0.075, roofz(5.0) - 0.08], [5.10, yc + 0.075, roofz(5.0) + 0.10]))
    glass_parts.append(box([5.09, yc - 0.05, roofz(5.0) + 0.01], [5.12, yc + 0.05, roofz(5.0) + 0.07]))
    parts.append(box([1.52, sy * 0.80 - 0.075, BZ1 - 0.08], [1.72, sy * 0.80 + 0.075, BZ1 + 0.10]))
    glass_parts.append(box([1.49, sy * 0.80 - 0.05, BZ1 + 0.01], [1.53, sy * 0.80 + 0.05, BZ1 + 0.07]))

# SARP uzaktan komutali silah istasyonu (kule ortasi, yuksek boyunlu)
RX, RY, RZ = 2.85, 0.05, TZ1
parts.append(cyl([RX, RY, RZ - 0.14], [RX, RY, RZ + 0.07], 0.31, 0.31, 32))
parts.append(cyl([RX, RY, RZ - 0.33], [RX, RY, RZ - 0.13], 0.12, 0.31, 32))     # yuvarlak tablanin alti 45 derece
parts.append(cyl([RX, RY, RZ - 0.02], [RX, RY, RZ + 0.55], 0.22, 0.19, 32))
parts.append(hull(cyl([RX, RY, RZ + 0.34], [RX, RY, RZ + 0.36], 0.19, 0.19, 32),
                  box([RX - 0.30, RY - 0.26, RZ + 0.50], [RX + 0.30, RY + 0.26, RZ + 0.56])))
parts.append(box([RX - 0.30, RY - 0.24, RZ + 0.54], [RX + 0.30, RY + 0.24, RZ + 0.88]))
# arkaya tasan muhimmat kutusu (alti 45 derece)
parts.append(hull(box([RX - 0.58, RY - 0.20, RZ + 0.72], [RX - 0.28, RY + 0.20, RZ + 0.97]),
                  box([RX - 0.30, RY - 0.20, RZ + 0.44], [RX - 0.18, RY + 0.20, RZ + 0.97])))
# yan sensor kutulari
for y0, y1, z1 in ((0.22, 0.42, 0.90), (-0.34, -0.22, 0.78)):
    yi = y0 if y0 > 0 else y1
    yo = y1 if y0 > 0 else y0
    parts.append(hull(box([RX - 0.10, RY + min(y0, y1), RZ + 0.66], [RX + 0.26, RY + max(y0, y1), RZ + z1]),
                      box([RX - 0.10, RY + yi - 0.02, RZ + 0.66 - abs(yo - yi)], [RX + 0.26, RY + yi + 0.02, RZ + 0.70])))
parts.append(box([RX - 0.14, RY - 0.12, RZ + 0.86], [RX + 0.34, RY + 0.12, RZ + 1.00]))     # silah govdesi
SZ = RZ + 0.92
parts.append(xcyl(RX + 0.28, RX + 0.62, RY, SZ, 0.07, 0.07, 20))
parts.append(prism_xz([[RX + 0.15, RZ + 0.27], [RX + 0.775, RZ + 0.895], [RX + 0.775, SZ], [RX + 0.15, SZ]], RY - 0.035, RY + 0.035))   # 45 derece besik
parts.append(xcyl(RX + 0.60, RX + 0.86, RY, SZ, rad(0.045), rad(0.045), 16))
cuts.append(xcyl(RX + 0.81, RX + 0.87, RY, SZ, 0.02, 0.02, 10))

# 2 anten (sol arka kose ve ortaya yakin) + aralarinda kisa sensor diregi; uc capi >= 0.8 mm
for x, y in ((1.02, 0.92), (1.82, -0.30)):
    parts.append(cyl([x, y, BZ1 - 0.01], [x, y, BZ1 + 0.09], 0.07, 0.06, 16))
    parts.append(cyl([x, y, BZ1 + 0.08], [x, y, BZ1 + 1.55], rad(0.04), rad(0.03), 12))
MX, MY = 1.96, 0.30
parts.append(cyl([MX, MY, BZ1 - 0.01], [MX, MY, BZ1 + 0.40], 0.08, 0.06, 16))
parts.append(cyl([MX, MY, BZ1 + 0.38], [MX, MY, BZ1 + 1.15], 0.045, 0.045, 12))
parts.append(cyl([MX, MY, BZ1 + 0.95], [MX, MY, BZ1 + 1.15], 0.065, 0.065, 12))

# komutan cevre periskoplari, mentese milleri, mapalar, tutamaklar
for dx in (-0.14, 0.08):
    for sy in (1, -1):
        parts.append(box([3.05 + dx - 0.05, sy * 0.93, TZ1 - 0.02], [3.05 + dx + 0.05, sy * 1.00, TZ1 + 0.075]))
        glass_parts.append(box([3.05 + dx - 0.035, sy * 0.995, TZ1 + 0.03], [3.05 + dx + 0.035, sy * 1.03, TZ1 + 0.065]))
for sy in (1, -1):
    parts.append(ycyl(2.74, TZ1 + 0.085, sy * 0.62 - 0.11, sy * 0.62 + 0.11, 0.032, 12))
    for x, y, z in ((2.72, 1.12, TZ1), (4.55, 1.30, TZ1), (1.02, 0.55, BZ1)):
        parts.append(box([x, sy * y - 0.033, z - 0.06], [x + 0.172, sy * y + 0.033, z + 0.075])     # mapa: et 0.9 mm
                     - ycyl(x + 0.086, z + 0.032, sy * y - 0.1, sy * y + 0.1, 0.019, 10))
    parts.append(handle(3.75, 4.10, sy * 1.30 - 0.033, sy * 1.30 + 0.033, TZ1 - 0.005, 0.07))
# nisangah siperlikleri (alti 45 derece)
parts.append(hull(box([GX + 0.21, GY - 0.24, TZ1 + 0.20], [GX + 0.23, GY + 0.24, TZ1 + 0.32]),
                  box([GX + 0.29, GY - 0.24, TZ1 + 0.27], [GX + 0.30, GY + 0.24, TZ1 + 0.32])))
parts.append(hull(box([PX + 0.20, PY - 0.15, TZ1 + 0.42], [PX + 0.22, PY + 0.15, TZ1 + 0.48]),
                  box([PX + 0.28, PY - 0.15, TZ1 + 0.46], [PX + 0.29, PY + 0.15, TZ1 + 0.48])))
# lazer uyari sensorleri: kutularin ustunde silindir baslik
for sy in (1, -1):
    for x, y, z in ((5.00, 1.15, roofz(5.0) + 0.09), (1.62, 0.80, BZ1 + 0.09)):
        parts.append(cyl([x, sy * y, z], [x, sy * y, z + 0.07], 0.055, 0.055, 16))
# anten taban halkalari, sis havani bilezikleri, kule arkasi raylari
for x, y in ((1.02, 0.92), (1.82, -0.30)):
    parts.append(cyl([x, y, BZ1 - 0.01], [x, y, BZ1 + 0.035], 0.10, 0.10, 16))
    parts.append(cyl([x, y, BZ1 + 0.11], [x, y, BZ1 + 0.15], 0.065, 0.065, 16))
for sy in (1, -1):
    d = np.array([0.0, sy * np.sin(np.radians(30)), np.cos(np.radians(30))])
    for x in np.linspace(1.22, 2.34, 8):
        b = np.array([x, sy * 1.12, BZ1 + 0.03]) + d * 0.02
        parts.append(cyl(b, b + d * 0.05, 0.07, 0.07, 16))
# silah istasyonu: yan kapaklar, lens bilezikleri, halka civatalari
for y, z in ((0.32, 0.78), (-0.28, 0.715)):
    parts.append(xcyl(RX + 0.24, RX + 0.29, RY + y, RZ + z, 0.075 if y > 0 else 0.06, seg=20))
    cuts.append(xcyl(RX + 0.27, RX + 0.31, RY + y, RZ + z, 0.045 if y > 0 else 0.03, seg=16))
    glass_parts.append(xcyl(RX + 0.25, RX + 0.272, RY + y, RZ + z, 0.045 if y > 0 else 0.03, seg=16))
for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
    parts.append(nokta((RX + 0.27 * np.cos(a), RY + 0.27 * np.sin(a), RZ + 0.07), (0, 0, 1), (-0.02, KH)))
    for cx_, cy_, r_, z_ in ((PX, PY, 0.22, TZ1),):
        parts.append(nokta((cx_ + r_ * 1.06 * np.cos(a), cy_ + r_ * 1.06 * np.sin(a), z_), (0, 0, 1), (-0.02, KH), 0.022))
for y in (-0.08, 0.08):
    cuts.append(box([RX - 0.55, RY + y - LW / 2, RZ + 0.97 - GD], [RX - 0.31, RY + y + LW / 2, RZ + 1.1]))
for z in (0.62, 0.78):
    cuts.append(box([RX - 0.18, RY - 0.30, RZ + z], [RX - 0.18 + LW, RY - 0.24 + GD, RZ + z + 0.08]))

# tavan paneli cizgileri: parcalar eklenmeden govdeden kesilir (icinde gizli yarik kalmasin)
ciz = [cerceve(x0, x1, y0, y1, 1.9, 2.5) for x0, x1, y0, y1 in
       ((1.42, 2.22, 0.10, 0.62), (1.42, 2.22, -0.62, -0.10), (4.50, 4.95, 0.12, 0.40),
        (3.45, 3.95, -0.30, 0.32), (4.45, 5.20, -0.42, 0.06))]
ciz += [box([3.50, sy * 1.02 - LW / 2, 1.9], [4.60, sy * 1.02 + LW / 2, 2.5]) for sy in (1, -1)]
ciz.append(box([3.34, -1.35, 2.1], [3.34 + LW, 1.35, 2.4]))
core -= oyuk(core, (0, 0, 1)) ^ topla(ciz)

turret = Manifold.batch_boolean([core] + parts, OpType.Add)
turret = turret - Manifold.batch_boolean(cuts, OpType.Add)
# pim deligi (kule tabanindan): O4.5 mm, 3.5 mm derin
# kule yuzey detayi: tavan paneli cizgileri, civata siralari, AKKOR radar panelleri
UP, BACK = (0, 0, 1), (-1, 0, 0)
ust = turret ^ box([0, -1.7, 2.02], [6.2, 1.7, 2.34])
on = []
for x0, x1, y0, y1 in ((1.42, 2.22, 0.10, 0.62), (1.42, 2.22, -0.62, -0.10), (4.50, 4.95, 0.12, 0.40),
                       (3.45, 3.95, -0.30, 0.32), (4.45, 5.20, -0.42, 0.06)):
    on += [nokta((x, y, 2.2), UP) for x in (x0 + 0.075, x1 - 0.075) for y in (y0 + 0.075, y1 - 0.075)]
for sy in (1, -1):
    on += [nokta((x, sy * 1.22, 2.2), UP) for x in np.arange(2.85, 4.85, 0.18)]
    on += [nokta((x, sy * 1.14, 2.2), UP) for x in np.arange(4.85, 5.5, 0.16)]
    on += [nokta((x, sy * 0.93, 2.2), UP) for x in np.arange(5.0, 5.65, 0.16)]
turret = turret + (kabuk(ust, UP, KH) ^ topla(on))
for sy in (1, -1):
    v = (0, sy, 0)
    yan = turret ^ box([2.6, min(sy * 0.8, sy * 1.75), 1.62], [5.8, max(sy * 0.8, sy * 1.75), 2.2])
    on = [nokta((3.22 + 0.40 * i + dx, sy * 1.5, z), (0, sy, 0), (-0.3, 0.3)) for i in range(5) for dx in (0.07, 0.29) for z in (1.81, 2.04)
          if not (i == 4 and z > 1.9)]                        # radar paneli altinda kalanlar
    radar = box([4.86, -3, 1.90], [5.18, 3, 2.10])
    ciz = [box([4.89, -3, 1.93], [5.15, 3, 2.07]) - box([4.89 + LW, -3, 1.93 + LW], [5.15 - LW, 3, 2.07 - LW])]
    turret = turret + (kabuk(yan, v, KH) ^ (topla(on) + (radar ^ box([4, min(0, sy * 3), 0], [6, max(0, sy * 3), 3]))))
    dis = turret ^ box([4.8, min(sy * 0.8, sy * 1.75), 1.85], [5.25, max(sy * 0.8, sy * 1.75), 2.15])
    turret -= oyuk(dis, v) ^ topla(ciz)
# on yuz ve arka yuz
onf = turret ^ box([5.45, -0.88, 1.74], [6.0, 0.88, 1.90])
on = [nokta((5.6, sy * y, z), (1, 0, 0), (-0.4, 0.5)) for sy in (1, -1) for y in (0.30, 0.40, 0.52, 0.78) for z in (1.80, 1.855)]
turret += kabuk(onf, (1, 0, 0), KH) ^ topla(on)
ark = turret ^ box([0.6, -1.0, 1.78], [0.95, 1.0, 2.12])
on = [box([0, sy * 0.80 - 0.14, 1.84], [1.2, sy * 0.80 + 0.14, 2.04]) for sy in (1, -1)]
on += [nokta((0.7, y, z), (1, 0, 0), (-0.2, 0.3)) for y in (-0.46, 0, 0.46) for z in (1.82, 2.10)]
turret += kabuk(ark, BACK, KH) ^ topla(on)

turret = topla([q for q in turret.decompose() if q.volume() > 0.1 * MM ** 3])     # yuzey derisinden kirinti
turret -= cyl([TUR_X, 0, TZ0 - 0.01], [TUR_X, 0, TZ0 + 3.5 * MM], 2.25 * MM, 2.25 * MM, 32)
glass = Manifold.batch_boolean(glass_parts, OpType.Add)

# ------------------------------------------------------------ olcekle, parcalara ayir
def mm(m):
    return m.scale([S, S, S])

NAMES = ["1_govde", "2_yuruyen_aksam_sol", "3_yuruyen_aksam_sag", "4_yan_etek_sol", "5_yan_etek_sag", "6_kule", "7_top"]
G = {  # yerlestirilmis konumda (mm) renk katmanlari
    "1_govde": {"yesil": mm(govde_p)},
    "2_yuruyen_aksam_sol": {"yesil": mm(gear_g), "palet": mm(gear_t), "lastik": mm(gear_r)},
    "3_yuruyen_aksam_sag": {"yesil": mm(mirror_y(gear_g)), "palet": mm(mirror_y(gear_t)), "lastik": mm(mirror_y(gear_r))},
    "4_yan_etek_sol": {"yesil": mm(skirt_p)},
    "5_yan_etek_sag": {"yesil": mm(mirror_y(skirt_p))},
    "6_kule": {"yesil": mm(turret), "cam": mm(glass)},
    "7_top": {"yesil": mm(gun), "cam": mm(glass_gun)},
}
ASM = {n: merge(Manifold.batch_boolean(list(c.values()), OpType.Add)) for n, c in G.items()}

# kamuflaj: yumusak kenarli kahverengi/siyah lekeler. Yalniz renkli katmanlar; ASM ve STL bolunmez
def lekeler():
    rng = np.random.default_rng(7)
    top = [Manifold(), Manifold()]
    k = 0
    for y, z in ((1.7, 1.15), (-1.7, 1.15), (1.2, 2.05), (-1.2, 2.05), (0.0, 2.35), (0.0, 1.96), (0.0, 0.8)):
        for x in np.arange(0.2, 10.4, 1.05):
            c = np.array([x, y, z]) + rng.uniform(-0.3, 0.3, 3)
            yon = np.array([rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)])
            b = Manifold()
            for i in range(3):
                b += Manifold.sphere(rng.uniform(0.28, 0.45), 32).translate((c + yon * (i - 1)).tolist())
            top[k % 2] += b
            k += 1
        k += 1
    def dalga(v):
        x, y, z = v
        return (x + 0.11 * np.sin(6.1 * z + 4.3 * y), y + 0.09 * np.sin(5.3 * x + 3.7 * z),
                z + 0.10 * np.sin(5.7 * x + 4.9 * y))
    kahve, siyah = [mm(t.warp(dalga)) for t in top]
    return kahve, siyah - kahve

KAHVE, SIYAH = lekeler()

def boya(katman):
    """yesil katmani uc renge boler."""
    y = katman["yesil"]
    return {**katman, "yesil": y - KAHVE - SIYAH, "kahve": y ^ KAHVE, "siyah": y ^ SIYAH}

# baski yonleri: her parca tablaya bastigi yuzle z=0'a oturur (3x4 matris, mm)
GUN_X0 = MANT_X * S
PRINT = {
    "1_govde": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -HZ0 * S]],
    "2_yuruyen_aksam_sol": [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, -Y_IN * S]],
    "3_yuruyen_aksam_sag": [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, -Y_IN * S]],
    "4_yan_etek_sol": [[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, SK1 * S]],
    "5_yan_etek_sag": [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, SK1 * S]],
    "6_kule": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -TZ0 * S]],
    "7_top": [[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, -GUN_X0]],
}

def tpoint(name, pt):
    M = np.array(PRINT[name], float)
    return M[:, :3] @ np.array(pt, float) + M[:, 3]

# yazi: 3x5 blok harfler, 0.3 mm girinti
FONT = {
    "S": ["XXX", "X..", "XXX", "..X", "XXX"], "O": ["XXX", "X.X", "X.X", "X.X", "XXX"],
    "L": ["X..", "X..", "X..", "X..", "XXX"], "A": ["XXX", "X.X", "XXX", "X.X", "X.X"],
    "G": ["XXX", "X..", "X.X", "X.X", "XXX"], "V": ["X.X", "X.X", "X.X", "X.X", ".X."],
    "D": ["XX.", "X.X", "X.X", "X.X", "XX."], "E": ["XXX", "X..", "XX.", "X..", "XXX"],
    "K": ["X.X", "X.X", "XX.", "X.X", "X.X"], "U": ["X.X", "X.X", "X.X", "X.X", "XXX"],
}

def label(text, cx, cy, z0, z1, h=3.0, flip=False):
    """Baski cercevesinde yazi hacmi (mm). flip: tablaya bakan yuz, alttan okunur."""
    p = h / 5.0
    w = len(text) * 3 * p + (len(text) - 1) * p
    bx = []
    for i, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            for c, v in enumerate(row):
                if v == "X":
                    u = i * 4 * p + c * p - w / 2
                    x0 = cx + (-u - p if flip else u)
                    y0 = cy + (4 - r) * p - h / 2
                    bx.append(box([x0 - 0.01, y0 - 0.01, z0], [x0 + p + 0.01, y0 + p + 0.01, z1]))   # capraz pikseller tek kenarda bulusmasin
    return Manifold.batch_boolean(bx, OpType.Add)

DEB = 0.3
def make_label(name):
    if name == "1_govde":
        return label("GOVDE", 3.9 * S, 0, -0.1, DEB, 3.0, True)
    if name == "6_kule":
        return label("KULE", TUR_X * S + 12.0, 0, -0.1, DEB, 3.0, True)
    if name.startswith(("2_", "3_")):
        sy = 1 if name.endswith("sol") else -1
        cx, cy, _ = tpoint(name, [IDL[0] * S, sy * Y_IN * S, IDL[1] * S])
        return label("SOL" if sy > 0 else "SAG", cx, cy, -0.1, DEB, 2.6, True)
    if name.startswith(("4_", "5_")):
        sy = 1 if name.endswith("sol") else -1
        cx, cy, zt = tpoint(name, [3.25 * S, sy * Y_IN * S, SKP_Z * S])
        return label("SOL" if sy > 0 else "SAG", cx, cy, zt - DEB, zt + 0.1, 2.6, False)
    return None

PRN = {}
for n in NAMES:
    m = ASM[n].transform(PRINT[n])
    m = m.translate([0, 0, -m.bounding_box()[2]])
    lb = make_label(n)
    PRN[n] = m - lb if lb is not None else m

def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]; t = np.asarray(mesh.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    d = np.zeros(len(t), dtype=[("n", "<f4", 3), ("a", "<f4", 3), ("b", "<f4", 3), ("c", "<f4", 3), ("x", "<u2")])
    d["n"], d["a"], d["b"], d["c"] = n, a, b, c
    with open(path, "wb") as f:
        f.write(b"ALTAY 1:72".ljust(80, b" ")); f.write(struct.pack("<I", len(t))); f.write(d.tobytes())

# patlatilmis gorunum yonleri (mm)
EXPLODE = {"1_govde": [0, 0, 0], "2_yuruyen_aksam_sol": [0, 42, 0], "3_yuruyen_aksam_sag": [0, -42, 0],
           "4_yan_etek_sol": [0, 84, 12], "5_yan_etek_sag": [0, -84, 12], "6_kule": [0, 0, 55], "7_top": [55, 0, 55]}

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    STL_DIR = os.path.join(OUT, "renksiz_STL"); LAY = os.path.join(OUT, "_katman")
    for d in (STL_DIR, LAY):
        os.makedirs(d, exist_ok=True)
    for f in os.listdir(STL_DIR):
        if f in [f"{n}.stl" for n in NAMES + ["2_kule"]]:     # yalnizca bu betigin urettikleri
            os.remove(os.path.join(STL_DIR, f))
    for n in NAMES:
        m = PRN[n]; bb = m.bounding_box()
        print(f"{n}: hacim={m.volume():.0f} mm3 parca={len(m.decompose())} "
              f"boyut={[round(bb[i+3]-bb[i],1) for i in range(3)]} zmin={bb[2]:.2f} ucgen={m.num_tri()}")
        write_stl(m, os.path.join(STL_DIR, f"{n}.stl"))
        for col, lm in (G[n] if n.startswith(("2_", "3_")) else boya(G[n])).items():
            write_stl(lm, os.path.join(LAY, f"{n}__{col}.stl"))
    allp = Manifold.batch_boolean(list(ASM.values()), OpType.Add)
    a = allp.bounding_box()
    print("toplam boyut (mm):", [round(a[i + 3] - a[i], 1) for i in range(3)])
    worst = 0.0
    for i, n1 in enumerate(NAMES):
        for n2 in NAMES[i + 1:]:
            v = (ASM[n1] ^ ASM[n2]).volume()
            worst = max(worst, v)
            if v > 1e-6:
                print(f"cakisma {n1} x {n2}: {v:.3f} mm3")
    print(f"en buyuk ikili cakisma hacmi: {worst:.4f} mm3")
    json.dump({"S": S, "names": NAMES, "explode": EXPLODE}, open(os.path.join(LAY, "yerlesim.json"), "w"))
