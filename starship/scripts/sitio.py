"""Torre, brazos, plataforma y costa de Texas. Suelo z=0; eje del cohete en x=y=0; base del cohete en z=ZP."""
import sys; sys.path.insert(0, "scripts")
from util import *
ZP = 14.0
TX, TW, TH = -18.2, 11.0, 146.0         # centro x, ancho y alto de la torre
PIV = (-9.6, 5.9)                       # bisagras de los brazos (|y|)
ARM_L = 20.0
PIN_Y = 5.02                            # linea de apoyo de los pasadores


def mats():
    M = {}
    M["paint"] = simple("torre_pintura", (.155, .16, .165), .5, .55, .003, 1.5, .22)
    M["galv"] = simple("galvanizado", (.36, .37, .37), .45, .85, .003, 2.5, .2)
    M["darks"] = simple("torre_oscuro", (.05, .05, .053), .6, .3, .003, 2, .2)
    M["pipe"] = simple("tuberia_inox", (.52, .51, .49), .32, 1, .002, 2, .15)
    M["white"] = simple("pintura_blanca", (.62, .62, .60), .45, 0, .002, 1.2, .14)
    M["rust"] = simple("acero_oxido", (.16, .085, .05), .8, .3, .004, 2, .35)
    M["conc"] = simple("hormigon", (.30, .285, .26), .88, 0, .01, .8, .22)
    M["asph"] = simple("asfalto", (.075, .073, .07), .85, 0, .006, 1.2, .2)
    M["rail"] = simple("riel_apoyo", (.30, .29, .28), .35, 1, .002, 3, .2)
    M["rubber"] = simple("goma", (.022, .022, .022), .8, 0, .003, 4, .2)
    M["glass"] = simple("vidrio_osc", (.02, .025, .03), .08, 0, 0, 3, .1)
    for k, c in (("red", (.13, .025, .02)), ("blue", (.028, .042, .075)), ("yellow", (.42, .27, .05))):
        M[k] = simple("carro_" + k, c, .35, 0, 0, 3, .12)
    m, n, out = material("lampara")
    n.set(out.inputs[0], n.new("ShaderNodeEmission", {0: (1, .93, .8, 1), 1: 14.}))
    M["lamp"] = m
    m, n, out = material("baliza")
    n.set(out.inputs[0], n.new("ShaderNodeEmission", {0: (1, .05, .02, 1), 1: 10.}))
    M["beacon"] = m
    return M


def truss(B, a, b, w, h, nseg, rc, rb, up=(0, 0, 1)):
    """Viga de celosia de seccion w x h entre a y b (4 cordones + diagonales)."""
    a, b, up = (np.asarray(q, float) for q in (a, b, up))
    x = (b - a) / np.linalg.norm(b - a)
    y = np.cross(up, x); y /= np.linalg.norm(y)
    z = np.cross(x, y)
    P = lambda t, sy, sz: a + (b - a) * t + y * sy * w / 2 + z * sz * h / 2
    for sy in (-1, 1):
        for sz in (-1, 1):
            B.beam(P(0, sy, sz), P(1, sy, sz), rc * 2, bevel=rc * .2)
    for i in range(nseg + 1):
        t = i / nseg
        for s in (-1, 1):
            B.beam(P(t, s, -1), P(t, s, 1), rb * 2); B.beam(P(t, -1, s), P(t, 1, s), rb * 2)
        if i < nseg:
            u = (i + 1) / nseg
            for s in (-1, 1):
                q = 1 if (i % 2) else -1
                B.path([P(t, s, -q), P(u, s, q)], rb, 8); B.path([P(t, -q, s), P(u, q, s)], rb, 8)


