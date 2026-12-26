"""Starship V3 + Super Heavy V3. 1 unidad = 1 m. z=0 en la base de cada etapa."""
import bpy, numpy as np, math
from scipy.ndimage import gaussian_filter
from util import *

R = 4.5
RING = 1.83
H_BOOSTER, H_SHIP = 72.3, 52.1          # suma 124.4
NOSE_L = 14.0
BARREL = H_SHIP - NOSE_L


# ------------------------------------------------------------ materiales
def steel(name, clean=.0, tps=False, dots=(0, 0)):
    """Acero inoxidable: anisotropico, soldaduras, suciedad, huellas; escarcha/hollin/tostado por propiedad de objeto."""
    m, n, out = material(name)
    p = n.obj()
    x, y, z = n.sep(p)
    smear = n.noise(p, 3.1, 5, .65, 1.2)
    th = n.m("ARCTAN2", y, x)
    s = n.m("MULTIPLY", th, R)                       # arco en metros
    ring = n.m("FLOOR", n.m("DIVIDE", z, RING))
    fr = n.m("FRACT", n.m("DIVIDE", z, RING))
    dw = n.m("MULTIPLY", n.m("SUBTRACT", .5, n.m("ABSOLUTE", n.m("SUBTRACT", fr, .5))), RING)
    weld = n.ss(dw, .008, .035, 1, 0)
    halo = n.ss(n.m("ADD", dw, n.m("MULTIPLY", n.m("SUBTRACT", smear, .5), .16)), .02, .20, 1, 0)
    # soldadura vertical desplazada en cada anillo + paneles
    off = n.white(n.xyz(ring, 3.3, 0))
    pan = n.m("ADD", n.m("MULTIPLY", n.m("DIVIDE", th, TAU), 3), n.m("MULTIPLY", off, 3))
    fp = n.m("FRACT", pan)
    dv = n.m("MULTIPLY", n.m("SUBTRACT", .5, n.m("ABSOLUTE", n.m("SUBTRACT", fp, .5))), TAU * R / 3)
    vweld = n.ss(dv, .006, .025, 1, 0)
    weld_all = n.m("MAXIMUM", weld, vweld)
    pid = n.white(n.xyz(ring, n.m("FLOOR", pan), 7))
    pid2 = n.white(n.xyz(ring, n.m("FLOOR", pan), 19))
    sv = n.xyz(s, 0, z)
    streak = n.noise(n.xyz(n.m("MULTIPLY", s, 2.6), 0, n.m("MULTIPLY", z, .12)), 1, 5, .62)
    grime = n.noise(p, .55, 6, .62)
    fine = n.noise(n.xyz(n.m("MULTIPLY", s, 1.5), 0, n.m("MULTIPLY", z, 60)), 1, 3, .7)   # laminado horizontal
    lum = n.m("ADD", .47, n.m("MULTIPLY", n.m("SUBTRACT", pid, .5), .05))
    lum = n.m("ADD", lum, n.m("MULTIPLY", n.m("SUBTRACT", streak, .5), .34))
    lum = n.m("ADD", lum, n.m("MULTIPLY", n.m("SUBTRACT", grime, .5), .26))
    col = n.new("ShaderNodeCombineColor", {0: n.m("MULTIPLY", lum, 1.03), 1: lum, 2: n.m("MULTIPLY", lum, .945)}).outputs[0]
    col = n.mix(n.m("MULTIPLY", halo, .55), col, (.40, .33, .25))
    col = n.mix(n.m("MULTIPLY", weld_all, .75), col, (.20, .165, .13))
    # chorreado bajo las soldaduras
    drip = n.m("MULTIPLY", n.ss(streak, .50, .66), n.ss(fr, .25, 1, 0, 1))
    col = n.mix(n.m("MULTIPLY", drip, .55), col, (.23, .19, .15))
    ro = n.m("ADD", .165, n.m("MULTIPLY", n.m("SUBTRACT", pid2, .5), .07))
    ro = n.m("ADD", ro, n.m("MULTIPLY", n.m("SUBTRACT", smear, .5), .26))
    ro = n.m("ADD", ro, n.m("MULTIPLY", n.m("SUBTRACT", fine, .5), .10))
    ro = n.m("ADD", ro, n.m("MULTIPLY", weld_all, .25))
    spot = n.noise(p, 1.7, 3, .5, .4)
    buff = n.m("MULTIPLY", n.ss(spot, .60, .66), n.ss(smear, .40, .62))
    lum2 = n.m("SUBTRACT", 1, n.m("MULTIPLY", buff, .20))
    col = n.mix(1, col, n.new("ShaderNodeCombineColor", {0: lum2, 1: lum2, 2: lum2}), "MULTIPLY")
    ro = n.m("ADD", ro, n.m("MULTIPLY", buff, .09))
    scr = n.noise(n.xyz(n.m("MULTIPLY", s, .5), 3.7, n.m("MULTIPLY", z, 9)), 1, 6, .75, 2.)
    ro = n.m("ADD", ro, n.m("MULTIPLY", n.ss(scr, .62, .70), .12))
    h = n.m("ADD", n.m("MULTIPLY", weld_all, .0045), n.m("MULTIPLY", fine, .0004))
    h = n.m("ADD", h, n.m("MULTIPLY", smear, .0012))
    # filas de puntos de soldadura de larguerillos
    if dots[1] > dots[0]:
        ds = n.m("SUBTRACT", n.m("FRACT", n.m("DIVIDE", s, .42)), .5)
        dz = n.m("SUBTRACT", n.m("FRACT", n.m("DIVIDE", z, .115)), .5)
        d = n.m("SQRT", n.m("ADD", n.m("POWER", n.m("MULTIPLY", ds, .42), 2), n.m("POWER", n.m("MULTIPLY", dz, .115), 2)))
        zone = n.m("MULTIPLY", n.m("GREATER_THAN", z, dots[0]), n.m("LESS_THAN", z, dots[1]))
        zone = n.m("MULTIPLY", zone, n.m("GREATER_THAN", n.m("FRACT", n.m("MULTIPLY", ring, .5)), -.1))
        dot = n.m("MULTIPLY", n.ss(d, .010, .024, 1, 0), zone)
        h = n.m("SUBTRACT", h, n.m("MULTIPLY", dot, .003))
        col = n.mix(n.m("MULTIPLY", dot, .45), col, (.22, .19, .16))
    # --- envejecimiento controlado por propiedades del objeto
    soot, heat, frost = (n.attr(k, "OBJECT") for k in ("soot", "heat", "frost"))
    sg = n.attr("sootmap")
    sf = n.m("MULTIPLY", n.m("MULTIPLY", soot, sg), n.mr(n.m("ADD", streak, n.m("MULTIPLY", grime, .22)), .38, .82, .12, .9), clamp=True)
    hf = n.m("MULTIPLY", heat, n.ss(n.m("ADD", grime, n.m("MULTIPLY", streak, .6)), .45, 1.0), clamp=True)
    col = n.mix(hf, col, n.ramp(grime, [(.30, (.42, .28, .14)), (.48, (.30, .17, .12)), (.62, (.17, .15, .24)), (.75, (.36, .30, .24))]))
    col = n.mix(sf, col, (.050, .043, .036))
    ro = n.fmix(sf, ro, .48)
    ff = n.m("MULTIPLY", n.m("MULTIPLY", frost, n.attr("frostmap")), n.mr(n.m("ADD", smear, n.m("MULTIPLY", grime, .8)), .74, 1.12), clamp=True)
    col = n.mix(ff, col, (.74, .78, .82))
    ro = n.fmix(ff, ro, .82)
    metal = n.m("MULTIPLY", n.m("SUBTRACT", 1, ff), n.m("SUBTRACT", 1, n.m("MULTIPLY", sf, .45)))
    h = n.m("ADD", h, n.m("MULTIPLY", n.m("MULTIPLY", ff, smear), .012))
    if tps:
        t = n.attr("tps")
        col = n.mix(t, col, (.012, .012, .012))
        ro = n.fmix(t, ro, .95)
        metal = n.m("MULTIPLY", metal, n.m("SUBTRACT", 1, t))
    b = principled(n, out, Base_Color=col, Roughness=n.m("MAXIMUM", ro, .16), Metallic=metal, Normal=n.bump(h, 1.0),
                   Anisotropic=.55)
    tg = n.new("ShaderNodeTangent", direction_type="RADIAL", axis="Z")
    n.set(b.inputs["Tangent"], tg)
    return m


