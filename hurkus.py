"""TUSAS HURKUS-II egitim ucagi - 1:72 basilabilir maket.
Olculer: boy 11.17 m, aciklik 9.96 m, yukseklik 3.70 m (Wikipedia, TAI verisi). Plan ve yan profil
Wikimedia Commons fotograflarindan oranlandi. s: pervane gobegi ucundan geriye metre, z: eksenden yukari.
Calistirma: python hurkus.py <klasor>"""
import os, sys
import numpy as np
from ortak import *

S = 1000.0 / 72.0
X = lambda s: -s * S
ZW = -0.62 * S          # kanat alt yuzu (merkez hattinda)
DIH = 5.0               # kanat dihedrali
Y0 = 0.42 * S           # kanat kok yuzu
ZEMIN = -1.85 * S
xz = lambda pts: [(X(s), z*S) for s, z in pts]


def cizgi(pts, en=0.45):
    """2B cizgi boyunca oluk kesiti"""
    kare = lambda p: CrossSection.square([en, en]).translate([p[0] - en/2, p[1] - en/2])
    c = [CrossSection.batch_hull([kare(a), kare(b)]) for a, b in zip(pts, pts[1:])]
    out = c[0]
    for q in c[1:]:
        out = out + q
    return out


def yan_cizgi(pts, en=0.45):     # yandan gorunuste (s,z), iki yuze de
    return cizgi(xz(pts), en).extrude(60).rotate([90, 0, 0]).translate([0, 30, 0])


def ust_cizgi(pts, en=0.45):     # ustten gorunuste (s, y metre)
    return cizgi([(X(s), y*S) for s, y in pts], en).extrude(60).translate([0, 0, -30])


def noktalar(pts, r=.28):
    """percin ve vida cukurlari (2B)"""
    c = CrossSection()
    for p in pts:
        c = c + CrossSection.circle(r, 12).translate([float(p[0]), float(p[1])])
    return c


def percin_hat(a, b, adim=1.3):
    a, b = np.array(a, float), np.array(b, float)
    n = max(int(np.linalg.norm(b - a)/adim), 1)
    return [a + (b - a)*i/n for i in range(n + 1)]


def yan_nokta(hatlar, adim=.095):      # (s,z) metre dogrulari boyunca percin, iki yuze
    pts = [q for a, b in hatlar for q in percin_hat(xz([a])[0], xz([b])[0], adim*S)]
    return noktalar(pts).extrude(60).rotate([90, 0, 0]).translate([0, 30, 0])


def ust_nokta(hatlar, adim=.095):      # (s,y) metre
    pts = [q for a, b in hatlar for q in percin_hat((X(a[0]), a[1]*S), (X(b[0]), b[1]*S), adim*S)]
    return noktalar(pts).extrude(60).translate([0, 0, -30])


def yan_kutu(s0, s1, z0, z1):
    return yan_cizgi([(s0, z0), (s1, z0), (s1, z1), (s0, z1), (s0, z0)], .4)


# ------------------------------------------------------------ govde
ST = [(.55, .27, -.28, .28, 2.0), (0.90, .38, -.56, .34, 2.2), (1.50, .45, -.81, .39, 2.3),
      (2.20, .50, -.87, .45, 2.4), (2.70, .54, -.86, .52, 2.5), (3.50, .57, -.83, .56, 2.6),
      (4.50, .57, -.80, .60, 2.6), (5.60, .53, -.74, .68, 2.5), (6.40, .47, -.67, .70, 2.3),
      (7.50, .38, -.58, .52, 2.3), (8.60, .28, -.52, .42, 2.2), (9.80, .19, -.44, .34, 2.1),
      (10.90, .11, -.24, .22, 2.0)]


def loft(tablo, d=0.0, n=140, seg=96):
    """d: yuzeyden iceri (+) / disari (-) otelenmis kopya"""
    return govde([(X(s), w*S - d, a*S + d, b*S - d, e) for s, w, a, b, e in tablo], n, seg)


GOV = loft(ST)
KT = [(2.55, .20, .15, .50, 2.1), (2.9, .31, .15, .76, 2.1), (3.3, .36, .15, 1.00, 2.1), (3.9, .39, .15, 1.20, 2.1),
      (4.6, .40, .15, 1.28, 2.1), (5.3, .39, .15, 1.20, 2.1), (5.9, .36, .15, 1.05, 2.1), (6.5, .28, .15, .84, 2.1),
      (6.9, .14, .15, .62, 2.1)]
KAB = loft(KT, 0, 110, 72)
# kanopi cerceveleri (kabarik)
serit_x = lambda s0, s1: box([X(s1), -30, -30], [X(s0), 30, 40])
cerceve = union([loft(KT, -0.4, 110, 72) ^ serit_x(a, b) for a, b in ((4.50, 4.66),)])
FIN_P = [(6.7, .45), (7.8, .66), (9.30, 1.30), (9.55, 1.86), (10.35, 1.86), (10.52, .15), (9.6, .05), (7.0, .30)]
FIN = prism_xz(xz(FIN_P), -1.2, 1.2)
VEN = prism_xz(xz([(7.2, -.50), (7.75, -.90), (8.35, -.88), (8.45, -.40)]), -1.2, 1.2)
# cene hava alagi: kabarik kanal + on agzi
CENE = loft([(.75, .23, -.72, -.30, 3.0), (1.20, .28, -.90, -.40, 3.0), (1.70, .27, -.92, -.55, 2.8),
             (2.40, .14, -.87, -.62, 2.5)], 0, 50, 48)
AGIZ = loft([(.70, .17, -.66, -.47, 3.0), (.92, .14, -.66, -.50, 3.0)], 0, 4, 40)
anten = prism_xz(xz([(5.55, -.70), (5.72, -1.00), (5.85, -1.00), (5.90, -.70)]), -.45, .45)


def egzoz(k):
    a, b = np.array((X(.98), k*.30*S, .02*S)), np.array((X(1.42), k*.56*S, -.05*S))
    u = (b - a)/np.linalg.norm(b - a)
    dolu = hull(ball(a, .12*S), cyl(b - u*.3, b, .125*S, .125*S))
    return dolu, cyl(b - u*2.6, b + u, .085*S)


# ------------------------------------------------------------ kanat (yerel: alt yuz z=0)
def kesit(y, sle, veter, t):
    return (X(sle), veter*S, y*S, 0.0, t*S)