def tower(c, M):
    root = empty("TORRE", c)
    B, G, D, Pp, L, Rd = (Batch() for _ in range(6))
    h = TW / 2
    X = lambda sx, sy, z: np.array([TX + sx * h, sy * h, z])
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in corners:
        B.box(X(sx, sy, TH / 2), (1.15, 1.15, TH), bevel=.06)
    levels = np.linspace(0, TH, 13)
    for i, z in enumerate(levels):
        for (p, q) in zip(corners, corners[1:] + corners[:1]):
            B.beam(X(*p, z), X(*q, z), .62, .85, bevel=.03)
        if i < len(levels) - 1:
            z1 = levels[i + 1]; zm = (z + z1) / 2
            for k, (p, q) in enumerate(zip(corners, corners[1:] + corners[:1])):
                a0, b0, a1, b1 = X(*p, z), X(*q, z), X(*p, z1), X(*q, z1)
                if k == 1:                             # cara del cohete: libre para el carro, K corta
                    B.path([a0, (a1 + b1) / 2], .19, 12); B.path([b0, (a1 + b1) / 2], .19, 12)
                else:
                    B.path([a0, b1], .20, 12); B.path([b0, a1], .20, 12)
                B.beam((a0 + a1) / 2, (b0 + b1) / 2, .3, .42, bevel=.02)
                for qv in (a0, b0):
                    d = (TX, 0, 0) - qv; d[2] = 0; 
                    B.box(qv + np.array([0, 0, .1]), (1.5, 1.5, .9), bevel=.05)
            # plataforma tramex con barandas
            for zz in (z, zm):
                G.box((TX, 0, zz + .46), (TW - 1.2, TW - 1.2, .06))
                for (p, q) in zip(corners, corners[1:] + corners[:1]):
                    a, b = X(*p, zz) * [1, 1, 0], X(*q, zz) * [1, 1, 0]
                    for hz in (.95, 1.45):
                        G.path([a + [0, 0, zz + hz], b + [0, 0, zz + hz]], .028, 6)
                    for t in np.linspace(.08, .92, 8):
                        e = a + (b - a) * t
                        G.path([e + [0, 0, zz + .4], e + [0, 0, zz + 1.45]], .024, 6)
            # escalera en zigzag (interior, lado -Y)
            for k in range(4):
                za, zb = z + k * (z1 - z) / 4, z + (k + 1) * (z1 - z) / 4
                xa, xb = (TX - 3.6, TX + 1.6) if k % 2 else (TX + 1.6, TX - 3.6)
                for y in (-4.6, -3.6):
                    G.beam((xa, y, za + .5), (xb, y, zb + .5), .05, .26)
                    G.path([(xa, y, za + 1.5), (xb, y, zb + 1.5)], .025, 6)
                for t in np.linspace(0, 1, 12):
                    G.box((xa + (xb - xa) * t, -4.1, za + (zb - za) * t + .5), (.28, 1.0, .03))
    # ascensor, columnas de tuberia, bandejas de cable
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.beam((TX - 1 + sx * 1.3, 2.6 + sy * 1.3, 0), (TX - 1 + sx * 1.3, 2.6 + sy * 1.3, TH - 4), .14)
    for z in np.arange(3, TH - 4, 3.05):
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            G.beam((TX - 1 + a[0] * 1.3, 2.6 + a[1] * 1.3, z), (TX - 1 + b[0] * 1.3, 2.6 + b[1] * 1.3, z), .08)
    D.box((TX - 1, 2.6, 52), (2.2, 2.2, 3.2), bevel=.08)
    for i, (y, r) in enumerate(((-3.9, .30), (-3.0, .30), (-2.1, .20), (-1.5, .16), (2.0, .24), (2.8, .24), (3.6, .14))):
        Pp.path([(TX - h - .95, y, 0), (TX - h - .95, y, 92 - i * 2)], r, 18, caps=True)
        for z in np.arange(4, 88, 4.05):
            D.box((TX - h - .75, y, z), (.5, r * 2.5, .12))
    for i, (x, r) in enumerate(((TX - 3.2, .26), (TX - 2.4, .26), (TX - 1.5, .15), (TX + 2.2, .2))):
        Pp.path([(x, h + .9, 0), (x, h + .9, 88 + i * 3)], r, 18, caps=True)
        for z in np.arange(4, 88, 4.05):
            D.box((x, h + .72, z), (r * 2.5, .5, .12))
    # rieles del carro en la cara +X
    for sy in (-1, 1):
        B.beam((TX + h + .75, sy * h, 2), (TX + h + .75, sy * h, TH - 2), .5, .38, bevel=.03)
    # cabezal superior: poleas y pararrayos
    truss(B, (TX - h, -3.2, TH + 2.2), (TX + h + 3.4, -3.2, TH + 2.2), 1.2, 3.2, 6, .16, .08)
    truss(B, (TX - h, 3.2, TH + 2.2), (TX + h + 3.4, 3.2, TH + 2.2), 1.2, 3.2, 6, .16, .08)
    B.beam((TX + h + 3.2, -4, TH + 3.6), (TX + h + 3.2, 4, TH + 3.6), .7, .7, bevel=.04)
    for y in (-1.2, -.4, .4, 1.2):
        D.path([(TX + h + 2.6, y - .09, TH + 3.2), (TX + h + 2.6, y + .09, TH + 3.2)], .85, 32, caps=True)
    D.box((TX - 1.5, 0, TH + 2), (5, 3.6, 3), bevel=.1)
    G.path([(TX - 3, 3, TH), (TX - 3, 3, TH + 11)], .09, 10, r2=.03)
    # luminarias y balizas
    for z in levels[1:-1]:
        for sx, sy in corners:
            p = X(sx, sy, z) + np.array([sx * .75, sy * .75, 1.3])
            D.box(p, (.4, .4, .22), bevel=.03); L.box(p - [0, 0, .13], (.28, .28, .03))
    for sx, sy in corners:
        Rd.rev([(.001, 0), (.18, .05), (.18, .3), (.001, .42)], 12, X(sx, sy, TH + .5))
    for nm, b, mt, sm in (("est", B, "paint", 0), ("gal", G, "galv", 0), ("osc", D, "darks", 0), ("tub", Pp, "pipe", 1), ("luz", L, "lamp", 0), ("bal", Rd, "beacon", 1)):
        b.out("torre_" + nm, c, M[mt], bool(sm), root)
    # brazo QD de la nave
    B = Batch(); zq = ZP + 77.5
    truss(B, (TX + h, -7.2, zq), (-6.6, -3.6, zq), 2.2, 2.6, 5, .15, .07)
    B.box((-6.0, -3.2, zq), (1.3, 2.2, 3.0), bevel=.08)
    B.out("brazo_QD", c, M["paint"], False, root)
    P = Batch()
    for k in range(4):
        P.path([(TX + h, -7.4 + k * .5, zq + 1.6), (-12, -6.2 + k * .5, zq + 1.1), (-8, -4.6 + k * .45, zq + 1.5), (-6, -3.6 + k * .4, zq + .9)], .13, 12)
    P.out("brazo_QD_mang", c, M["pipe"], True, root)
    return root