def tile_mat():
    m, n, out = material("losetas")
    p = n.obj()
    tid = n.attr("tid")
    tid2 = n.attr("tid2")
    d = n.noise(p, 9, 5, .65)
    big = n.noise(p, .45, 5, .6)
    fine = n.noise(p, 90, 3, .7)
    lum = n.m("ADD", .0105, n.m("MULTIPLY", n.m("POWER", tid, 3), .013))
    lum = n.m("MULTIPLY", lum, n.mr(big, .25, .75, .75, 1.35))
    lum = n.m("ADD", lum, n.m("MULTIPLY", n.ss(d, .56, .78), .008))
    col = n.new("ShaderNodeCombineColor", {0: lum, 1: n.m("MULTIPLY", lum, 1.0), 2: n.m("MULTIPLY", lum, 1.06)}).outputs[0]
    worn = n.m("GREATER_THAN", tid2, .994)
    col = n.mix(n.m("MULTIPLY", worn, n.mr(d, .3, .7, .25, .85)), col, (.17, .165, .16))
    heat = n.attr("heat", "OBJECT")            # reentrada: velo blanquecino
    hf = n.m("MULTIPLY", heat, n.mr(n.m("ADD", big, n.m("MULTIPLY", tid2, .28)), .42, .85), clamp=True)
    col = n.mix(n.m("MULTIPLY", hf, .75), col, n.mix(d, (.30, .29, .28), (.50, .47, .43)))
    ro = n.m("ADD", .40, n.m("ADD", n.m("MULTIPLY", tid2, .10), n.m("MULTIPLY", d, .22)))
    principled(n, out, Base_Color=col, Roughness=ro, Normal=n.bump(n.m("ADD", fine, n.m("MULTIPLY", d, 2)), .0012), Specular_IOR_Level=.5)
    return m


def nozzle_mat():
    m, n, out = material("tobera_ext")
    p = n.obj()
    x, y, z = n.sep(p)
    th = n.m("ARCTAN2", y, x)
    rib = n.m("SINE", n.m("MULTIPLY", th, 90))
    g = n.noise(p, 2.2, 5, .6)
    t = n.m("ADD", n.m("DIVIDE", z, 1.9), n.m("MULTIPLY", n.m("SUBTRACT", g, .5), .35))
    col = n.ramp(t, [(0, (.24, .23, .24)), (.10, (.20, .24, .36)), (.24, (.29, .24, .34)), (.40, (.42, .31, .20)), (.62, (.44, .41, .37)), (1, (.40, .39, .37))])
    soot = n.noise(p, 7, 4, .6)
    col = n.mix(n.ss(soot, .52, .8, 0, .55), col, (.10, .09, .085))
    principled(n, out, Base_Color=col, Metallic=1, Roughness=n.mr(soot, .3, .7, .24, .42), Normal=n.bump(rib, .0025), Anisotropic=.3)
    return m


def nozzle_in_mat():
    m, n, out = material("tobera_int")
    p = n.obj()
    x, y, z = n.sep(p)
    th = n.m("ARCTAN2", y, x)
    rib = n.m("SINE", n.m("MULTIPLY", th, 150))
    g = n.noise(p, 5, 5, .6)
    col = n.mix(g, (.035, .030, .028), (.11, .095, .085))
    # brillo interior cuando esta encendido
    glow = n.attr("glow", "OBJECT")
    e = n.m("MULTIPLY", glow, n.ss(z, .1, 1.7))
    principled(n, out, Base_Color=col, Metallic=.75, Roughness=.46, Normal=n.bump(rib, .002), Emission_Color=(1., .55, .32, 1), Emission_Strength=e)
    return m


# ------------------------------------------------------------ casco
def dents(H, W, dz, ds, seed, amp):
    rng = np.random.default_rng(seed)
    f = np.zeros((H, W))
    for sig, a in ((.22, .30), (.55, .9), (1.3, 1.1)):
        g = gaussian_filter(rng.standard_normal((H, W)), (sig * .8 / dz, sig / ds), mode=("nearest", "wrap"))
        f += a * g / g.std()
    return f * amp