KANAT_K = [kesit(.42, 3.45, 2.07, .36), kesit(4.60, 3.45, 1.09, .12), kesit(4.82, 3.46, 1.03, .10),
           kesit(4.92, 3.50, .92, .092), kesit(4.98, 3.62, .72, .09)]
SOL_YEREL = kanat(KANAT_K)
# kanatcik ve flap ayrim cizgileri (yalniz ust yuz, 0.25 derin)
kabuk = SOL_YEREL.translate([0, 0, .1]) - SOL_YEREL.translate([0, 0, -0.25])
oluk = union([ust_cizgi([(5.00, .50), (4.66, 2.70)], .4), ust_cizgi([(4.66, 2.70), (4.19, 4.50)], .4),
              ust_cizgi([(5.00, .50), (5.55, .50)], .4), ust_cizgi([(4.66, 2.70), (5.00, 2.72)], .4),
              ust_cizgi([(4.62, 2.82), (4.96, 2.84)], .4), ust_cizgi([(4.19, 4.50), (4.55, 4.52)], .4),
              ust_cizgi([(3.62, .50), (3.62, 4.55)], .4),
              ust_cizgi([(4.05, 1.0), (4.05, 1.9), (4.45, 1.9), (4.45, 1.0), (4.05, 1.0)], .4)])
oluk = oluk + union(
    [ust_cizgi([(s_ - .09, y_), (s_ + .09, y_)], .45) for s_, y_ in ((4.92, 1.0), (4.80, 1.8), (4.53, 3.2), (4.32, 4.0))]
    + [ust_cizgi([(3.75, 4.86), (3.50, 4.86)], .4), ust_cizgi([(3.80, .75), (4.75, .75)], .4)]
    + [ust_cizgi([(3.88 + .09*np.cos(t), 3.0 + .09*np.sin(t)) for t in np.linspace(0, 2*np.pi, 13)], .4)])
oluk = oluk + ust_nokta([((3.80, .9), (3.80, 4.4)), ((3.85, 1.25), (4.65, 1.25)), ((3.85, 2.35), (4.50, 2.35)),
                         ((3.80, 3.45), (4.20, 3.45)), ((3.80, 4.3), (4.05, 4.3))])
SOL_YEREL = SOL_YEREL - (kabuk ^ oluk)
alt_kabuk = SOL_YEREL.translate([0, 0, -.1]) - SOL_YEREL.translate([0, 0, .25])
SOL_YEREL = SOL_YEREL - (alt_kabuk ^ union([ust_cizgi([(5.00, .50), (4.66, 2.70)], .45), ust_cizgi([(4.66, 2.70), (4.19, 4.50)], .45),
                                            ust_cizgi([(5.00, .50), (5.55, .50)], .45), ust_cizgi([(4.66, 2.70), (5.00, 2.72)], .45)]))
PITOT = box([X(3.45) - 2.0, 3.2*S - .4, 0], [X(3.45) + 3.2, 3.2*S + .4, .7])


def kanada_tasi(m, k):
    """yerel kanat cercevesinden ucaga; k=+1 sol, -1 sag"""
    q = turn(m, (1, 0, 0), DIH).translate([0, 0, ZW])
    return q if k > 0 else q.mirror([0, 1, 0])


def yon(v, k):
    d = rot((1, 0, 0), DIH) @ np.array(v, float)
    d[1] *= k
    return d


def yer(p, k):
    q = rot((1, 0, 0), DIH) @ np.array(p, float) + [0, 0, ZW]
    q[1] *= k
    return q


def pad_kesit(y):
    return profil(X(3.45) + .5, 2.07*S + 1.0, y, -1.3, .36*S + 1.9)


govde_tam = GOV + KAB + cerceve + CENE + FIN + VEN + anten + egzoz(1)[0] + egzoz(-1)[0]
for k in (1, -1):
    kes = hull_pts(profil(X(3.45), 2.07*S, Y0, 0.0, .36*S) + profil(X(3.45), 2.07*S, 30.0, 0.0, .36*S))
    govde_tam = govde_tam - kanada_tasi(kes, k)
    govde_tam = govde_tam + kanada_tasi(hull_pts(pad_kesit(0.0) + pad_kesit(Y0)), k)
govde_tam = govde_tam - AGIZ - egzoz(1)[1] - egzoz(-1)[1]
# govde panel ve kapak cizgileri
kabuk = loft(ST, -.1) - loft(ST, .32)
halka = lambda s: box([X(s) - .22, -30, -30], [X(s) + .22, 30, 30])
burun_boya = box([X(2.5), -30, -.90*S], [X(.7), 30, -.22*S]) + box([X(2.28), -30, -.14*S], [X(1.5), 30, .44*S])
oluk = union([halka(1.45) - burun_boya, halka(2.32) - burun_boya, halka(8.95),
              yan_cizgi([(7.02, -.22), (7.62, -.22), (7.62, .20), (7.02, .20), (7.02, -.22)], .4),
              yan_cizgi([(8.05, -.20), (8.30, -.20)], .4), yan_cizgi([(8.05, -.04), (8.30, -.04)], .4),
              yan_cizgi([(3.0, .22), (6.5, .30)], .4),
              yan_cizgi([(5.95 + .08*np.cos(t), -.12 + .17*np.sin(t)) for t in np.linspace(0, 2*np.pi, 17)], .4)]
             + [yan_cizgi([(a_, -.36), (a_ + .06, -.47)], .4) for a_ in (5.45, 5.59, 5.73)])
# cerceve ek yerleri, servis kapaklari, percinler
oluk = oluk + union([yan_cizgi([(a_, z0), (a_, z1)], .4) for a_, z0, z1 in
                     ((3.05, -.75, -.22), (5.75, -.45, .48), (7.02, -.50, -.26), (7.02, .24, .45), (8.00, -.45, .30), (9.45, -.32, .10))])
oluk = oluk + union([yan_kutu(3.22, 3.55, -.50, -.28), yan_kutu(4.90, 5.28, -.44, -.27), yan_kutu(5.98, 6.34, -.02, .16),
                     yan_kutu(8.45, 8.80, -.27, -.09), yan_kutu(2.55, 2.90, -.52, -.36)])