def arms(c, M):
    """Carro + 2 brazos. CARRO.location.z = altura de la superficie de apoyo. Giro: ARM_I/D.rotation_euler.z"""
    car = empty("CARRO", c, None, (0, 0, 60))
    B, D, G = Batch(), Batch(), Batch()
    xf = TX + TW / 2 + 1.0
    zc = -2.2
    for z in (zc - 4.2, zc, zc + 4.2):
        B.beam((xf + .55, -TW / 2 - 1.1, z), (xf + .55, TW / 2 + 1.1, z), .8, .95, bevel=.05)
    for y in (-TW / 2 - .2, -2, 2, TW / 2 + .2):
        B.beam((xf + .55, y, zc - 4.6), (xf + .55, y, zc + 4.6), .7, .8, bevel=.05)
    for sy in (-1, 1):                                      # patines envolventes
        for z in (zc - 4, zc + 4):
            B.box((TX + TW / 2 + .2, sy * (TW / 2 + 1.05), z), (2.6, .6, 1.5), bevel=.06)
            D.path([(TX + TW / 2 + .95, sy * (TW / 2 + .6), z - .3), (TX + TW / 2 + .95, sy * (TW / 2 + .6), z + .3)], .34, 20, caps=True)
        B.path([(xf + .6, sy * 1.9, zc - 4), (xf + .6, sy * TW / 2, zc)], .16, 12); B.path([(xf + .6, sy * 1.9, zc + 4), (xf + .6, sy * TW / 2, zc)], .16, 12)
        for z in (-3.6, -.8):                               # horquillas de bisagra
            B.box((PIV[0] - .7, sy * PIV[1], z), (2.0, 1.3, .35), bevel=.05)
        D.path([(PIV[0], sy * PIV[1], -4.2), (PIV[0], sy * PIV[1], .1)], .34, 24, caps=True)
        G.path([(xf + 1, sy * 1.4, -2.2), (PIV[0] + 2.6, sy * 4.5, -2.2)], .2, 16, caps=True)          # cilindro hidraulico
        D.path([(PIV[0] + 1.6, sy * 3.9, -2.2), (PIV[0] + 4.2, sy * 5.6, -2.2)], .11, 14, caps=True)
    Cb = Batch()
    for y in (-.9, -.3, .3, .9):
        Cb.path([(xf + 1.2, y, 0), (xf + 1.2, y, 1)], .03, 6)
    cb = Cb.out("CABLES", c, M["darks"], True, car); cb.location.z = zc + 4
    B.out("carro_est", c, M["paint"], False, car); D.out("carro_osc", c, M["darks"], True, car); G.out("carro_cil", c, M["pipe"], True, car)
    for sy, nm in ((1, "ARM_I"), (-1, "ARM_D")):
        a = empty(nm, c, car, (PIV[0], sy * PIV[1], 0))
        B, Rl, Rb, G, L = (Batch() for _ in range(5))
        yo = sy * .42                                       # eje de la celosia respecto a la bisagra
        n = 10
        # cordones: canto 3.2 m en la raiz, 1.7 m en la punta
        f = lambda t, s, top: np.array([t * ARM_L, yo + sy * s * .72, -.38 if top else -.38 - (3.3 - 1.7 * t)])
        for s in (-1, 1):
            for top in (0, 1):
                B.beam(f(0, s, top), f(1, s, top), .34, .34, bevel=.035)
        for i in range(n + 1):
            t = i / n
            for s in (-1, 1):
                B.beam(f(t, s, 0), f(t, s, 1), .17, bevel=.012)
            for top in (0, 1):
                B.beam(f(t, -1, top), f(t, 1, top), .17, bevel=.012)
            if i < n:
                u = (i + 1) / n
                for s in (-1, 1):
                    B.path([f(t, s, i % 2), f(u, s, 1 - i % 2)], .085, 10)
                for top in (0, 1):
                    B.path([f(t, -1 if i % 2 else 1, top), f(u, 1 if i % 2 else -1, top)], .065, 8)
        # riel de apoyo: superficie superior en z=0 sobre |y|=PIN_Y
        ry = sy * (PIN_Y - PIV[1])
        Rl.box((ARM_L * .60, ry, -.14), (ARM_L * .74, .74, .28), bevel=.04)
        for x in np.arange(ARM_L * .25, ARM_L * .96, .8):
            B.box((x, ry + sy * .28, -.36), (.12, .95, .2), bevel=.015)
            D_ = (x + .4, sy * (4.72 - PIV[1]), -.75)
            Rb.box(D_, (.62, .16, .55), bevel=.05)          # topes de goma hacia el casco
            B.box((x + .4, sy * (4.72 - PIV[1]) + sy * .22, -.75), (.12, .42, .3), bevel=.01)
        for x in np.arange(.8, ARM_L, 1.6):                 # pasarela con baranda exterior
            G.path([(x, yo + sy * 1.55, -1.15), (x, yo + sy * 1.55, 0)], .026, 6)
        for hz in (-.5, 0.):
            G.path([(.8, yo + sy * 1.55, hz), (ARM_L - .4, yo + sy * 1.55, hz)], .026, 6)
        G.box((ARM_L / 2, yo + sy * 1.15, -1.13), (ARM_L - .8, .85, .05))
        for k in range(3):
            G.path([(.2, yo + sy * (.2 + k * .2), -.12), (ARM_L * .95, yo + sy * (.2 + k * .2), -.12)], .05, 8)
        for x in (4, 9, 14, 19):
            L.box((x, yo + sy * .9, -.62), (.5, .16, .06))
        B.out(nm + "_est", c, M["paint"], False, a); Rl.out(nm + "_riel", c, M["rail"], False, a)
        Rb.out(nm + "_topes", c, M["rubber"], False, a); G.out(nm + "_pas", c, M["galv"], False, a); L.out(nm + "_luz", c, M["lamp"], False, a)
    return car