def hull(name, prof, c, mat, parent, seed=1, amp=.0042, nth=560, attrs=None):
    """prof: funcion z->r, muestreada; anillos levemente abombados entre soldaduras."""
    z, r = prof
    zz, _ = np.meshgrid(z, np.arange(nth), indexing="ij")
    th = np.arange(nth) / nth * TAU
    dz = np.median(np.diff(z))
    d = dents(len(z), nth, dz, TAU * R / nth, seed, amp)
    fr = (zz / RING) % 1
    d += -.0045 * np.exp(-((np.minimum(fr, 1 - fr) * RING) / .13) ** 2)       # contraccion en la soldadura
    d += .0016 * np.sin(np.pi * fr)
    fade = np.clip(r / R, .15, 1)[:, None]
    rr = r[:, None] + d * fade
    V = np.stack([rr * np.cos(th), rr * np.sin(th), zz], -1).reshape(-1, 3)
    i, k = np.meshgrid(np.arange(len(z) - 1), np.arange(nth), indexing="ij")
    l = (k + 1) % nth
    F = np.stack([i * nth + k, i * nth + l, (i + 1) * nth + l, (i + 1) * nth + k], -1).reshape(-1, 4)
    A = {k_: np.broadcast_to(f(zz, np.broadcast_to(th, zz.shape)), zz.shape) for k_, f in (attrs or {}).items()}
    return mesh(name, V, F, c, mat, True, parent, A)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ship_r(z):
    d = np.clip(H_SHIP - np.asarray(z, float), 0, NOSE_L)
    body = R * np.clip(1 - (1 - d / NOSE_L) ** 2, 0, 1) ** .8
    tip = np.sqrt(np.clip(2 * .36 * d, 0, None))
    return np.where(d >= NOSE_L, R, np.minimum((body ** 6 + tip ** 6) ** (1 / 6), R))


def tile_limit(z):
    """Semiangulo cubierto por losetas en funcion de z."""
    z = np.asarray(z, float)
    L = np.full(z.shape, math.radians(93))
    L += math.radians(13) * smooth(z, 14.5, 13) * smooth(z, .4, 1)
    L += math.radians(17) * smooth(z, 34.5, 36.5) * smooth(z, 50.5, 47)
    L = np.where(z > H_SHIP - 1.9, math.pi + .1, L)
    return L


# ------------------------------------------------------------ losetas hexagonales
def hexes(C, N, U, size, rng, thick=.045, gap=.0055, tilt=.0035):
    """C centros, N normales, U eje 'arriba' de cada loseta; size = apotema*2."""
    n = len(C)
    W = np.cross(U, N)
    W /= np.linalg.norm(W, axis=1)[:, None]
    U = np.cross(N, W)
    size = np.broadcast_to(size, (n,)).astype(float)
    rad = (size / 2 - gap) / math.cos(math.pi / 6)
    a = math.pi / 2 + np.arange(6) * math.pi / 3
    ring = np.cos(a)[None, :, None] * W[:, None] + np.sin(a)[None, :, None] * U[:, None]
    T = rng.normal(0, tilt, (n, 2))
    lift = rng.normal(0, .0012, n)
    def lay(rs, h):
        P = C[:, None] + ring * (rad * rs)[:, None, None]
        off = h + lift[:, None] + (ring @ np.eye(3) * 0).sum(-1)
        off = off + rad[:, None] * rs * (T[:, :1] * np.cos(a) + T[:, 1:] * np.sin(a))
        return P + N[:, None] * off[..., None]
    b = .007 / rad.mean()
    V = np.concatenate([lay(1, 0.), lay(1, thick - .007), lay(1 - b * .35, thick - .002), lay(1 - b, thick)], 1)  # n,24,3
    q = []
    for l in range(3):
        for k in range(6):
            j = (k + 1) % 6
            q.append([l * 6 + k, l * 6 + j, l * 6 + 6 + j, l * 6 + 6 + k])
    base = np.arange(n)[:, None, None] * 24
    Q = (np.array(q)[None] + base).reshape(-1, 4)
    X = (np.arange(18, 24)[None, None] + base).reshape(-1, 6)
    tid, tid2 = rng.random(n), rng.random(n)
    return V.reshape(-1, 3), [Q, X], np.repeat(tid, 24), np.repeat(tid2, 24)


def ship_tiles(c, mat, parent):
    rng = np.random.default_rng(7)
    # secciones de numero constante de losetas (lineas de transicion como en la real)
    C, N, U, S = [], [], [], []
    edges = [.35, BARREL, BARREL + 3.7, BARREL + 6.6, BARREL + 9., BARREL + 10.8, BARREL + 12.0, BARREL + 12.8, H_SHIP - .75, H_SHIP - .3]
    for a, b in zip(edges[:-1], edges[1:]):
        ra = float(ship_r(a + .01))
        n = max(8, int(round(TAU * ra / .30)))
        z, row = a, 0
        while z < b - .06:
            r = float(ship_r(z))
            sz = TAU * r / n
            slope = (float(ship_r(z + .02)) - float(ship_r(z - .02))) / .04
            cs = 1 / math.sqrt(1 + slope ** 2)
            th = (np.arange(n) + .5 * (row % 2)) / n * TAU
            th = (th + math.pi) % TAU - math.pi
            keep = np.abs(th) < float(tile_limit(np.array(z)))
            th = th[keep]
            k = len(th)
            ct, st = np.cos(th), np.sin(th)
            C.append(np.stack([r * ct, r * st, np.full(k, z)], 1))
            nn = np.stack([ct * cs, st * cs, np.full(k, -slope * cs)], 1)
            N.append(nn)
            U.append(np.stack([ct * slope * cs, st * slope * cs, np.full(k, cs)], 1))
            S.append(np.full(k, sz))
            z += sz * math.sqrt(3) / 2 * cs
            row += 1
    C, N, U, S = map(np.concatenate, (C, N, U, S))
    V, F, t1, t2 = hexes(C, N, U, S, rng)
    print("losetas casco:", len(C))
    B = Batch()
    for e in edges[1:-1]:
        zz = np.linspace(e - .17, e + .13, 5); lim = min(float(tile_limit(np.array(e))) - .035, math.pi)
        th = np.linspace(-lim, lim, 240); rr = np.array([float(ship_r(q)) for q in zz]) + .0415
        rr[[0, -1]] -= .03
        Vb = np.stack([rr[:, None] * np.cos(th), rr[:, None] * np.sin(th), np.broadcast_to(zz[:, None], (5, 240))], -1).reshape(-1, 3)
        B.add(Vb, [[i * 240 + k, i * 240 + k + 1, (i + 1) * 240 + k + 1, (i + 1) * 240 + k] for i in range(4) for k in range(239)])
    B.out("losetas_juntas", c, mat, True, parent)
    return mesh("losetas_casco", V, F, c, mat, False, parent, {"tid": t1, "tid2": t2})


