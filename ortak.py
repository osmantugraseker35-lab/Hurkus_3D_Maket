"""Ortak yardimcilar: govde/kanat yuzeyleri, gecmeler, yazi, stand ve disa aktarma.
Butun geometri mm cinsindendir. +X burun, +Y sol, +Z yukari."""
import json, os, shutil, struct
import numpy as np
from manifold3d import Manifold, Mesh, CrossSection, JoinType

BOSLUK = 0.13   # gecme boslugu, her yanda
PAH = 0.3       # soket agzi pahi


def box(lo, hi):
    lo, hi = np.array(lo, float), np.array(hi, float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    return Manifold.cube((hi - lo).tolist()).translate(lo.tolist())


def hull(*m):
    return Manifold.batch_hull(list(m))


def hull_pts(p):
    return Manifold.hull_points(np.asarray(p, float))


def mat(R, t=(0, 0, 0)):
    return np.hstack([np.asarray(R, float), np.asarray(t, float).reshape(3, 1)])


def rot(axis, deg):
    a = np.radians(deg)
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s],
                     [y*x*C + z*s, c + y*y*C, y*z*C - x*s],
                     [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])


def xf(m, M):
    return m.transform(np.asarray(M, float).tolist())


def turn(m, axis, deg, at=(0, 0, 0)):
    R = rot(axis, deg); at = np.asarray(at, float)
    return xf(m, mat(R, at - R @ at))


def cyl(p0, p1, r0, r1=None, seg=32):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    r1 = r0 if r1 is None else r1
    d = p1 - p0; L = np.linalg.norm(d); d /= L
    m = Manifold.cylinder(L, r0, r1, seg)
    ax = np.cross([0, 0, 1], d)
    if np.linalg.norm(ax) < 1e-9:
        if d[2] < 0:
            m = m.rotate([180, 0, 0])
    else:
        m = xf(m, mat(rot(ax, np.degrees(np.arccos(np.clip(d[2], -1, 1))))))
    return m.translate(p0.tolist())


def ball(c, r, seg=40):
    return Manifold.sphere(r, seg).translate(list(map(float, c)))


def cs(pts):
    pts = [list(map(float, p)) for p in pts]
    c = CrossSection([pts])
    return c if c.area() > 0 else CrossSection([pts[::-1]])


def prism_xz(pts, y0, y1):
    """yandan gorunus (x,z) poligonu, y0..y1 kalinliginda"""
    return cs(pts).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def prism_xy(pts, z0, z1):
    return cs(pts).extrude(z1 - z0).translate([0, 0, z0])