def pose_arms(z, opening):
    """opening en grados; 0 = cerrado."""
    bpy.data.objects["CARRO"].location.z = z
    bpy.data.objects["CABLES"].scale.z = TH + 3.2 - z - 1.8
    bpy.data.objects["ARM_I"].rotation_euler.z = math.radians(opening)
    bpy.data.objects["ARM_D"].rotation_euler.z = -math.radians(opening)


def mount(c, M):
    root = empty("PLATAFORMA", c)
    B, D, C, P = Batch(), Batch(), Batch(), Batch()
    # mesa: placa cuadrada con hueco circular
    k = 96
    a = np.arange(k) / k * TAU
    sq = 8.6 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
    zt, zb = ZP - .15, ZP - 3.0
    lay = lambda r, z: np.stack([r * np.cos(a), r * np.sin(a), np.full(k, z)], 1)
    ri = np.full(k, 5.0)
    V = np.concatenate([lay(ri, zb), lay(sq, zb), lay(sq, zt), lay(ri, zt)])
    B.add(V, [[l * k + j, l * k + (j + 1) % k, ((l + 1) % 4) * k + (j + 1) % k, ((l + 1) % 4) * k + j] for l in range(4) for j in range(k)])
    for j in range(20):                                    # mordazas
        t = (j + .5) / 20 * TAU; q = rotz(t)
        D.box(q @ np.array([5.25, 0, ZP + .15]), (.9, .55, .8), q, bevel=.05)
        D.box(q @ np.array([4.72, 0, ZP + .7]), (.5, .35, .5), q, bevel=.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((sx * 7.4, sy * 7.4, ZP / 2 - 1.5), (1.9, 1.9, ZP - 3), bevel=.08)
        for z in (3.5, 7.5):
            B.beam((sx * 7.4, -7.4, z), (sx * 7.4, 7.4, z), .5, .6, bevel=.03)
        B.path([(sx * 7.4, -7.4, .5), (sx * 7.4, 7.4, 10)], .25, 12); B.path([(sx * 7.4, 7.4, .5), (sx * 7.4, -7.4, 10)], .25, 12)
    for z, r in ((ZP - .8, .22), (ZP - 1.6, .3), (ZP - 2.4, .18)):
        P.path([(8.9 * s0, 8.9 * s1, z) for s0, s1 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], r, 12, closed=True)
    for t in np.linspace(-7.5, 7.5, 9):
        for s in (-1, 1):
            P.path([(t, s * 9.1, 0), (t, s * 9.1, ZP - 1)], .11 + .06 * (abs(t) < 3), 10)
    for z in (ZP,):                                       # baranda
        for s in (-1, 1):
            for hz in (.5, 1.05):
                P.path([(-8.5, s * 8.5, z + hz), (8.5, s * 8.5, z + hz)], .03, 6)
            for x in np.linspace(-8.5, 8.5, 12):
                P.path([(x, s * 8.5, z - .1), (x, s * 8.5, z + 1.05)], .028, 6)
    # deflector a dos aguas y muros de la trinchera (salida a ambos lados, +-Y)
    C.add([[-6.3, -13, .05], [6.3, -13, .05], [6.3, 0, 6.6], [-6.3, 0, 6.6], [6.3, 13, .05], [-6.3, 13, .05]], [[0, 1, 2, 3], [3, 2, 4, 5]])
    W = Batch()
    for sx in (-1, 1):
        W.box((sx * 10, 0, 2.4), (2.4, 46, 4.8), bevel=.12)
    B.out("mesa", c, M["paint"], False, root); D.out("mordazas", c, M["darks"], False, root)
    P.out("mesa_tub", c, M["pipe"], True, root); C.out("deflector", c, M["rail"], False, root); W.out("muros", c, M["conc"], False, root)
    return root


# ------------------------------------------------------------ entorno
SHORE = 620.                                               # la playa esta hacia +Y


def ground_mat():
    m, n, out = material("terreno")
    g = n.new("ShaderNodeNewGeometry").outputs["Position"]
    y, x, z = n.sep(g)
    big = n.noise(g, .004, 7, .58, .6)
    mid = n.noise(g, .035, 7, .62, .4)
    fine = n.noise(g, .9, 6, .68)
    mic = n.noise(g, 9, 4, .7)
    sand = n.mix(fine, (.27, .235, .175), (.36, .32, .25))
    grass = n.mix(fine, (.060, .066, .026), (.155, .138, .062))
    mud = n.mix(mid, (.115, .098, .076), (.20, .175, .14))
    f = n.ss(n.m("ADD", n.m("MULTIPLY", big, .6), n.m("MULTIPLY", mid, .55)), .50, .64)
    col = n.mix(f, mud, grass)
    beach = n.ss(n.m("ADD", x, n.m("MULTIPLY", n.m("SUBTRACT", big, .5), 160)), SHORE - 130, SHORE - 60)
    col = n.mix(beach, col, sand)
    wet = n.ss(n.m("ADD", x, n.m("MULTIPLY", n.m("SUBTRACT", mid, .5), 30)), SHORE - 14, SHORE - 2)
    pond = n.m("MULTIPLY", n.ss(n.m("ADD", big, n.m("MULTIPLY", n.m("SUBTRACT", mid, .5), .22)), .415, .385), n.m("SUBTRACT", 1, beach))
    w = n.m("MAXIMUM", wet, pond)
    col = n.mix(n.m("MULTIPLY", w, .65), col, (.05, .045, .035))
    h = n.m("ADD", n.m("MULTIPLY", fine, .25), n.m("MULTIPLY", mic, .05))
    principled(n, out, Base_Color=col, Roughness=n.fmix(w, .95, .12), Normal=n.bump(n.m("MULTIPLY", h, n.m("SUBTRACT", 1, w)), 1.))
    return m


def sea_mat():
    m, n, out = material("mar")
    g = n.new("ShaderNodeNewGeometry").outputs["Position"]
    y, x, z = n.sep(g)
    v = n.xyz(n.m("MULTIPLY", x, 1.), n.m("MULTIPLY", y, .35), 0)
    h = n.m("ADD", n.m("MULTIPLY", n.noise(v, .06, 5, .6, .4), 1.6), n.m("MULTIPLY", n.noise(v, .6, 5, .65), .28))
    foam = n.noise(n.xyz(n.m("MULTIPLY", x, 1), n.m("MULTIPLY", y, .12), 0), .05, 6, .62, 1.)
    near = n.ss(x, SHORE + 130, SHORE)
    f = n.m("MULTIPLY", n.ss(n.m("ADD", foam, n.m("MULTIPLY", near, .14)), .60, .68), n.fmix(near, .10, .9))
    col = n.mix(near, (.012, .035, .045), (.075, .095, .075))
    principled(n, out, Base_Color=n.mix(f, col, (.75, .77, .77)), Roughness=n.fmix(f, .10, .8), IOR=1.33, Normal=n.bump(h, 1.))
    return m


def vehicle_mesh(B, W, Gl, p, az, kind="pickup"):
    q = rotz(az)
    T = lambda v: q @ np.asarray(v, float) + np.asarray(p, float)
    if kind == "pickup":
        B.box(T((0, 0, .72)), (5.7, 1.92, .46), q, .10); B.box(T((2.05, 0, .98)), (1.55, 1.86, .42), q, .16)
        B.box(T((.45, 0, 1.66)), (1.75, 1.52, .12), q, .05); B.box(T((.45, 0, 1.05)), (2.3, 1.90, .40), q, .06)
        Gl.box(T((.45, 0, 1.38)), (2.10, 1.58, .58), q, .20)
        for s in (-1, 1): B.box(T((-1.75, s * .90, 1.02)), (2.1, .10, .46), q, .03)
        B.box(T((-2.80, 0, 1.02)), (.08, 1.85, .46), q, .03); W.box(T((2.82, 0, .58)), (.12, 1.8, .26), q, .04); W.box(T((-1.75, 0, .97)), (2.0, 1.72, .06), q)
        ax, r = (1.75, -1.75), .40
    elif kind == "van":
        B.box(T((0, 0, 1.45)), (6.2, 2.1, 2.0), q, .25); Gl.box(T((2.3, 0, 1.85)), (1.75, 2.0, .7), q, .1)
        ax, r = (2.0, -1.9), .42
    else:                                                  # camion cisterna
        B.box(T((4.6, 0, 1.9)), (2.5, 2.4, 2.4), q, .2); Gl.box(T((5.2, 0, 2.35)), (1.5, 2.2, .8), q, .1)
        B.path([T((-5.6, 0, 2.2)), T((2.9, 0, 2.2))], 1.2, 28, caps=True)
        ax, r = (4.6, -2.8, -4.1), .52
    for x in ax:
        for s in (-1, 1):
            yy = s * (.86 if kind != "truck" else 1.0)
            W.path([T((x, yy - .13, r)), T((x, yy + .13, r))], r, 20, caps=True)


def environment(c, M, grass=None, seed=2):
    root = empty("ENTORNO", c)
    rng = np.random.default_rng(seed)
    # terreno con relieve leve
    n = 260
    u = np.linspace(-1, 1, n)
    ax = np.sign(u) * np.abs(u) ** 2.6 * 15000
    gx, gy = np.meshgrid(ax, ax, indexing="ij")
    hz = .5 * np.sin(gx * .013 + 1) * np.cos(gy * .017) + .3 * np.sin(gx * .05 + gy * .03)
    hz = hz * np.clip((np.hypot(gx, gy) - 110) / 200, 0, 1) - .02
    dune = 2.4 * np.exp(-((gy - SHORE + 120) / 28) ** 2) * (.7 + .5 * np.sin(gx * .021) * np.cos(gx * .0077))
    hz = np.where(gy > SHORE - 60, -(gy - SHORE + 0) * .012, hz + dune)
    hz = np.maximum(hz, -25)
    i, k = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij")
    F = np.stack([i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1], -1).reshape(-1, 4)
    mesh("terreno", np.stack([gx, gy, hz], -1).reshape(-1, 3), F, c, ground_mat(), True, root)
    S = Batch(); S.add([[-60000, SHORE - 40, 0], [60000, SHORE - 40, 0], [60000, 90000, 0], [-60000, 90000, 0]], [[0, 1, 2, 3]])
    S.out("mar", c, sea_mat(), False, root)
    # losa, caminos
    C, A = Batch(), Batch()
    C.box((-10, 0, -.05), (120, 130, .3), bevel=.05)
    for w in ((-250, -85, 420, 8), (-60, -400, 8, 640), (60, 210, 300, 7)):
        A.box((w[0], w[1], .10), (w[2], w[3], .12))
    C.out("losa", c, M["conc"], False, root); A.out("caminos", c, M["asph"], False, root)
    # parque de tanques, tuberias, contenedores, mastiles
    W, P, D, Rr, L, Yb = (Batch() for _ in range(6))
    prof = lambda r, h: [(.001, 0), (r, 0), (r, h), (r * .92, h + r * .22), (r * .6, h + r * .42), (.001, h + r * .5)]
    for ix in range(5):
        for iy in range(2):
            W.rev(prof(3.6, 24 + 4 * ((ix + iy) % 2)), 48, (-95 - ix * 11, 55 + iy * 12, 0))
    for k in range(6):
        y = 92 + k * 5.4
        W.path([(-150, y, 2.8), (-122, y, 2.8)], 1.9, 32, caps=True)
        D.box((-145, y, .8), (1, 3, 1.6)); D.box((-127, y, .8), (1, 3, 1.6))
    for k in range(3):
        a = np.linspace(-math.pi / 2, math.pi / 2, 24)
        W.rev([(max(6.2 * math.cos(t), .001), 9.5 + 6.2 * math.sin(t)) for t in a], 48, (-90 - 18 * k, 112, 0))
        for j in range(8):
            t = j / 8 * TAU; D.path([(-90 - 18 * k + 6 * math.cos(t), 112 + 6 * math.sin(t), 0), (-90 - 18 * k + 6 * math.cos(t), 112 + 6 * math.sin(t), 9.5)], .22, 10)
    for k in range(5):
        P.path([(-88, 48 - k * .9, 1.4), (-40, 48 - k * .9, 1.4), (-32, 14 - k * .6, 1.4), (TX - 5, 8 - k * .6, 1.4)], .28 - .03 * k, 14)
    for x in np.arange(-86, -40, 6):
        D.box((x, 46.2, .6), (.3, 5, 1.2))
    for k in range(9):
        (Rr if k % 3 else W).box((-60 + (k % 5) * 7, -62 - 3 * (k // 5), 1.35), (6.06, 2.44, 2.6), bevel=.04)
    for x, y in ((48, 58), (48, -58), (-68, -58), (-68, 40), (120, 0)):
        P.path([(x, y, 0), (x, y, 32)], .30, 14, r2=.16)
        D.box((x, y, 32), (.5, 4.2, 1.6), bevel=.05); L.box((x - .28, y, 32), (.04, 3.8, 1.3))
    # grua de oruga lejana
    D.box((-190, -30, 2.2), (9, 6.5, 3.6), bevel=.2); truss(Yb, (-187, -30, 3.5), (-150, -30, 74), 2.2, 2.2, 22, .12, .055)
    for nm, b, mt, sm in (("blanco", W, "white", 1), ("tubos", P, "pipe", 1), ("osc", D, "darks", 0), ("oxido", Rr, "rust", 0), ("luz", L, "lamp", 0), ("grua", Yb, "yellow", 0)):
        b.out("sitio_" + nm, c, M[mt], bool(sm), root)
    # vehiculos
    Bs = {k: Batch() for k in ("white", "red", "blue", "darks")}
    Wh, Gl = Batch(), Batch()
    ks = list(Bs)
    spots = [(26, -34, .3), (31, -37, .2), (-34, -40, 1.5), (40, 30, 2.6), (-48, 22, .1), (-120, -84, 0), (-180, -87, 0), (-59, -150, 1.57), (-62, -230, 1.57), (90, 211, 0), (20, 46, 1.1), (54, -22, 1.4)]
    for i, (x, y, a) in enumerate(spots):
        vehicle_mesh(Bs[ks[i % 4] if i % 3 else "white"], Wh, Gl, (x, y, .14), a, ("pickup", "pickup", "van")[i % 3])
    for x, y, a in ((-80, 38, .05), (44, -46, 1.2)):
        vehicle_mesh(Bs["white"], Wh, Gl, (x, y, .14), a, "truck")
    for k, b in Bs.items():
        if b.n: b.out("autos_" + k, c, M[k], False, root)
    Wh.out("autos_ruedas", c, M["rubber"], False, root); Gl.out("autos_vidrio", c, M["glass"], False, root)
    if grass:
        for g in grass:
            grass_patch(c, root, rng, *g)
    return root


def grass_patch(c, root, rng, cx, cy, rad, n, h=.55, wd=.011):
    """Matas de pasto costero: n matas de 9 hojas."""
    r = rad * np.sqrt(rng.random(n)); t = rng.random(n) * TAU
    P = np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)
    dens = np.sin(P[:, 0] * .11 + 2 * np.sin(P[:, 1] * .05)) + np.cos(P[:, 1] * .13) + rng.normal(0, .8, n)
    P = P[(dens > -.4) & (P[:, 1] < SHORE - 45) & (np.abs(P[:, 0] + 60) > 6) & (np.abs(P[:, 1] + 85) > 6)]
    P = P[~((np.abs(P[:, 0] + 10) < 62) & (np.abs(P[:, 1]) < 67))]
    m, k = len(P), 14
    a = rng.random((m, k)) * TAU
    H = h * rng.uniform(.45, 1.35, (m, k)) * rng.uniform(.6, 1.3, (m, 1))
    lean = rng.uniform(.15, .75, (m, k)) * H
    b0 = P[:, None] + rng.normal(0, .09 * (wd / .011) ** .6, (m, k, 2))
    d = np.stack([np.cos(a), np.sin(a)], -1); s = np.stack([-np.sin(a), np.cos(a)], -1) * wd
    z = lambda f: np.broadcast_to(f, (m, k))[..., None]
    mid = b0 + d * (lean * .35)[..., None]; tip = b0 + d * lean[..., None] + np.array([.10, .04]) * H[..., None]
    V = np.stack([np.concatenate([b0 - s, z(np.float64(-.05))], -1), np.concatenate([b0 + s, z(np.float64(-.05))], -1), np.concatenate([mid + s * .8, (H * .62)[..., None]], -1),
                  np.concatenate([mid - s * .8, (H * .62)[..., None]], -1), np.concatenate([tip, H[..., None]], -1)], 2).reshape(-1, 3)
    base = np.arange(m * k)[:, None] * 5
    mt = bpy.data.materials.get("pasto")
    if not mt:
        mt, nn, out = material("pasto")
        t_ = nn.attr("tono"); g = nn.new("ShaderNodeNewGeometry").outputs["Position"]
        col = nn.ramp(t_, [(0, (.060, .070, .024)), (.5, (.115, .112, .042)), (.85, (.20, .165, .075)), (1, (.30, .25, .14))])
        principled(nn, out, Base_Color=col, Roughness=.7)
    tone = np.repeat(np.clip(rng.normal(.45, .22, (m, 1)) + rng.normal(0, .12, (m, k)), 0, 1).ravel(), 5)
    mesh("pasto", V, [np.concatenate([base + [0, 1, 2, 3]]), np.concatenate([base + [3, 2, 4]])], c, mt, False, root, {"tono": tone})


def build(grass=None):
    c = coll("sitio")
    M = mats()
    tower(c, M); arms(c, M); mount(c, M); environment(c, M, grass)
    return M