def inside(poly, P):
    x, y = P[:, 0], P[:, 1]
    r = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(poly, np.roll(poly, -1, 0)):
        c = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
        r ^= c
    return r


# ------------------------------------------------------------ alerones
def flap(name, poly, c, mats, parent, loc, tilt, side, thick=.42):
    """poly en (fuera, arriba) con x=0 en la bisagra. +X local = barlovento (losetas). Origen en la bisagra."""
    st, tl, dk = mats
    poly = np.array(poly, float)
    o = empty(name, c, parent, loc)
    o.rotation_euler = (tilt * side * -1, 0, 0)
    inner = poly.copy()
    cen = poly.mean(0)
    n = len(poly)
    d = poly - cen
    # cuerpo biselado: grueso en la bisagra, fino en el borde
    span = poly[:, 0].max()
    def lay(sc, x_frac):
        P = cen + d * sc
        t = thick * (1 - .62 * np.clip(P[:, 0] / span, 0, 1)) / 2
        return np.stack([x_frac * t, side * P[:, 0], P[:, 1]], 1)
    V = np.concatenate([lay(.985, -1), lay(1., -.75), lay(1., .75), lay(.985, 1)])
    Q = [[l * n + k, l * n + (k + 1) % n, (l + 1) * n + (k + 1) % n, (l + 1) * n + k] for l in range(3) for k in range(n)]
    caps = np.array([list(range(n))[::-1], list(range(3 * n, 4 * n))])
    Q = np.array(Q)
    if side < 0:
        Q, caps = Q[:, ::-1], caps[:, ::-1]
    mesh(name + "_cuerpo", V, [Q, caps], c, st, False, o)
    under = lay(.992, .80)
    mesh(name + "_base", under + [.012, 0, 0], [np.arange(n)[None] if side > 0 else np.arange(n)[None, ::-1]], c, dk, False, o)
    # borde oscuro perimetral
    B = Batch()
    for (a, b) in zip(poly, np.roll(poly, -1, 0)):
        if a[0] < .1 and b[0] < .1:
            continue
        ta, tb = (thick * (1 - .62 * min(1, q[0] / span)) for q in (a, b))
        B.path([[0, side * a[0], a[1]], [0, side * b[0], b[1]]], ta * .52, 10, r2=tb * .52)
    # nervios en la cara de sotavento
    for z in np.arange(poly[:, 1].min() + .8, poly[:, 1].max() - .3, .95):
        xs = np.linspace(.15, span, 60)
        ok = inside(poly, np.stack([xs, np.full(60, z)], 1))
        if ok.sum() > 8:
            x1 = xs[ok].max() - .12
            t0, t1 = thick / 2, thick * (1 - .62 * x1 / span) / 2
            B.beam([-t0 - .004, side * .2, z], [-t1 - .004, side * x1, z], .035, .02)
    B.out(name + "_borde", c, dk, True, o)
    # bisagra: tubo, orejetas y actuadores
    B = Batch()
    z0, z1 = poly[poly[:, 0] < .1][:, 1].min(), poly[poly[:, 0] < .1][:, 1].max()
    B.path([[0, -side * .02, z0 + .05], [0, -side * .02, z1 - .05]], .15, 18, caps=True)
    nk = max(3, int((z1 - z0) / 1.9))
    S = Batch()
    for z in np.linspace(z0 + .5, z1 - .5, nk):
        S.box((-.02, 0, z), (.44, .46, .30), bevel=.03)
        S.box((-.24, side * .22, z), (.10, .62, .16), bevel=.02)
        S.path([[-.28, -side * .2, z], [-.28, side * .55, z]], .035, 8, caps=True)
    B.out(name + "_eje", c, dk, True, o)
    S.out(name + "_orejetas", c, st, False, o)
    # losetas en la cara de barlovento
    rng = np.random.default_rng(abs(hash(name)) % 1000)
    s = .30
    ys = np.arange(poly[:, 1].min(), poly[:, 1].max(), s * math.sqrt(3) / 2)
    P = np.concatenate([np.stack([np.arange(0, span + s, s) + (i % 2) * s / 2, np.full(len(np.arange(0, span + s, s)), y)], 1) for i, y in enumerate(ys)])
    P = P[inside(cen + d * .965, P)]
    t = thick * (1 - .62 * P[:, 0] / span) / 2
    sl = -.62 * thick / 2 / span
    C = np.stack([t - .005, side * P[:, 0], P[:, 1]], 1)
    N = np.tile(np.array([1, -sl * side, 0]) / math.hypot(1, sl), (len(P), 1))
    U = np.tile([0, 0, 1.], (len(P), 1))
    V, F, t1, t2 = hexes(C, N, U, s, rng)
    mesh(name + "_losetas", V, F, c, tl, False, o, {"tid": t1, "tid2": t2})
    return o