oluk = oluk + yan_nokta([((3.13, -.72), (3.13, -.55)), ((5.83, -.42), (5.83, .42)), ((7.11, -.45), (7.11, -.30)),
                         ((7.11, .28), (7.11, .40)), ((8.09, -.40), (8.09, .26)), ((8.87, -.36), (8.87, .22)),
                         ((9.54, -.28), (9.54, .06)), ((6.05, -.38), (7.90, -.33)), ((2.45, -.62), (3.00, -.62))])

def boya_alani(x0, x1, z0, z1, y0=-30, y1=30):
    return box([x0, y0, z0], [x1, y1, z1])


# boyali isaretlerin icinden oluk ve percin gecmesin: ay yildiz, uyari ucgenleri, imza (yalniz sol)
temiz = union([boya_alani(X(9.98) - 2.5, X(9.98) + 3.8, 1.63*S - 2.5, 1.63*S + 2.5, -30, 0),
               boya_alani(X(9.98) - 3.8, X(9.98) + 2.5, 1.63*S - 2.5, 1.63*S + 2.5, 0, 30)]
              + [boya_alani(X(u_ + .24) - .3, X(u_) + .3, .24*S - .3, .42*S + .3) for u_ in (3.55, 5.05)]
              + [boya_alani(X(5.45) - 12.7, X(5.45) + .4, .22*S - .2, .22*S + 3.0, 0, 30)])
govde_tam = govde_tam - (kabuk ^ (oluk - temiz))
# motor kaportasi: ust ayrim cizgileri, menteseler, havalandirma izgarasi
ust_kabuk = kabuk ^ box([-999, -30, 0], [999, 30, 30])
oluk = union([ust_cizgi([(1.50, k*.17), (2.28, k*.19)], .4) for k in (1, -1)]
             + [ust_cizgi([(a_, k*.11), (a_, k*.23)], .45) for a_ in (1.62, 2.12) for k in (1, -1)]
             + [ust_cizgi([(a_, -.11), (a_, .11)], .45) for a_ in (1.78, 1.90, 2.02)])
govde_tam = govde_tam - (ust_kabuk ^ oluk)
# kanopi alt cercevesi
kab_kabuk = loft(KT, -.1, 110, 72) - loft(KT, .3, 110, 72) - GOV
govde_tam = govde_tam - (kab_kabuk ^ yan_cizgi([(2.9, .575), (3.5, .625), (4.5, .665), (5.6, .725), (6.5, .79)], .4))
# sirt anteni ve burun ustu isigi
SIRT_ANTENI = xz([(7.00, .40), (7.50, .40), (7.52, .86), (7.38, .86)])
govde_tam = govde_tam + prism_xz(SIRT_ANTENI, -.5, .5)
govde_tam = govde_tam + (ball((X(2.36), 0, .49*S), .8, 24) - GOV)
# dumen mensesi ve trim
fin_kabuk = prism_xz(xz(FIN_P), -1.5, 1.5) - box([-999, -.9, -99], [999, .9, 99]) - loft(ST, -.1)
govde_tam = govde_tam - (fin_kabuk ^ union([yan_cizgi([(9.82, .28), (10.00, 1.86)]),
                                            yan_cizgi([(10.02, .75), (10.32, .75)], .4),
                                            yan_cizgi([(9.62, 1.66), (10.24, 1.66)], .4),
                                            yan_cizgi([(9.56, 1.79), (10.28, 1.79)], .4), yan_cizgi([(8.30, .58), (9.50, .62)], .4)]
                                           + [yan_cizgi([(9.78 + .12*(z_ - .3), z_), (9.96 + .12*(z_ - .3), z_)], .45)
                                              for z_ in (.48, .60, 1.48)]
                                           + [yan_nokta([((9.66, .36), (9.70, .66))])]) - temiz)

# ------------------------------------------------------------ yatay kuyruk (tek parca)
ZS, TS = -1.1, 2.3
yk = lambda y, sle, ste, t: (X(sle), (ste - sle)*S, y*S, ZS, t)
STAB = kanat([yk(0, 9.75, 11.05, TS), yk(2.10, 9.98, 10.66, 1.35), yk(2.30, 10.12, 10.60, 1.2)])
STAB = STAB + STAB.mirror([0, 1, 0])
kabuk = STAB.translate([0, 0, .1]) - STAB.translate([0, 0, -0.25])
oluk = union([ust_cizgi([(10.62, k*.25), (10.34, k*2.12)], .4) + ust_cizgi([(10.34, k*2.12), (10.62, k*2.12)], .4)
              for k in (1, -1)])
oluk = oluk + union([ust_cizgi([(s_ - .08, k*y_), (s_ + .08, k*y_)], .45)
                     for s_, y_ in ((10.56, .6), (10.45, 1.35), (10.37, 1.95)) for k in (1, -1)]
                    + [ust_cizgi([(10.92, k*.66), (10.70, k*.66), (10.66, k*1.20), (10.88, k*1.20)], .4) for k in (1, -1)])
oluk = oluk + ust_nokta([((10.02, k*.75), (10.45, k*.75)) for k in (1, -1)] + [((10.10, k*1.55), (10.34, k*1.55)) for k in (1, -1)])
STAB = STAB - (kabuk ^ oluk)

# ------------------------------------------------------------ pervane (spinner ucu x=0)
XP = X(.55)
a = np.linspace(0, 2*np.pi, 56, endpoint=False)
fr = np.linspace(0, 1, 16)
rr = pchip(np.array([0, .25, .5, .72, .88, 1.0]), np.array([.275, .268, .235, .175, .10, .02]), fr)
spin = [np.column_stack([np.full(56, XP - f*XP), r*S*np.cos(a), r*S*np.sin(a)]) for f, r in zip(fr, rr)]
PERVANE = union([hull_pts(np.vstack(p)) for p in zip(spin, spin[1:])])
zz = np.array([2.0, 4.5, 8.0, 11.0, 13.5, 15.4, 16.3, 16.7])
on_k = pchip(zz, np.array([-.8, -1.2, -1.45, -1.35, -1.15, -.95, -.7, -.3]), np.linspace(2, 16.7, 30))
ar_k = pchip(zz, np.array([.8, 1.0, 1.35, 1.45, 1.35, 1.1, .8, .3]), np.linspace(2, 16.7, 30))
zi = np.linspace(2, 16.7, 30)
pala = prism_yz(list(zip(on_k, zi)) + list(zip(ar_k, zi))[::-1], XP, XP + 1.2)
for i in range(5):
    PERVANE = PERVANE + turn(pala, (1, 0, 0), 72*i)