def prism_yz(pts, x0, x1):
    return xf(cs(pts).extrude(x1 - x0), [[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def union(ms):
    out = Manifold()
    for m in ms:
        out = out + m
    return out


# ------------------------------------------------------------ puruzsuz yuzey
def pchip(x, y, xi):
    """tekduze kubik ara deger (asma yapmaz)"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = np.diff(x); d = np.diff(y) / h
    m = np.zeros_like(y)
    for k in range(1, len(x) - 1):
        if d[k-1] * d[k] > 0:
            w1, w2 = 2*h[k] + h[k-1], h[k] + 2*h[k-1]
            m[k] = (w1 + w2) / (w1/d[k-1] + w2/d[k])
    m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(x, xi, 'right') - 1, 0, len(x) - 2)
    t = (xi - x[i]) / h[i]
    return ((2*t**3 - 3*t**2 + 1)*y[i] + (t**3 - 2*t**2 + t)*h[i]*m[i]
            + (-2*t**3 + 3*t**2)*y[i+1] + (t**3 - t**2)*h[i]*m[i+1])


def govde(st, n=96, seg=72):
    """st: [(x, yari_en, z_alt, z_ust, us), ...] superelips kesitli loft"""
    st = np.array(sorted(st), float)
    xs = np.linspace(st[0, 0], st[-1, 0], n)
    w, zb, zt, e = (pchip(st[:, 0], st[:, k], xs) for k in range(1, 5))
    a = np.linspace(0, 2*np.pi, seg, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    V = []
    for i, x in enumerate(xs):
        y = w[i] * np.sign(c) * np.abs(c)**(2/e[i])
        z = (zt[i] + zb[i])/2 + (zt[i] - zb[i])/2 * np.sign(s) * np.abs(s)**(2/e[i])
        V.append(np.column_stack([np.full(seg, x), y, z]))
    V = np.vstack(V).astype(np.float32)
    F = []
    for i in range(n - 1):
        for j in range(seg):
            p, q = i*seg + j, i*seg + (j+1) % seg
            F += [[p, q, q + seg], [p, q + seg, p + seg]]
    b = (n-1)*seg
    for j in range(1, seg - 1):
        F += [[0, j + 1, j], [b, b + j, b + j + 1]]
    F = np.array(F, np.uint32)
    m = Manifold(Mesh(vert_properties=V, tri_verts=F))
    if m.is_empty() or m.volume() < 0:
        m = Manifold(Mesh(vert_properties=V, tri_verts=F[:, ::-1].copy()))
    assert not m.is_empty() and m.volume() > 0, "loft bozuk"
    return m


def profil(x_le, chord, y, z0, t, tmin=0.5):
    """alti duz kanat kesiti (tablaya yatik basilsin diye)"""
    u = [0, .02, .07, .15, .27, .38, .52, .68, .84, .95, 1.0]
    f = [.30, .50, .72, .89, .99, 1.0, .93, .74, .46, .22, .10]
    uu = (1 - np.cos(np.linspace(0, np.pi, 48)))/2
    ff = pchip(np.array(u, float), np.array(f, float), uu)
    pts = [(x_le - chord*a, y, z0 + max(k*t, tmin)) for a, k in zip(uu, ff)]
    pts += [(x_le - chord*a, y, z0) for a in (1.0, 0.012, 0.0)]
    return pts


def kanat(kesitler):
    """kesitler: [(x_le, veter, y, z0, kalinlik), ...] ardisik kesitler arasi duz yuzey"""
    out = Manifold()
    for a, b in zip(kesitler, kesitler[1:]):
        out = out + hull_pts(profil(*a) + profil(*b))
    return out


# ------------------------------------------------------------ gecmeler
def dikdortgen(a, b, pah=0.0):
    """v yonunde a, w yonunde b; (+v,+w) kosesi pahli (ters takilmasin)"""
    x, y = a/2, b/2
    if pah > 0:
        return [(-x, -y), (x, -y), (x, y - pah), (x - pah, y), (-x, y)]
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


def d_kesit(r, duz, n=32):
    """+v yonunde duzlestirilmis daire (D)"""
    a = np.linspace(0, 2*np.pi, n, endpoint=False)
    return [(min(r*np.cos(t), duz), r*np.sin(t)) for t in a]


class Gecme:
    """poly (v,w) kesitli pim, o noktasindan u yonunde 'derin' kadar sokete girer.
    pim/soket: parca adlari. Iki pim parcasi verilirse pim y=0 duzleminden bolunur."""
    def __init__(self, ad, o, u, v, poly, derin, pim, soket, kok=0.6, uc=0.4):
        u = np.array(u, float); u /= np.linalg.norm(u)
        v = np.array(v, float); v -= u * (v @ u); v /= np.linalg.norm(v)
        self.ad, self.o, self.u, self.v, self.w = ad, np.array(o, float), u, v, np.cross(u, v)
        self.poly, self.derin, self.pim, self.soket, self.kok, self.uc = poly, derin, pim, soket, kok, uc

    def _M(self):
        return mat(np.column_stack([self.v, self.w, self.u]), self.o)

    def _dilim(self, z, off):
        c = cs(self.poly)
        if off:
            c = c.offset(off, JoinType.Miter, 4.0)
        return c.extrude(0.01).translate([0, 0, z])

    def pim_m(self):
        d = self.derin
        m = hull(self._dilim(-self.kok, 0), self._dilim(d - self.uc, 0))
        m = m + hull(self._dilim(d - self.uc, 0), self._dilim(d - 0.01, -0.25))
        return xf(m, self._M())

    def soket_m(self):
        d = self.derin
        m = hull(self._dilim(-self.kok - 0.2, BOSLUK), self._dilim(d + 0.25, BOSLUK))
        m = m + hull(self._dilim(-0.01, BOSLUK + PAH), self._dilim(PAH, BOSLUK))
        return xf(m, self._M())

    def bilgi(self):
        p = np.array(self.poly, float); s = np.ptp(p, axis=0)
        return dict(ad=self.ad, o=self.o.tolist(), u=self.u.tolist(), v=self.v.tolist(),
                    poly=[[float(a), float(b)] for a, b in self.poly], derin=self.derin,
                    pim=self.pim, soket=self.soket, kesit=[round(float(s[0]), 2), round(float(s[1]), 2)],
                    bosluk=BOSLUK)


def gecmeleri_uygula(parcalar, gecmeler):
    for g in gecmeler:
        for k in g.soket:
            parcalar[k] = parcalar[k] - g.soket_m()
    for g in gecmeler:
        for i, k in enumerate(g.pim):
            p = g.pim_m()
            if len(g.pim) > 1:
                p = p ^ (box([-999, 0, -999], [999, 999, 999]) if i == 0 else box([-999, -999, -999], [999, 0, 999]))
            parcalar[k] = parcalar[k] + p


# ------------------------------------------------------------ yazi: Arial Bold konturlari
FONT = r"C:\Windows\Fonts\arialbd.ttf"


class _TTF:
    def __init__(self, yol):
        d = self.d = open(yol, "rb").read()
        n = struct.unpack_from(">H", d, 4)[0]
        self.t = {d[12+16*i:16+16*i].decode(): struct.unpack_from(">I", d, 20+16*i)[0] for i in range(n)}
        self.uzun = struct.unpack_from(">h", d, self.t["head"] + 50)[0]
        self.nh = struct.unpack_from(">H", d, self.t["hhea"] + 34)[0]
        c = self.t["cmap"]
        for i in range(struct.unpack_from(">H", d, c + 2)[0]):
            off = c + struct.unpack_from(">I", d, c + 8 + 8*i)[0]
            if struct.unpack_from(">H", d, off)[0] == 4:
                self.cmap = off
                break

    def u16(self, o):
        return struct.unpack_from(">H", self.d, o)[0]

    def i16(self, o):
        return struct.unpack_from(">h", self.d, o)[0]

    def glif_no(self, ch):
        o, k = self.cmap, ord(ch)
        n = self.u16(o + 6)//2
        for i in range(n):
            son, bas = self.u16(o + 14 + 2*i), self.u16(o + 16 + 2*n + 2*i)
            if bas <= k <= son:
                delta, ro_at = self.u16(o + 16 + 4*n + 2*i), o + 16 + 6*n + 2*i
                ro = self.u16(ro_at)
                if ro == 0:
                    return (k + delta) & 0xFFFF
                g = self.u16(ro_at + ro + 2*(k - bas))
                return (g + delta) & 0xFFFF if g else 0
        raise KeyError(ch)

    def genislik(self, g):
        return self.u16(self.t["hmtx"] + 4*min(g, self.nh - 1))

    def konturlar(self, g):
        lo = self.t["loca"]
        if self.uzun:
            a, b = struct.unpack_from(">II", self.d, lo + 4*g)
        else:
            a, b = 2*self.u16(lo + 2*g), 2*self.u16(lo + 2*g + 2)
        if a == b:
            return []
        o = self.t["glyf"] + a
        nc = self.i16(o)
        p = o + 10
        if nc < 0:                               # bilesik glif (U + noktalar gibi)
            out = []
            while True:
                f, gi = self.u16(p), self.u16(p + 2)
                p += 4
                if f & 1:
                    dx, dy = self.i16(p), self.i16(p + 2); p += 4
                else:
                    dx, dy = struct.unpack_from(">bb", self.d, p); p += 2
                p += 2 if f & 8 else 4 if f & 64 else 8 if f & 128 else 0
                out += [[(x + dx, y + dy) for x, y in k] for k in self.konturlar(gi)]
                if not f & 32:
                    return out
        uclar = [self.u16(p + 2*i) for i in range(nc)]
        p += 2*nc
        p += 2 + self.u16(p)
        n = uclar[-1] + 1
        bay = []
        while len(bay) < n:
            f = self.d[p]; p += 1
            bay.append(f)
            if f & 8:
                bay += [f]*self.d[p]; p += 1

        def eksen(kisa, ayni, p):
            v, out = 0, []
            for f in bay:
                if f & kisa:
                    v += self.d[p] if f & ayni else -self.d[p]; p += 1
                elif not f & ayni:
                    v += self.i16(p); p += 2
                out.append(v)
            return out, p
        xs, p = eksen(2, 16, p)
        ys, p = eksen(4, 32, p)
        out, bas = [], 0
        for son in uclar:
            pts = [(np.array((xs[i], ys[i]), float), bay[i] & 1) for i in range(bas, son + 1)]
            bas = son + 1
            acik = []
            for i, (q, on) in enumerate(pts):    # ardisik kontrol noktalari arasina ara nokta
                oq, oon = pts[i - 1]
                if not on and not oon:
                    acik.append(((q + oq)/2, 1))
                acik.append((q, on))
            ilk = next(i for i, (_, on) in enumerate(acik) if on)
            acik = acik[ilk:] + acik[:ilk + 1]
            yol, i = [acik[0][0]], 1
            while i < len(acik):
                q, on = acik[i]
                if on:
                    yol.append(q); i += 1
                else:
                    a0, b0 = yol[-1], acik[i + 1][0]
                    for t in np.linspace(0, 1, 9)[1:]:
                        yol.append((1 - t)**2*a0 + 2*t*(1 - t)*q + t*t*b0)
                    i += 2
            out.append([tuple(v) for v in yol[:-1]])
        return out


_font = None


def yazi(metin, boy, aralik=0.0):
    """boy: buyuk harf yuksekligi (mm). Sol alt kose taban cizgisinde; (kesit, genislik) dondurur"""
    global _font
    _font = _font or _TTF(FONT)
    k = boy / max(y for c in _font.konturlar(_font.glif_no("H")) for _, y in c)
    x, hepsi = 0.0, []
    for ch in metin:
        g = _font.glif_no(ch)
        hepsi += [[(x + px*k, py*k) for px, py in c] for c in _font.konturlar(g)]
        x += _font.genislik(g)*k + aralik
    # TrueType'ta dis kontur saat yonunde; ters cevirince Positive kurali dogru calisir
    return CrossSection([c[::-1] for c in hepsi]), x - aralik


def ots():
    """standdaki kucuk imza: cubuk harf, 2.0 yuksek, 5.0 genis, 0.4 cizgi"""
    h, w, t, a = 2.0, 1.4, 0.4, 0.4
    m = (h - t)/2
    harf = [[(0, 0, w, t), (0, h - t, w, h), (0, 0, t, h), (w - t, 0, w, h)],
            [(0, h - t, w, h), ((w - t)/2, 0, (w + t)/2, h)],
            [(0, 0, w, t), (0, m, w, m + t), (0, h - t, w, h), (0, m, t, h), (w - t, 0, w, m + t)]]
    out = []
    for i, ds in enumerate(harf):
        out += [CrossSection.square([c - x0, d - y0]).translate([x0 + i*(w + a), y0]) for x0, y0, c, d in ds]
    c = out[0]
    for q in out[1:]:
        c = c + q
    return c, 3*w + 2*a


def taban(isim, L, W, H=8.5):
    """stand tabani, yerel cerceve: ust yuz z=0, on yuz -Y"""
    r = lambda d, z: prism_xy([(-L/2 + d, -W/2 + d), (L/2 - d, -W/2 + d), (L/2 - d, W/2 - d), (-L/2 + d, W/2 - d)], z, z + .01)
    b = hull(r(.4, -H), r(0, -H + .4), r(0, -.4), r(.4, -.01))
    on = lambda c, x0, z0: xf(c.extrude(0.6), [[1, 0, 0, x0], [0, 0, -1, -W/2 + 0.2], [0, 1, 0, z0]])
    ad, w = yazi(isim, 5.0, 0.35)
    b = b + on(ad, -w/2, -H + 2.1)
    imza, ow = ots()
    b = b + on(imza, L/2 - 2.0 - ow, -H + 0.7)
    return b


# ------------------------------------------------------------ disa aktarma
def tris(m):
    g = m.to_mesh()
    V = np.asarray(g.vert_properties)[:, :3].astype(np.float64)
    return V[np.asarray(g.tri_verts)]


def stl_yaz(m, yol):
    T = tris(m).astype(np.float32)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    rec = np.zeros(len(T), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, T
    with open(yol, 'wb') as f:
        f.write(b'\0'*80 + struct.pack('<I', len(T)) + rec.tobytes())


def ayikla(m):
    """boolean artigi hacimsiz kirintilari at"""
    p = m.decompose()
    q = [a for a in p if a.volume() > 0.05]
    return m if len(q) == len(p) else union(q)


def acik_kenarlar(m):
    """STL'ye yazilinca iki yuzden fazlasinin bulustugu kenarlar (float32 koordinatla)"""
    me = m.to_mesh()
    V = np.asarray(me.vert_properties, np.float32)[:, :3]
    U, inv = np.unique(V, axis=0, return_inverse=True)
    F = inv.ravel()[np.asarray(me.tri_verts)]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    e, c = np.unique(E, axis=0, return_counts=True)
    return U[e[c != 2]]


def baski(m, M):
    """montaj konumundan baski konumuna: M ile dondur, tablaya indir, ortala"""
    q = xf(m, mat(M)).simplify(0.004)
    b = q.bounding_box()
    t = np.array([-(b[0] + b[3])/2, -(b[1] + b[4])/2, -b[2]])
    q = q.translate(t.tolist())
    # oluk kesisimlerinde kalan nokta temaslarini mikron boyunda dolguyla kapat
    for tur in range(6):
        kotu = acik_kenarlar(q)
        if not len(kotu):
            break
        r = 0.012 * (tur + 1)
        ek = [hull_pts([p + np.array(d)*r for p in k for d in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))])
              for k in kotu.astype(float)]
        q = ayikla(union([q] + ek))
    return q, mat(M, t)


def baski_dizi(m, donusler, ara=3.0):
    """cok cisimli dosya: her cisim kendi duz yuzuyle tablada, yan yana.
    donusler cisimlerin montajdaki x sirasina goredir."""
    cisim = sorted(m.decompose(), key=lambda q: q.bounding_box()[0])
    yerli = [baski(q, R) for q, R in zip(cisim, donusler)]
    boy = [q.bounding_box()[4] - q.bounding_box()[1] for q, _ in yerli]
    y = -(sum(boy) + ara*(len(boy) - 1))/2
    out, Ms = [], []
    for (q, M), b in zip(yerli, boy):
        t = np.array([0, y - q.bounding_box()[1], 0])
        out.append(q.translate(t.tolist()))
        Ms.append(mat(M[:, :3], M[:, 3] + t))
        y += b + ara
    return union(out), Ms


def aktar(kok, v):
    stl = os.path.join(kok, "renksiz_STL"); lay = os.path.join(kok, "_katman")
    for d in (stl, lay):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    info = {"parcalar": {}, "gecmeler": [g.bilgi() for g in v["gecmeler"]],
            "sira": v["sira"], "ters": v["ters"], "egim": v["gorunum"]["egim"]}
    katman = {}
    for ad, m in v["parts"].items():
        m = v["parts"][ad] = ayikla(m)
        R = v["orient"][ad]
        q, M = baski_dizi(m, R) if isinstance(R, list) else baski(m, R)
        stl_yaz(q, os.path.join(stl, ad + ".stl"))
        info["parcalar"][ad] = [a.tolist() for a in M] if isinstance(R, list) else M.tolist()
        boya = v["boyalar"][ad]          # [(renk, None), (renk, maske), ...]
        kalan = m; katman[ad] = []
        for i, (renk, maske) in enumerate(boya[1:]):
            dil = kalan ^ maske
            if not dil.is_empty():
                stl_yaz(dil, os.path.join(lay, f"{ad}__{i}.stl")); katman[ad].append([f"{ad}__{i}.stl", renk])
                kalan = kalan - maske
        stl_yaz(kalan, os.path.join(lay, f"{ad}__ana.stl"))
        katman[ad].append([f"{ad}__ana.stl", boya[0][0]])
        b = q.bounding_box()
        print(f"{ad:24s} {b[3]-b[0]:6.1f} x {b[4]-b[1]:6.1f} x {b[5]-b[2]:5.1f} mm  govde={len(q.decompose())} V={q.volume()/1000:.2f} cm3")
    kes = []     # montaj kesitleri: her gecme ekseninden yarim kesit
    for i, (baslik, idx, normal) in enumerate(v["kesitler"]):
        g = v["gecmeler"][idx]
        n = np.array(normal, float); n -= g.u*(n @ g.u); n /= np.linalg.norm(n)
        R = np.array([g.u, n, np.cross(g.u, n)])      # kesit normali +Y, gecme ekseni +X
        c = g.o + g.u*g.derin/2
        p = np.array(g.poly, float)
        yari = max(g.derin, np.ptp(p, axis=0).max())*0.5 + 3.0
        for k, ad in enumerate(dict.fromkeys(g.pim + g.soket)):
            q = xf(v["parts"][ad], mat(R, -R @ c)) ^ box([-yari, 0.0, -yari], [yari, 2*yari, yari])
            if not q.is_empty():
                fn = f"kesit_{i}_{k}.stl"
                stl_yaz(q, os.path.join(lay, fn))
                kes.append([fn, i, ad in g.pim, float(yari)])
    json.dump(dict(renkler=v["renkler"], katman=katman, patlat=v["patlat"], kesit=kes,
                   kesit_ad=[k[0] for k in v["kesitler"]], **v["gorunum"]),
              open(os.path.join(lay, "yerlesim.json"), "w"))
    json.dump(info, open(os.path.join(os.environ.get("MONTAJ_DIR", lay), v["model"] + "_montaj.json"), "w"))