# ------------------------------------------------------------ Raptor 3
def raptor_meshes(c_hidden, mats, vac=False):
    ext, inn, st, dk = mats
    L, re, rt = (3.05, 1.16, .115) if vac else (1.75, .61, .115)
    z = np.linspace(0, L, 44)
    t = 1 - z / L
    r = rt + (re - rt) * (1 - (1 - t) ** 2.05) ** .80      # campana tipo Rao: z=0 salida
    B = Batch()
    cone = [(rt, L), (rt + .02, L + .08), (.19, L + .24), (.21, L + .36), (.21, L + .62)]
    B.rev([(a + .028, b) for a, b in zip(r, z)] + [(a + .035, b) for a, b in cone[1:]], 72)
    e = B.out(("rvac" if vac else "rsl") + "_ext", c_hidden, ext, True, sharp=60)
    B = Batch()
    B.rev([(a, b) for a, b in zip(r, z)] + [(rt, L), (.15, L + .1), (.19, L + .28), (0.001, L + .5)], 72, flip=True)
    B.path([[(re + .014) * math.cos(a), (re + .014) * math.sin(a), .0] for a in np.arange(72) / 72 * TAU], .024, 8, closed=True)
    i = B.out(("rvac" if vac else "rsl") + "_int", c_hidden, inn, True, sharp=60)
    # cabezal de potencia limpio del Raptor 3
    S, D = Batch(), Batch()
    S.rev([(re * .62 + .03, L * .33), (re * .62 + .07, L * .33 + .015), (re * .62 + .07, L * .33 + .06), (re * .60 + .03, L * .33 + .075)], 60)
    for zz, rr in ((L - .06, .20), (L + .20, .27), (L + .62, .30)):
        S.rev([(rr - .07, zz - .035), (rr, zz - .03), (rr + .012, zz), (rr, zz + .03), (rr - .07, zz + .035)], 40)
    S.rev([(.001, L + .62), (.26, L + .62), (.29, L + .70), (.29, L + 1.05), (.22, L + 1.18), (.22, L + 1.5), (.001, L + 1.5)], 40)
    S.rev([(.001, 0), (.15, .01), (.20, .06), (.20, .62), (.13, .74), (.13, .95), (.001, .95)], 32, (.40, .08, L + .22))
    S.rev([(.001, 0), (.12, .01), (.165, .06), (.165, .52), (.10, .62), (.10, .95), (.001, .95)], 32, (-.36, -.12, L + .28))
    arc = lambda p0, p1, p2, k=14: [(1 - u) ** 2 * np.array(p0) + 2 * u * (1 - u) * np.array(p1) + u * u * np.array(p2) for u in np.linspace(0, 1, k)]
    S.path(arc((.40, .08, L + 1.0), (.40, .08, L + 1.45), (.05, .02, L + 1.4)), .085, 14)
    S.path(arc((-.36, -.12, L + 1.0), (-.36, -.12, L + 1.35), (-.05, .0, L + 1.25)), .075, 14)
    S.path(arc((-.36, -.12, L + .34), (-.42, -.16, L - .25), (-.30 * re / .61, -.1, L * .33 + .07)), .045, 12)
    D.path(arc((.40, .22, L + .3), (.48, .40, L - .1), (.12, .30, L - .15)), .028, 8)
    D.path(arc((.1, -.26, L + .9), (.3, -.42, L + .4), (.34, -.12, L + .3)), .022, 8)
    D.path(arc((-.1, .26, L + .9), (-.32, .40, L + .3), (-.15, .22, L - .05)), .022, 8)
    D.box((.05, .30, L + .82), (.26, .12, .3), bevel=.015)
    D.box((.05, -.31, L + .92), (.2, .10, .22), bevel=.015)
    s = S.out(("rvac" if vac else "rsl") + "_cab", c_hidden, st, True, sharp=40)
    d = D.out(("rvac" if vac else "rsl") + "_tub", c_hidden, dk, True, sharp=40)
    return [e, i, s, d]


def place_engine(name, protos, c, parent, loc, rot, tilt=0.):
    e = empty(name, c, parent, loc)
    e.rotation_euler = (0, tilt, rot)
    for p in protos:
        o = bpy.data.objects.new(name + "_" + p.name, p.data)
        c.objects.link(o)
        o.parent = e
        o["glow"] = 0.0
    return e


# ------------------------------------------------------------ aleta de rejilla
def grid_fin(name, c, mats, parent, az):
    st, dk = mats
    o = empty(name, c, parent, (0, 0, 61.6))
    o.rotation_euler = (0, 0, az)
    Lr, W, D = 5.3, 4.7, .78                        # radial, ancho, profundidad real (z)
    x0 = R + .95
    B = Batch()
    ch = .85                                        # esquinas exteriores achaflanadas
    out = [(x0, -W / 2), (x0 + Lr - ch, -W / 2), (x0 + Lr, -W / 2 + ch), (x0 + Lr, W / 2 - ch), (x0 + Lr - ch, W / 2), (x0, W / 2)]
    for a, b in zip(out, out[1:] + out[:1]):
        B.beam((*a, 0), (*b, 0), .13, D, bevel=.018)
    for q in out:
        B.box((*q, 0), (.15, .15, D), bevel=.03)
    # celdas en diagonal, con borde afilado (dos laminas)
    poly = np.array(out)
    step = .62
    for sg in (1, -1):
        for k in np.arange(-20, 21):
            c0 = k * step * math.sqrt(2)
            xs = np.linspace(x0, x0 + Lr, 500)
            ys = sg * (xs - x0 - Lr / 2) + c0
            ok = inside(poly, np.stack([xs, ys], 1))
            if ok.sum() < 20:
                continue
            i0, i1 = np.where(ok)[0][[0, -1]]
            p, q = (xs[i0], ys[i0], 0), (xs[i1], ys[i1], 0)
            B.beam(p, q, .036, D * .90, bevel=.012)
    B.beam((x0, 0, 0), (x0 + Lr, 0, 0), .10, D * .97, bevel=.015)
    B.out(name + "_rejilla", c, st, False, o)
    # raiz: eje, cubo, carenado y punto de captura
    S = Batch()
    S.path([(R - .3, 0, 0), (x0 + .1, 0, 0)], .46, 32, caps=True)
    S.path([(R - .02, 0, 0), (R + .14, 0, 0)], .85, 40, caps=True)
    S.path([(R + .14, 0, 0), (R + .22, 0, 0)], .70, 40, caps=True)
    for y in (-1, 1):
        S.beam((R + .25, y * .3, 0), (x0 + .02, y * 1.75, 0), .20, .62, bevel=.03)
    for k in range(20):
        a = k / 20 * TAU
        S.path([(R + .13, .77 * math.cos(a), .77 * math.sin(a)), (R + .18, .77 * math.cos(a), .77 * math.sin(a))], .032, 8, caps=True)
    S.box((R + .52, 0, -.62), (.62, .62, .34), bevel=.05)       # pasador de captura
    S.out(name + "_raiz", c, dk, True, o)
    return o