PERVANE = PERVANE - (cyl([XP + 1.5, 0, 0], [XP + 1.95, 0, 0], 6) - cyl([XP + 1.4, 0, 0], [XP + 2.05, 0, 0], .262*S - .28))
PERVANE = PERVANE - (cyl([XP + 2.4, 0, 0], [XP + 2.9, 0, 0], 6) - cyl([XP + 2.3, 0, 0], [XP + 3.0, 0, 0], 3.3))


# ------------------------------------------------------------ inis takimlari (yandan profil, duz basilir)
def daire(x, z, r):
    return CrossSection.circle(r, 56).translate([x, z])


def teker(m, x, zc, r, y0, y1):
    """iki yuze jant cukuru"""
    jant = cyl([x, 0, zc], [x, 1, zc], r*.52) - cyl([x, -1, zc], [x, 2, zc], r*.22)
    for y in (y0, y1 - .4):
        m = m - jant.scale([1, .4, 1]).translate([0, y, 0])
    for a_ in np.linspace(0, 2*np.pi, 5, endpoint=False):        # jant delikleri
        px, pz = x + .37*r*np.cos(a_), zc + .37*r*np.sin(a_)
        for y in (y0 - .1, y1 - .65):
            m = m - cyl([px, y, pz], [px, y + .75, pz], .27, seg=12)
    lastik_iz = cyl([x, 0, zc], [x, 1, zc], r*.76, seg=48) - cyl([x, -1, zc], [x, 2, zc], r*.76 - .4, seg=48)
    for y in (y0 - .75, y1 - .25):
        m = m - lastik_iz.translate([0, y, 0])
    return m


xz_e = lambda c, y0, y1: c.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])

# burun: dikme, kirma kolu, teker
xn = X(1.75)
zbn = -.855*S
rn = .22*S
zn = ZEMIN + rn
c = (cs([(xn - 1.8, zbn + .7), (xn + 1.8, zbn + .7), (xn + 1.0, zbn - 3.0), (xn + 1.1, zn), (xn - 1.1, zn), (xn - 1.0, zbn - 3.0)])
     + cs([(xn - 1.0, zbn - 3.2), (xn - 3.0, zbn - 5.4), (xn - 1.0, zbn - 7.2)]) + daire(xn, zn, rn))
c = c - cs([(xn - 1.0, zbn - 4.2), (xn - 1.9, zbn - 5.3), (xn - 1.0, zbn - 6.2)])
BURUN = teker(xz_e(c, -1.3, 1.3), xn, zn, rn, -1.3, 1.3) - govde_tam


def ana_takim(k, kal):
    """k: +1 sol, -1 sag. Yerel kanat cercevesinde; dis yuz duz (tablaya gelir)."""
    xg, yg = X(4.35), 1.45*S
    dis = yg + 1.7
    zc = (ZEMIN + .28*S - ZW - yg*np.sin(np.radians(DIH))) / np.cos(np.radians(DIH))
    r = .28*S
    c = (cs([(xg - 2.7, 0), (xg + 2.7, 0), (xg + 1.3, -7.0), (xg + 1.2, zc), (xg - 1.2, zc), (xg - 1.3, -7.0)])
         + cs([(xg - 1.2, -8.5), (xg - 3.4, -11.0), (xg - 1.2, -13.0)]) + daire(xg, zc, r))
    m = xz_e(c, dis - kal, dis)
    kapak = prism_xz([(xg - 3.4, -.35), (xg + 3.4, -.35), (xg + 2.9, -6.5), (xg + 1.9, -10.0), (xg - 2.4, -10.0)],
                     dis - 1.2, dis)
    m = teker(m + kapak, xg, zc, r, dis - kal, dis)
    cz = cizgi([(xg - 2.0, -1.6), (xg + 2.0, -1.6), (xg + 1.4, -8.6), (xg - 1.6, -8.6), (xg - 2.0, -1.6)], .4)
    m = m - xz_e(cz, dis - .3, dis + .1)          # kapak cizgisi
    return kanada_tasi(m, k), (xg, yg, zc)


INIS_SOL, _ = ana_takim(1, 2.9)
INIS_SAG, _ = ana_takim(-1, 3.4)

# ------------------------------------------------------------ stand (ucak uc tekeri uzerinde, yatay)
YUVA_D = 1.2                                  # tekerlek yuvasi derinligi
H0 = ZEMIN + YUVA_D                           # taban ust yuzu
TABAN = taban("HÜRKUŞ-II", 92.0, 58.0).translate([X(4.3), 0, H0])
for teker_, k in ((BURUN, 0), (INIS_SOL, 1), (INIS_SAG, -1)):
    # yuva dibi tekerin oturdugu yuze paralel (ana tekerler kanatla birlikte dihedral kadar yatik)
    R_ = rot((1, 0, 0), k*DIH)
    ic_ = xf(teker_, mat(R_.T))
    z0 = ic_.bounding_box()[2]
    b_ = xf(teker_ ^ box([-999, -999, -999], [999, 999, H0]), mat(R_.T)).bounding_box()     # yuvaya giren kisim
    TABAN = TABAN - xf(box([b_[0] - BOSLUK, b_[1] - BOSLUK, z0], [b_[3] + BOSLUK, b_[4] + BOSLUK, z0 + 6]), mat(R_))

# ------------------------------------------------------------ parcalar ve gecmeler
SOL, SAG, KAMA = "1_govde_sol", "2_govde_sag", "3_govde_kamalari"
P = {
    SOL: govde_tam ^ box([-999, 0, -999], [999, 999, 999]),
    SAG: govde_tam ^ box([-999, -999, -999], [999, 0, 999]),
    KAMA: Manifold(),
    "4_kanat_sol": kanada_tasi(SOL_YEREL + PITOT, 1),
    "5_kanat_sag": kanada_tasi(SOL_YEREL, -1),
    "6_yatay_kuyruk": STAB,
    "7_pervane": PERVANE,
    "8_burun_takimi": BURUN,
    "9_ana_takim_sol": INIS_SOL,
    "10_ana_takim_sag": INIS_SAG,
    "11_stand_tabani": TABAN,
}
G = []