def chine(B, az, z0, z1, w=.62, d=.42):
    """Carenado longitudinal con extremos en cuna."""
    M = rotz(az)
    n0 = B.n
    P = []
    for z, k in ((z0, .02), (z0 + min(.9, w), 1), (z1 - 7 * d, 1), (z1, .02)):
        for y, e in ((-w / 2, 0), (-w / 2 * .8, 1), (w / 2 * .8, 1), (w / 2, 0)):
            P.append(M @ np.array([math.sqrt(R * R - y * y) - .02 + e * d * k, y, z]))
    F = [[i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j] for i in range(3) for j in range(3)]
    B.add(P, F)


# ------------------------------------------------------------ montaje
def build_materials():
    M = {}
    M["steel_b"] = steel("acero_booster", dots=(1.2, 20))
    M["steel_s"] = steel("acero_ship", tps=True, dots=(1.0, 6.5))
    M["steel_p"] = steel("acero_piezas")
    M["tile"] = tile_mat()
    M["next"], M["nint"] = nozzle_mat(), nozzle_in_mat()
    M["pow"] = simple("raptor_cabezal", (.36, .35, .33), .34, 1., .002, 12, .12)
    M["dark"] = simple("negro_mecanico", (.030, .030, .032), .55, .4, .002, 10, .2)
    M["gun"] = simple("acero_oscuro", (.23, .22, .215), .42, 1., .003, 6, .16)
    M["fin"] = simple("acero_rejilla", (.150, .142, .135), .46, 1., .003, 5, .16)
    M["plate"] = simple("placa_motores", (.20, .19, .185), .48, .9, .004, 4, .2)
    return M


def build_booster(M, c):
    root = empty("BOOSTER", c)
    top = 69.4
    zb = 1.15
    z = np.arange(zb, top + .01, .11)
    att = {
        "frostmap": lambda Z, T: np.clip(smooth(Z, 3.5, 5) * smooth(Z, 34.0, 32.8) + smooth(Z, 37, 38.5) * smooth(Z, 66.5, 65), 0, 1),
        "sootmap": lambda Z, T: np.clip(1.1 * smooth(Z, 34, 0) + .55 * smooth(Z, 60, 69), 0, 1)}
    o = hull("booster_casco", (z, np.full(len(z), R)), c, M["steel_b"], root, 3, attrs=att)
    # aro inferior, plato de motores
    B = Batch()
    B.rev([(R - .03, zb + .35), (R - .06, zb + .01), (R - .02, zb - .03), (R + .035, zb), (R + .035, zb + .28), (R - .01, zb + .32)], 180)
    B.rev([(R - .02, zb), (4.36, zb + .1), (4.32, 3.1)], 120, flip=True)
    B.out("booster_aro_inf", c, M["gun"], True, root)
    B = Batch()
    B.rev([(4.40, 2.95), (4.2, 2.9), (3.2, 2.86), (1.6, 2.84), (.001, 2.84)], 120, flip=True)
    pts = [(.95, 3, math.pi / 2), (2.38, 10, math.pi / 10), (3.95, 20, 0)]
    for rr, k, ph in pts:
        for j in range(k):
            a = ph + j / k * TAU
            B.rev([(.42, 2.92), (.44, 2.70), (.50, 2.66), (.54, 2.70), (.56, 2.92)], 36, (rr * math.cos(a), rr * math.sin(a), 0), flip=True)
    for r1 in (1.66, 3.16):
        B.rev([(r1 - .05, 2.9), (r1 - .05, 2.52), (r1 + .05, 2.52), (r1 + .05, 2.9)], 120, flip=True)
    for j in range(20):
        a = (j + .5) / 20 * TAU
        B.beam((3.2 * math.cos(a), 3.2 * math.sin(a), 2.74), (4.35 * math.cos(a), 4.35 * math.sin(a), 2.74), .05, .3, bevel=.008)
    for j in range(10):
        a = j / 10 * TAU
        B.beam((1.7 * math.cos(a), 1.7 * math.sin(a), 2.74), (3.12 * math.cos(a), 3.12 * math.sin(a), 2.74), .05, .28, bevel=.008)
    B.out("booster_plato", c, M["plate"], True, root)
    B = Batch()
    for r1, rt in ((1.86, .05), (2.95, .055), (3.30, .04), (4.24, .05)):
        B.path([(r1 * math.cos(a), r1 * math.sin(a), 2.45) for a in np.arange(120) / 120 * TAU], rt, 10, closed=True)
    B.out("booster_colectores", c, M["pow"], True, root)
    # 33 motores
    hid = coll("prototipos", c)
    hid.hide_render = True
    sl = raptor_meshes(hid, (M["next"], M["nint"], M["pow"], M["dark"]))
    M["_sl"] = sl
    cnt = 0
    for rr, k, ph in pts:
        for j in range(k):
            a = ph + j / k * TAU
            cnt += 1
            place_engine(f"B_motor_{cnt:02d}", sl, c, root, (rr * math.cos(a), rr * math.sin(a), 0), a)
    print("motores booster:", cnt)
    # quillas, canaleta, detalles
    B = Batch()
    for az in (45, 135, 225, 315):
        chine(B, math.radians(az), 1.7, 21.5, .95, .55)
    B.out("booster_quillas", c, M["steel_p"], False, root)
    B, D = Batch(), Batch()
    chine(B, math.radians(68), 3, 66.5, .42, .16)
    for z0 in np.arange(4, 66, 1.83):
        q = rotz(math.radians(68))
        B.box(q @ np.array([R + .09, 0, z0]), (.24, .56, .06), q, bevel=.01)
    rng = np.random.default_rng(5)
    for k in range(46):
        a, z0 = rng.uniform(0, TAU), rng.uniform(3, 67)
        q = rotz(a)
        s = rng.uniform(.10, .32, 2)
        (B if rng.random() < .6 else D).box(q @ np.array([R + .02, 0, z0]), (.09, s[0], s[1]), q, bevel=.012)
    for a, z0 in ((20, 35.6), (110, 35.6), (200, 35.6), (290, 35.6), (30, 67.6), (150, 67.6), (250, 67.6)):   # venteos
        q = rotz(math.radians(a))
        D.path([q @ np.array([R - .05, 0, z0]), q @ np.array([R + .10, 0, z0])], .20, 24, caps=True)
        B.path([q @ np.array([R + .02, .24 * math.cos(t), z0 + .24 * math.sin(t)]) for t in np.arange(28) / 28 * TAU], .035, 8, closed=True)
    B.out("booster_detalles", c, M["gun"], True, root)
    D.out("booster_detalles_n", c, M["dark"], True, root)
    # 3 aletas en T: 0, 90 y -90 grados
    for i, a in enumerate((0, 90, -90)):
        grid_fin(f"ALETA_{i + 1}", c, (M["fin"], M["gun"]), root, math.radians(a))
    # anillo de separacion integrado: domo + celosia abierta
    B = Batch()
    ph = np.linspace(0, math.pi / 2, 30)
    B.rev([(4.42 * math.cos(p), 69.25 + 1.75 * math.sin(p)) for p in ph[:-1]] + [(.001, 71.0)], 160)
    B.rev([(.75, 70.9), (.75, 71.06), (.66, 71.12), (.001, 71.12)], 60)
    for k in range(12):
        a = k / 12 * TAU
        B.path([(4.44 * math.cos(p) * math.cos(a), 4.44 * math.cos(p) * math.sin(a), 69.26 + 1.77 * math.sin(p)) for p in ph[1:-4]], .018, 6)
    B.out("domo_delantero", c, M["steel_p"], True, root, sharp=50)
    B = Batch()
    for zc, h in ((69.42, .34), (72.10, .40)):
        B.rev([(R - .16, zc - h / 2), (R + .02, zc - h / 2), (R + .045, zc - h / 2 + .03), (R + .045, zc + h / 2 - .03), (R + .02, zc + h / 2), (R - .16, zc + h / 2), (R - .16, zc - h / 2)], 200)
    nk = 24
    for k in range(nk):
        a0, a1, a2 = (k / nk * TAU, (k + .5) / nk * TAU, (k + 1) / nk * TAU)
        f = lambda a, zz: (R - .07) * np.array([math.cos(a), math.sin(a), 0]) + np.array([0, 0, zz])
        B.path([f(a0, 69.55), f(a1, 71.95)], .072, 12)
        B.path([f(a2, 69.55), f(a1, 71.95)], .072, 12)
        for a, zz in ((a0, 69.64), (a1, 71.86)):
            B.box(f(a, zz), (.10, .42, .20), rotz(a), bevel=.02)
    B.out("CELOSIA_SEPARACION", c, M["gun"], True, root)
    # tornilleria del anillo superior
    return root