def kama(ad, s, z, poly, derin):
    """iki yariya da giren ayri kama"""
    o = (X(s), 0, z*S)
    G.append(Gecme(ad + " (sol)", o, (0, 1, 0), (0, 0, 1), poly, derin, [KAMA], [SOL], kok=0.4))
    G.append(Gecme(ad + " (sag)", o, (0, -1, 0), (0, 0, -1), [(-a, b) for a, b in poly][::-1], derin, [KAMA], [SAG], kok=0.4))


kama("on kama (D)", 2.75, -.02, d_kesit(2.5, 1.6), 4.0)
kama("arka kama (pahli kare)", 7.45, .0, dikdortgen(3.8, 3.8, 1.4), 3.5)
# kanat dilleri (pah iki kanatta da on-ust kosede)
for k, ad, g in ((1, "4_kanat_sol", SOL), (-1, "5_kanat_sag", SAG)):
    o = yer((X(4.30), Y0, 0.95), k)
    u = yon((0, -1, 0), k)
    v = np.cross(yon((0, 0, 1), k), u)
    poly = dikdortgen(11.0, 1.8, 1.0)
    if v[0] < 0:
        poly = [(-a, b) for a, b in poly][::-1]
    G.append(Gecme(f"kanat dili {'sol' if k > 0 else 'sag'}", o, u, v, poly, 5.0, [ad], [g]))
G.append(Gecme("yatay kuyruk kamasi", (X(11.0), 0, ZS + TS/2), (1, 0, 0), (0, 1, 0),
               dikdortgen(5.4, TS), 1.29*S, ["6_yatay_kuyruk"], [SOL, SAG], kok=0.3, uc=0.3))
# ust feder yalniz arka yarida: kuyruk bas asagi ya da on-arka ters takilamasin
G.append(Gecme("yatay kuyruk federi", (X(11.0), 0, ZS + TS + .35), (1, 0, 0), (0, 1, 0),
               dikdortgen(1.6, 1.2), .62*S, ["6_yatay_kuyruk"], [SOL, SAG], kok=0.3, uc=0.3))
G.append(Gecme("pervane mili (D)", (XP, 0, 0), (1, 0, 0), (0, 0, 1), d_kesit(1.65, 1.15), 4.0,
               [SOL, SAG], ["7_pervane"], kok=0.8))
G.append(Gecme("burun takimi", (xn, 0, zbn), (0, 0, 1), (1, 0, 0), dikdortgen(3.6, 2.6, 1.6), 4.0,
               ["8_burun_takimi"], [SOL, SAG], kok=1.2))
for k, ad, kanad, poly, kal in ((1, "9_ana_takim_sol", "4_kanat_sol", dikdortgen(4.4, 2.6, .9), 2.9),
                                (-1, "10_ana_takim_sag", "5_kanat_sag", dikdortgen(3.2, 3.4, .9), 3.4)):
    merkez = 1.45*S + 1.7 - max(abs(b) for _, b in poly)     # pimin bir yuzu dikmenin dis yuzuyle bir
    o = yer((X(4.35), merkez, 0.0), k)
    G.append(Gecme(f"ana takim {'sol' if k > 0 else 'sag'}", o, yon((0, 0, 1), k), (1, 0, 0), poly, 2.5,
                   [ad], [kanad], kok=1.0))
gecmeleri_uygula(P, G)
KONI = loft(ST + [(11.02, .045, -.09, .09, 2.0)], 0, 160, 96)
P["6_yatay_kuyruk"] = P["6_yatay_kuyruk"] - (box([-999, -2.9, -99], [X(10.6), 2.9, 99]) - KONI)

# ------------------------------------------------------------ boya (yalniz renkli dosyalar icin)
KIRMIZI, BEYAZ, CAM, SIYAH, GUMUS, ANTRASIT = "kirmizi", "beyaz", "cam", "siyah", "gumus", "antrasit"
MAVI = "mavi"
renkler = {MAVI: (0.012, 0.16, 0.55), KIRMIZI: (0.42, 0.0015, 0.004), BEYAZ: (0.82, 0.82, 0.81), CAM: (0.03, 0.06, 0.10),
           SIYAH: (0.012, 0.012, 0.013), GUMUS: (0.52, 0.53, 0.55), ANTRASIT: (0.035, 0.037, 0.04)}


def yan(pts):
    """yandan izdusum maskesi (s,z), iki yan yuz"""
    m = prism_xz(xz(pts), 2.4, 40)
    return m + m.mirror([0, 1, 0])


def serit(egri, kal):
    s = np.linspace(egri[0][0], egri[-1][0], 60)
    z = pchip(*np.array(egri).T, s); k = np.interp(s, [p[0] for p in egri], kal)
    return yan(list(zip(s, z + k/2)) + list(zip(s, z - k/2))[::-1])


beyaz = serit([(2.65, -.27), (3.0, -.14), (3.6, .04), (4.6, .00), (5.6, -.16), (6.4, -.30)], [.03, .08, .13, .11, .08, .03])
beyaz = beyaz + serit([(5.2, -.54), (6.6, -.42), (7.8, -.28), (9.0, -.10), (9.7, .0)], [.02, .07, .09, .07, .02])
for k in (1, -1):
    for metin, s0, s1, z, boy, ic in (("06", 2.95, 2.30, .02, 3.6, 2.4), ("26-06", 9.85, 8.60, .72, 3.6, .6),
                                      ("TUS-A019", 9.90, 9.20, 14.05/S, 1.1, .6)):
        c, g = yazi(metin, boy, .15)
        q = c.extrude(30.0)
        orta = X((s0 + s1)/2)
        if k > 0:     # sol yandan okunur: yazi -X yonunde ilerler
            beyaz = beyaz + xf(q, [[-1, 0, 0, orta + g/2], [0, 0, 1, ic], [0, 1, 0, z*S]])
        else:
            beyaz = beyaz + xf(q, [[1, 0, 0, orta - g/2], [0, 0, -1, -ic], [0, 1, 0, z*S]])
# kopek baligi agzi: onde yuksek, arkaya sivrilip yukari kivrilir
def egri_sz(s_, z_, n=60):
    q = np.linspace(s_[0], s_[-1], n)
    return q, pchip(np.array(s_), np.array(z_), q)


AG_UST = ([.76, 1.00, 1.40, 1.90, 2.47], [-.31, -.24, -.23, -.26, -.30])
AG_ALT = ([.76, .98, 1.35, 1.75, 2.12, 2.47], [-.70, -.83, -.85, -.74, -.55, -.30])
au, al = egri_sz(*AG_UST), egri_sz(*AG_ALT)
AGIZ_P = list(zip(*au)) + list(zip(*al))[::-1][1:-1]
agiz2 = cs(xz(AGIZ_P))
ic2 = agiz2.offset(-.45, JoinType.Round)
zu_ = lambda s_: float(np.interp(s_, *au))
za_ = lambda s_: float(np.interp(s_, *al))


def dis(s0, gen, kenar, yon_):
    """kavisli sivri dis; ucu geriye yatik. yon_: -1 ust dudaktan asagi, +1 alt dudaktan yukari"""
    z0, z1 = kenar(s0) - yon_*.03, kenar(s0 + gen) - yon_*.03
    L = .47*(zu_(s0 + gen/2) - za_(s0 + gen/2))
    u = yon_*L
    return cs(xz([(s0, z0), (s0 + .45*gen, z0 + .55*u), (s0 + .92*gen, (z0 + z1)/2 + u),
                  (s0 + .80*gen, (z0 + z1)/2 + .48*u), (s0 + gen, z1)]))


disler = [dis(s0, g, zu_, -1) for s0, g in ((.86, .27), (1.16, .28), (1.47, .27), (1.77, .24), (2.04, .19))]
disler += [dis(s0, g, za_, 1) for s0, g in ((.84, .24), (1.10, .27), (1.40, .27), (1.70, .23), (1.95, .18))]
siyah_ag = ic2
for d_ in disler:
    siyah_ag = siyah_ag - d_


def yanlar(c):
    """2B (X,z) kesiti iki yan yuze"""
    m = c.extrude(37.6).rotate([90, 0, 0]).translate([0, 40, 0])
    return m + m.mirror([0, 1, 0])


beyaz = beyaz + yanlar(agiz2)
agiz_ic = yanlar(siyah_ag)
# goz: egzozun arkasinda, one egik kas
AK_P = [(1.57, .00), (1.74, .14), (2.13, .29), (2.17, .13), (2.02, -.04), (1.78, -.08)]
ak = cs(xz(AK_P))
kas = cs(xz([(1.55, .02), (2.14, .31), (2.24, .40), (1.90, .33), (1.55, .08)]))
cevre = ak.offset(.6, JoinType.Round) + kas
goz_cevre = yanlar(cevre - ak)
beyaz = beyaz + yanlar(ak)
merkez2 = CrossSection.circle(1.55, 48).translate([X(1.86), .065*S])
bebek = CrossSection.circle(.75, 32).translate([X(1.84), .065*S])
goz_iris = yanlar(merkez2 ^ ak)
goz_bebek = yanlar(bebek ^ ak)
# akrep armasi (dikey kuyruk, ay yildizin altinda): kiskaclar yukarida, kivrik kuyruk asagida one dogru
bx, bz = X(9.585), 1.25*S + .75


def firca(pts, kal):
    daire_ = [CrossSection.circle(k_/2, 24).translate([bx + a_, bz + b_]) for (a_, b_), k_ in zip(pts, kal)]
    c_ = CrossSection.batch_hull(daire_[0:2])
    for q_, r_ in zip(daire_[1:], daire_[2:]):
        c_ = c_ + CrossSection.batch_hull([q_, r_])
    return c_


akrep = CrossSection.circle(1.0, 32).scale([.95, .8]).translate([bx, bz + .45])
for k_ in (1, -1):
    akrep = akrep + firca([(k_*.5, .7), (k_*1.7, 1.15), (k_*2.2, 2.0), (k_*1.9, 2.75), (k_*1.1, 2.9)], [.6, .75, .95, .6, .2])
    akrep = akrep + firca([(k_*1.9, 2.0), (k_*1.1, 2.05), (k_*.85, 2.4)], [.45, .35, .2])
    for b_, u_ in ((.75, 1.1), (.2, .1), (-.35, -.8)):
        akrep = akrep + firca([(k_*.6, b_), (k_*2.3, u_)], [.36, .32])
akrep = akrep + firca([(0, .2), (0, -.9), (.15, -1.6), (.75, -2.05), (1.5, -1.95), (1.85, -1.4), (1.5, -1.05)],
                      [.95, .85, .8, .8, .75, .6, .2])
akrep_m = akrep.extrude(8).rotate([90, 0, 0])
beyaz = beyaz + akrep_m + akrep_m.translate([0, 8, 0])
# "K. Ataturk" imzasi: sol yanda arka camin altinda (cizgiler: en 0..12.3, boy 0..2.6 mm; soldan okunur)
IMZA = [[(.1, .2), (.55, 2.5)], [(1.6, 2.3), (.45, 1.2), (1.35, .25)], [(1.75, .35), (1.85, .45)],
        [(2.1, .25), (3.25, 2.6), (3.35, .3)], [(2.45, 1.0), (3.3, 1.05)],
        [(3.95, 2.1), (3.75, .45), (4.1, .3), (4.45, .7)], [(3.55, 1.45), (4.35, 1.55)],
        [(5.1, 1.0), (4.65, .9), (4.55, .4), (4.9, .35), (5.15, 1.05), (5.15, .35), (5.5, .6)],
        [(5.9, 1.9), (5.75, .4), (6.05, .3), (6.35, .65)], [(5.55, 1.3), (6.3, 1.4)],
        [(6.5, 1.1), (6.45, .45), (6.75, .3), (7.05, 1.05), (7.05, .35), (7.35, .55)],
        [(6.6, 1.55), (6.68, 1.62)], [(6.95, 1.6), (7.03, 1.67)],
        [(7.45, .3), (7.5, 1.1), (7.55, .8), (7.85, 1.1), (8.0, 1.0)],
        [(8.25, 2.4), (8.15, .3)], [(8.95, 1.25), (8.2, .75), (8.9, .25), (9.3, .35)]]
KAYDIR = [0, 0, .15, .45, .45, .8, .8, 1.25, 1.55, 1.55, 2.0, 2.0, 2.0, 2.45, 2.85, 2.85]     # harf arasi
IMZA = [[(a_ + d_, b_) for a_, b_ in yol] for yol, d_ in zip(IMZA, KAYDIR)]
ix_, iz_ = X(5.45), .22*S
imza = None
for yol in IMZA:
    c_ = cizgi([(ix_ - a_, iz_ + b_) for a_, b_ in yol], .3)
    imza = c_ if imza is None else imza + c_