def build_ship(M, c):
    root = empty("SHIP", c, None, (0, 0, H_BOOSTER))
    z = np.concatenate([np.arange(0, BARREL, .11), BARREL + NOSE_L * (1 - (1 - np.linspace(0, 1, 170)) ** 1.35)])
    z[-1] = H_SHIP - .001
    att = {
        "tps": lambda Z, T: (np.abs((T + math.pi) % TAU - math.pi) < tile_limit(Z) - .02).astype(float) * smooth(Z, .15, .4),
        "frostmap": lambda Z, T: np.clip(smooth(Z, 6, 7.5) * smooth(Z, 17.5, 16.5) + smooth(Z, 18.7, 19.5) * smooth(Z, 28, 26.6), 0, 1),
        "sootmap": lambda Z, T: np.clip(.9 * smooth(Z, 12, 0) + .35, 0, 1)}
    hull("ship_casco", (z, np.maximum(ship_r(z), .002)), c, M["steel_s"], root, 11, attrs=att)
    ship_tiles(c, M["tile"], root)
    mats = (M["steel_p"], M["tile"], M["dark"])
    # traseros (mayores) y delanteros (V3: menores, hacia sotavento)
    aft = [(0, 0), (3.3, 0), (3.3, 7.4), (.12, 12.4), (0, 12.4)]
    fwd = [(0, 0), (2.75, .15), (2.75, 2.5), (.30, 5.9), (0, 5.9)]
    for side, nm in ((1, "I"), (-1, "D")):
        a = math.radians(96) * side
        o = flap(f"ALERON_TRAS_{nm}", aft, c, mats, root, ((R + .16) * math.cos(a), (R + .16) * math.sin(a), .55), 0, side)
        a = math.radians(112) * side
        za, zb = 39.4, 45.3
        ra, rb = float(ship_r(za)) + .14, float(ship_r(zb)) + .14
        o = flap(f"ALERON_DEL_{nm}", fwd, c, mats, root, (ra * math.cos(a), ra * math.sin(a), za), 0, side, .34)
        # orientar bisagra siguiendo la ojiva: eje local z = tangente meridiana; eje y local = radial
        e = np.array([math.cos(a), math.sin(a), 0])
        t = np.array([(rb - ra) * e[0], (rb - ra) * e[1], zb - za])
        t /= np.linalg.norm(t)
        # el aleron sale casi tangente al plano Y, algo caido a sotavento
        yv = np.array([math.cos(math.radians(101)), math.sin(math.radians(101)) * side, 0]) * 1.
        yv = yv - t * (yv @ t)
        yv /= np.linalg.norm(yv)
        yl = yv * side
        xl = np.cross(yl, t)
        o.matrix_local = Matrix.Translation(o.location) @ Matrix(np.stack([xl, yl, t], 1).tolist()).to_4x4()
        # carenados de raiz
        for (az, z0, z1, w) in ((math.radians(96) * side, 0, 14.6, .8),):
            B = Batch()
            q = rotz(az)
            zs = np.linspace(12.9, 15.2, 12)
            V = []
            for zz in zs:
                k = 1 - (zz - 12.9) / 2.3
                for y, e_ in ((-.42, 0), (-.30, .8), (0, 1), (.30, .8), (.42, 0)):
                    V.append(q @ np.array([R - .03 + e_ * .42 * math.sqrt(max(k, 0)), y * (.35 + .65 * k), zz]))
            F = [[i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5] for i in range(11) for j in range(4)]
            B.add(V, F)
            B.out(f"carena_{nm}", c, M["dark"], True, root)
    # 6 motores
    B = Batch()
    B.rev([(R - .05, .02), (R + .03, .0), (R + .03, .22), (R - .02, .26)], 180)
    B.rev([(R - .05, .02), (4.38, .1), (4.34, 3.7)], 120, flip=True)
    B.rev([(4.36, 3.6), (3, 3.5), (.001, 3.45)], 100, flip=True)
    B.out("ship_faldon", c, M["gun"], True, root)
    vac = raptor_meshes(bpy.data.collections["prototipos"], (M["next"], M["nint"], M["pow"], M["dark"]), True)
    for j in range(3):
        a = math.pi / 2 + j / 3 * TAU
        place_engine(f"S_motor_{j + 1}", M["_sl"], c, root, (.98 * math.cos(a), .98 * math.sin(a), 1.05), a)
        a += math.pi / 3
        place_engine(f"S_motor_vac_{j + 4}", vac, c, root, (2.85 * math.cos(a), 2.85 * math.sin(a), .22), a)
    print("motores ship: 6")
    # sotavento: compuerta de satelites, canaleta, venteos, RCS, puntos de captura
    S, D = Batch(), Batch()
    q = rotz(math.pi)
    P = lambda y, zz, h=0: q @ np.array([math.sqrt(R * R - y * y) + h, y, zz])
    zd, hw, hh = 34.6, 2.9, .42                       # ranura: ancho 5.8 m, alto .84
    ys = np.linspace(-hw, hw, 24)
    V = np.concatenate([[P(y, zd - hh, .006) for y in ys], [P(y, zd + hh, .006) for y in ys]])
    D.add(V, [[i + 1, i, i + 24, i + 25] for i in range(23)])
    for s_ in (-1, 1):
        S.path([P(y, zd + s_ * hh, .01) for y in ys], .05, 8)
        S.path([P(s_ * hw, zz, .01) for zz in np.linspace(zd - hh, zd + hh, 4)], .05, 8)
        S.path([P(y, zd + s_ * (hh + .16), .005) for y in np.linspace(-hw - .15, hw + .15, 24)], .018, 6)
    chine(S, math.radians(184), 1.6, 29.0, .55, .14)
    for z0 in np.arange(2.2, 28.8, 1.22):
        g = rotz(math.radians(184))
        S.box(g @ np.array([R + .07, 0, z0]), (.20, .68, .05), g, bevel=.01)
    for az, z0, rr in ((160, 30.4, .30), (205, 22.8, .22), (150, 8.2, .32), (214, 8.2, .32), (165, 17.9, .16), (200, 17.9, .16)):
        g = rotz(math.radians(az))
        D.path([g @ np.array([R - .05, 0, z0]), g @ np.array([R + .035, 0, z0])], rr, 32, caps=True)
        S.path([g @ np.array([R + .01, (rr + .05) * math.cos(t), z0 + (rr + .05) * math.sin(t)]) for t in np.arange(36) / 36 * TAU], .035, 8, closed=True)
    for az in (128, 152, 210, 232):                   # RCS
        for z0 in (28.8, 30.9):
            g = rotz(math.radians(az))
            S.box(g @ np.array([R + .06, 0, z0]), (.24, .24, .42), g, bevel=.04)
            D.path([g @ np.array([R + .12, 0, z0 - .2]), g @ np.array([R + .14, 0, z0 - .36])], .07, 14, r2=.10)
    for az in (140, 165, 195, 220):                   # 4 puertos de repostaje
        g = rotz(math.radians(az))
        S.path([g @ np.array([R - .02, 0, 5.2]), g @ np.array([R + .12, 0, 5.2])], .17, 24, caps=True)
        D.path([g @ np.array([R + .11, 0, 5.2]), g @ np.array([R + .13, 0, 5.2])], .11, 20, caps=True)
    for s_ in (-1, 1):                                # puntos de captura de la torre
        g = rotz(math.radians(100) * s_)
        S.path([g @ np.array([R - .1, 0, 37.2]), g @ np.array([R + .55, 0, 37.2])], .16, 24, caps=True)
        S.box(g @ np.array([R + .05, 0, 37.49]), (.22, .8, .8), g, bevel=.05)
    rng = np.random.default_rng(9)
    for k in range(70):
        a, z0 = math.radians(rng.uniform(112, 248)), rng.uniform(1, 37)
        g = rotz(a)
        s = rng.uniform(.06, .22, 2)
        (S if rng.random() < .5 else D).box(g @ np.array([R + .012, 0, z0]), (.06, s[0], s[1]), g, bevel=.01)
    S.out("ship_detalles", c, M["gun"], True, root)
    D.out("ship_detalles_n", c, M["dark"], True, root)
    return root


def set_wear(prefix_root, soot=0., heat=0., frost=0.):
    for o in [prefix_root, *prefix_root.children_recursive]:
        o["soot"], o["heat"], o["frost"] = float(soot), float(heat), float(frost)


def set_engines(names, glow):
    for nm in names:
        for ch in bpy.data.objects[nm].children:
            ch["glow"] = float(glow)


def build(c=None):
    c = c or coll("vehiculo")
    M = build_materials()
    b = build_booster(M, c)
    s = build_ship(M, c)
    set_wear(b)
    set_wear(s)
    return b, s, M


if __name__ == "__main__":
    import os
    reset()
    b, s, M = build()
    os.makedirs("build", exist_ok=True)
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ Vector(v))[2] for o in bpy.data.objects if o.type == "MESH" and "prototipos" not in [x.name for x in o.users_collection] for v in o.bound_box]
    print("z min/max", min(zs), max(zs), "| caras", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
    eng = lambda p: len([o for o in bpy.data.objects if o.name.startswith(p) and o.type == "EMPTY"])
    assert eng("B_motor") == 33 and eng("S_motor") == 6 and eng("ALETA_") == 3
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("build/vehiculo.blend"))