beyaz = beyaz + imza.extrude(30).rotate([90, 0, 0]).translate([0, 30, 0])      # yalniz sol yan
for u_ in (3.55, 5.05):
    beyaz = beyaz + (yan([(u_, .42), (u_ + .24, .42), (u_ + .12, .24)]) - yan([(u_ + .07, .38), (u_ + .17, .38), (u_ + .12, .31)]))
# kuyrukta ay yildiz: iki yuzde de disaridan bakinca duz okunur
cx, cz, R = X(9.98), 1.63*S, 2.1
ay = CrossSection.circle(R, 48).translate([cx, cz]) - CrossSection.circle(R*.8, 48).translate([cx + R*.25, cz])
yld = cs([(cx + R*1.12 + (R*.5 if i % 2 == 0 else R*.19)*np.cos(np.radians(180 + 36*i)),
           cz + (R*.5 if i % 2 == 0 else R*.19)*np.sin(np.radians(180 + 36*i))) for i in range(10)])
bayrak = (ay + yld).extrude(8).rotate([90, 0, 0])                   # y -8..0: sag yuz
sol_b = (ay + yld).mirror([1, 0]).translate([2*cx, 0]).extrude(8).rotate([90, 0, 0]).translate([0, 8, 0])
beyaz = beyaz + bayrak + sol_b
beyaz = beyaz + (prism_xz(SIRT_ANTENI, -.6, .6) ^ box([-999, -9, .40*S + 2.6], [999, 9, 99]))
halka2 = (CrossSection.circle(.27*S, 48) - CrossSection.circle(.17*S, 48)) + CrossSection.circle(.08*S, 24)
h = halka2.translate([X(6.75), .02*S]).extrude(40).rotate([90, 0, 0])
beyaz = beyaz + h.translate([0, 42, 0]) + h.translate([0, -2, 0])
beyaz = beyaz + (VEN ^ box([-999, -9, -99], [999, 9, -.55*S]))
sc_ = np.linspace(2.5, 6.6, 90)
alt = pchip(np.array([2.5, 2.9, 3.5, 4.5, 5.6, 6.6]), np.array([.58, .62, .67, .71, .77, .84]), sc_)
cam = loft(KT, -.1, 110, 72) ^ prism_xz(xz(list(zip(sc_, alt)) + [(6.35, 1.6), (2.5, 1.6)]), -20, 20)
cam = cam - loft(KT, .9, 60, 48)
cam = cam - serit_x(4.50, 4.66)
KOKPIT, SARI, YESIL, ISIK = "kokpit", "sari", "yesil", "isik"
renkler.update({KOKPIT: (0.075, 0.095, 0.115), SARI: (0.75, 0.52, 0.02), YESIL: (0.01, 0.35, 0.08), ISIK: (0.8, 0.02, 0.01)})


def plaka(s0, s1, z0, z1):
    return yan([(s0, z0), (s1, z0), (s1, z1), (s0, z1)])


# cam altinda koltuk ve gosterge paneli golgeleri
koltuk = lambda s_: yan([(s_, .62), (s_ + .34, .62), (s_ + .46, 1.00), (s_ + .46, 1.15), (s_ + .24, 1.15), (s_ + .14, .94), (s_, .88)])
kokpit = koltuk(3.86) + koltuk(5.42) + yan([(3.00, .62), (3.46, .64), (3.46, .90), (3.22, .88)])
kokpit = kokpit + yan([(4.74, .68), (5.10, .70), (5.10, 1.02), (4.90, .98)])
plaka_b = plaka(4.84, 5.00, -.22, -.16) + plaka(4.92, 5.06, -.36, -.30) + plaka(6.02, 6.16, -.42, -.37)
plaka_s = plaka(5.14, 5.27, -.21, -.14) + plaka(3.30, 3.44, -.40, -.34)
isik = box([X(3.78), 4.86*S, -1], [X(3.40), 5.02*S, 6])
uclar = box([-999, 4.62*S, -99], [999, 999, 99]) + box([-999, -999, -99], [999, -4.62*S, 99])
stab_uc = box([-999, 1.90*S, -99], [999, 999, 99]) + box([-999, -999, -99], [999, -1.90*S, 99])
egz = union([cyl((X(1.02), k*.31*S, .02*S), (X(1.50), k*.61*S, -.06*S), .15*S) for k in (1, -1)])
def agiz_boyasi(k):
    a_, b_ = np.array((X(.98), k*.30*S, .02*S)), np.array((X(1.42), k*.56*S, -.05*S))
    u_ = (b_ - a_)/np.linalg.norm(b_ - a_)
    return cyl(b_ - u_*2.7, b_ + u_, .108*S)


egz_ic = agiz_boyasi(1) + agiz_boyasi(-1) + loft([(.68, .19, -.68, -.45, 3.0), (.94, .16, -.68, -.48, 3.0)], 0, 4, 40)
# metal on kenar bantlari
on_kanat = box([X(3.45) - 3.0, .42*S, -2], [X(3.45) + 4, 4.62*S, 12])
stab_on = prism_xy([(X(9.75) - 2.2, 0), (X(9.75) + 4, 0), (X(9.98) + 4, 2.1*S), (X(9.98) - 2.0, 2.1*S)], -9, 9)
stab_on = stab_on + stab_on.mirror([0, 1, 0])
lastik = cyl([xn, -3, zn], [xn, 3, zn], rn + .1) - cyl([xn, -4, zn], [xn, 4, zn], rn*.55)
_, (xg, yg, zc) = ana_takim(1, 2.9)
tl = cyl([xg, yg - 3, zc], [xg, yg + 3, zc], .28*S + .1) - cyl([xg, yg - 4, zc], [xg, yg + 4, zc], .28*S*.55)
kapak_m = box([xg - 4, yg - 4, -10.2], [xg + 4, yg + 4, -.2])
boya = {
    **{ad_: [(KIRMIZI, None), (SIYAH, egz_ic), (GUMUS, egz), (SIYAH, goz_bebek - egz), (MAVI, goz_iris - egz),
             (SIYAH, goz_cevre - egz), (SIYAH, agiz_ic - egz), (BEYAZ, beyaz - egz), (SARI, plaka_s), (BEYAZ, plaka_b),
             (KOKPIT, cam ^ kokpit), (CAM, cam)] for ad_ in (SOL, SAG)},
    KAMA: [(ANTRASIT, None)],
    "4_kanat_sol": [(KIRMIZI, None), (ISIK, kanada_tasi(isik, 1)), (BEYAZ, uclar), (GUMUS, kanada_tasi(on_kanat, 1))],
    "5_kanat_sag": [(KIRMIZI, None), (YESIL, kanada_tasi(isik, -1)), (BEYAZ, uclar), (GUMUS, kanada_tasi(on_kanat, -1))],
    "6_yatay_kuyruk": [(KIRMIZI, None), (BEYAZ, stab_uc), (GUMUS, stab_on)],
    "7_pervane": [(GUMUS, None), (BEYAZ, box([-99, -99, -99], [99, 99, 99]) - cyl([-99, 0, 0], [99, 0, 0], 15.0)),
                  (SIYAH, box([-99, -99, -99], [99, 99, 99]) - cyl([XP - 2, 0, 0], [2, 0, 0], .29*S))],
    "8_burun_takimi": [(GUMUS, None), (SIYAH, lastik)],
    "9_ana_takim_sol": [(GUMUS, None), (SIYAH, kanada_tasi(tl, 1)), (BEYAZ, kanada_tasi(kapak_m - tl, 1) ^ box([-999, yg + .5, -999], [999, 999, 999]))],
    "10_ana_takim_sag": [(GUMUS, None), (SIYAH, kanada_tasi(tl, -1)), (BEYAZ, kanada_tasi(kapak_m - tl, -1) ^ box([-999, -999, -999], [999, -yg - .5, 999]))],
    "11_stand_tabani": [(ANTRASIT, None), (BEYAZ, box([-60, -40, -8.4], [60, -29.02, -.4]).translate([X(4.3), 0, H0]))],
}

for ad_ in (SOL, SAG):      # yapistirma yuzu govde rengi kalsin
    boya[ad_].insert(1, (KIRMIZI, box([-999, -.015, -99], [999, .015, 99])))

# yuva icleri govde renginde kalsin (yan boyalar derinlemesine hacim)
for g_ in G:
    ic_ = xf(hull(g_._dilim(-g_.kok - .5, BOSLUK + .35), g_._dilim(g_.derin + .6, BOSLUK + .35)), g_._M())
    for k_ in g_.soket:
        boya[k_].insert(1, (boya[k_][0][0], ic_))

# ------------------------------------------------------------ baski yonleri (montaj -> tabla)
I = np.eye(3)
Rx, Ry = (lambda a: rot((1, 0, 0), a)), (lambda a: rot((0, 1, 0), a))
orient = {
    SOL: Rx(90), SAG: Rx(-90), KAMA: [I, Rx(180)],              # arka, on
    "4_kanat_sol": Rx(-DIH), "5_kanat_sag": Rx(DIH), "6_yatay_kuyruk": I,
    "7_pervane": Ry(-90),
    "8_burun_takimi": Rx(90),
    "9_ana_takim_sol": Rx(-90) @ Rx(-DIH), "10_ana_takim_sag": Rx(90) @ Rx(DIH),
    "11_stand_tabani": I,
}
sira = [SOL, KAMA, SAG, "6_yatay_kuyruk", "4_kanat_sol", "5_kanat_sag", "7_pervane", "8_burun_takimi",
        "9_ana_takim_sol", "10_ana_takim_sag", "11_stand_tabani"]


def etrafinda(R, c):
    c = np.array(c, float)
    return mat(R, c - R @ c).tolist()


gi = {g.ad: g for g in G}
ters = [
    ["sol kanat alt-ust cevrik", "4_kanat_sol", etrafinda(rot(gi["kanat dili sol"].u, 180), gi["kanat dili sol"].o)],
    ["sag kanat sola", "5_kanat_sag", etrafinda(Rx(180), (0, 0, ZW + .95))],
    ["sol kanat saga", "4_kanat_sol", etrafinda(Rx(180), (0, 0, ZW + .95))],
    ["yatay kuyruk ters", "6_yatay_kuyruk", etrafinda(Rx(180), (0, 0, ZS + TS/2))],
    ["sol takim saga", "9_ana_takim_sol", mat(I, gi["ana takim sag"].o - gi["ana takim sol"].o).tolist()],
    ["sag takim sola", "10_ana_takim_sag", mat(I, gi["ana takim sol"].o - gi["ana takim sag"].o).tolist()],
    ["burun takimi 180 donuk", "8_burun_takimi", etrafinda(rot((0, 0, 1), 180), gi["burun takimi"].o)],
    ["kamalar bas asagi", KAMA, etrafinda(Rx(180), (0, 0, 0))],
]
ix = {g.ad: i for i, g in enumerate(G)}
kesitler = [("kanat dili", ix["kanat dili sol"], (1, 0, 0)), ("ön kama", ix["on kama (D) (sol)"], (1, 0, 0)),
            ("arka kama", ix["arka kama (pahli kare) (sag)"], (1, 0, 0)), ("yatay kuyruk", ix["yatay kuyruk kamasi"], (0, 0, 1)),
            ("pervane mili", ix["pervane mili (D)"], (0, 1, 0)), ("burun takımı", ix["burun takimi"], (0, 1, 0)),
            ("ana takım", ix["ana takim sol"], (0, 1, 0))]
patlat = {SOL: [0, 28, 0], SAG: [0, -28, 0], KAMA: [0, 0, 0], "4_kanat_sol": [0, 55, 0], "5_kanat_sag": [0, -55, 0],
          "6_yatay_kuyruk": [-35, 0, 0], "7_pervane": [25, 0, 0], "8_burun_takimi": [8, 0, -22],
          "9_ana_takim_sol": [0, 55, -18], "10_ana_takim_sag": [0, -55, -18],
          "11_stand_tabani": [0, 0, -34]}

if __name__ == "__main__":
    kok = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
    aktar(kok, dict(model="hurkus", parts=P, orient=orient, boyalar=boya, renkler=renkler, gecmeler=G, sira=sira,
                    ters=ters, kesitler=kesitler, patlat=patlat,
                    gorunum=dict(ad="hurkus", merkez=[-76.0, 0.0, -4.0], boy=165.0, egim=0.0, zemin=ZEMIN,
                                 stand=["11_stand_tabani"], dosya="0_hurkus_tamami")))
