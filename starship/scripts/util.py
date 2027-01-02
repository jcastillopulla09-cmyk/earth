"""Utilidades de malla y nodos para Blender (bpy)."""
import bpy, numpy as np, math
from mathutils import Matrix, Vector

TAU = 2 * math.pi


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def empty(name, c, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    c.objects.link(o)
    o.location = loc
    o.parent = parent
    return o


def mesh(name, V, F, c, mat=None, smooth=False, parent=None, attrs=None, sharp=None):
    """V (n,3); F: array (m,k) o lista de arrays con distinto k."""
    V = np.asarray(V, np.float32)
    groups = F if isinstance(F, list) else [F]
    groups = [np.asarray(g, np.int32) for g in groups if len(g)]
    loops = np.concatenate([g.ravel() for g in groups])
    tot = np.concatenate([np.full(len(g), g.shape[1], np.int32) for g in groups])
    start = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", loops)
    me.polygons.add(len(tot))
    me.polygons.foreach_set("loop_start", start)
    me.update(calc_edges=True)
    me.validate()
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), bool(smooth)))
    for k, a in (attrs or {}).items():
        at = me.attributes.new(k, "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(a, np.float32).ravel())
    if smooth and sharp:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    o.parent = parent
    return o


class Batch:
    """Acumula piezas en una sola malla."""

    def __init__(self):
        self.V, self.Q, self.T, self.N, self.n = [], [], [], {}, 0

    def add(self, V, F):
        V = np.asarray(V, float)
        F = np.asarray(F, int) + self.n
        self.V.append(V)
        self.N.setdefault(F.shape[1], []).append(F)
        self.n += len(V)

    def box(self, c, s, R=None, bevel=0.0):
        s = np.asarray(s, float) / 2
        if bevel > 0:
            b = min(bevel, s.min() * .45)
            pts, idx = [], {}
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        sg = np.array([sx, sy, sz])
                        for a in range(3):
                            p = sg * (s - b)
                            p[a] = sg[a] * s[a]
                            idx[(sx, sy, sz, a)] = len(pts)
                            pts.append(p)
            P = np.array(pts)
            quads, tris = [], []
            for a in range(3):
                u, v = (a + 1) % 3, (a + 2) % 3
                for sa in (-1, 1):
                    q = []
                    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        k = [0, 0, 0]
                        k[a], k[u], k[v] = sa, su, sv
                        q.append(idx[(*k, a)])
                    quads.append(q if sa > 0 else q[::-1])
            for a in range(3):  # aristas paralelas a a
                u, v = (a + 1) % 3, (a + 2) % 3
                for su in (-1, 1):
                    for sv in (-1, 1):
                        k0, k1 = [0] * 3, [0] * 3
                        k0[a], k0[u], k0[v] = -1, su, sv
                        k1[a], k1[u], k1[v] = 1, su, sv
                        q = [idx[(*k0, u)], idx[(*k1, u)], idx[(*k1, v)], idx[(*k0, v)]]
                        quads.append(q if su * sv > 0 else q[::-1])
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        t = [idx[(sx, sy, sz, a)] for a in range(3)]
                        tris.append(t if sx * sy * sz > 0 else t[::-1])
            P = P if R is None else P @ np.asarray(R).T
            P = P + np.asarray(c)
            n0 = self.n
            self.add(P, quads)
            self.N.setdefault(3, []).append(np.array(tris) + n0)
            return
        P = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * s
        P = P if R is None else P @ np.asarray(R).T
        self.add(P + np.asarray(c), [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])

    def tube(self, a, b, r, n=10, r2=None, caps=False):
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.path([a, b], r, n, r2=r2, caps=caps)

    def path(self, P, r, n=8, r2=None, caps=False, closed=False):
        P = np.asarray(P, float)
        m = len(P)
        T = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        up = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0])
        rr = np.linspace(r, r if r2 is None else r2, m)
        ang = np.arange(n) / n * TAU
        V = []
        for i in range(m):
            u = np.cross(T[i], up)
            if np.linalg.norm(u) < 1e-6:
                u = np.cross(T[i], [0, 1., 0])
            u /= np.linalg.norm(u)
            w = np.cross(T[i], u)
            up = np.cross(u, T[i])
            V.append(P[i] + rr[i] * (np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * w))
        n0 = self.n
        F = []
        for i in range(m if closed else m - 1):
            j = (i + 1) % m
            for k in range(n):
                l = (k + 1) % n
                F.append([i * n + k, i * n + l, j * n + l, j * n + k])
        self.add(np.concatenate(V), F)
        if caps:
            self.N.setdefault(n, []).append(np.array([[n0 + k for k in range(n)][::-1], [n0 + (m - 1) * n + k for k in range(n)]]))

    def beam(self, a, b, w, h=None, bevel=0.0):
        """Viga rectangular entre dos puntos."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = np.linalg.norm(d)
        x = d / L
        up = np.array([0, 0, 1.]) if abs(x[2]) < .95 else np.array([0, 1., 0])
        y = np.cross(up, x)
        y /= np.linalg.norm(y)
        z = np.cross(x, y)
        self.box((a + b) / 2, (L, w, h or w), np.stack([x, y, z], 1), bevel)

    def rev(self, prof, n=48, c=(0, 0, 0), flip=False):
        """Superficie de revolucion en z: prof = [(r,z)]."""
        V, F = revolve(prof, n)
        if flip:
            F = F[:, ::-1]
        self.add(V + np.asarray(c), F)

    def out(self, name, c, mat, smooth=False, parent=None, sharp=35):
        if not self.V: return None
        return mesh(name, np.concatenate(self.V), [np.concatenate(v) for v in self.N.values()], c, mat, smooth, parent, sharp=sharp)


def revolve(prof, n=48):
    prof = np.asarray(prof, float)
    th = np.arange(n) / n * TAU
    r, z = prof[:, 0][:, None], prof[:, 1][:, None]
    V = np.stack([r * np.cos(th), r * np.sin(th), np.broadcast_to(z, (len(prof), n))], -1).reshape(-1, 3)
    i, k = np.meshgrid(np.arange(len(prof) - 1), np.arange(n), indexing="ij")
    l = (k + 1) % n
    F = np.stack([i * n + k, i * n + l, (i + 1) * n + l, (i + 1) * n + k], -1).reshape(-1, 4)
    return V, F


# ------------------------------------------------------------ nodos
class Nodes:
    """Mini-DSL: n.math('ADD',a,b), n.noise(...). Las entradas pueden ser sockets o numeros."""

    def __init__(self, tree):
        self.t = tree

    def new(self, typ, inputs=None, **props):
        nd = self.t.nodes.new(typ)
        for k, v in props.items():
            setattr(nd, k, v)
        for k, v in (inputs or {}).items():
            self.set(nd.inputs[k], v)
        return nd

    def set(self, sock, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node):
            self.t.links.new(v.outputs[0], sock)
        else:
            if sock.type == "RGBA" and isinstance(v, (int, float)):
                v = (v, v, v, 1)
            elif sock.type == "RGBA" and len(v) == 3:
                v = (*v, 1)
            sock.default_value = v

    def m(self, op, a, b=None, c=None, clamp=False):
        nd = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            self.set(nd.inputs[i], v)
        return nd.outputs[0]

    def vm(self, op, a, b=None):
        nd = self.new("ShaderNodeVectorMath", operation=op)
        self.set(nd.inputs[0], a)
        self.set(nd.inputs[1], b)
        return nd.outputs[1] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else nd.outputs[0]

    def xyz(self, x, y, z):
        return self.new("ShaderNodeCombineXYZ", {0: x, 1: y, 2: z}).outputs[0]

    def sep(self, v):
        return self.new("ShaderNodeSeparateXYZ", {0: v}).outputs

    def noise(self, vec, scale=1., detail=3., rough=.5, dist=0., dim="3D", w=None):
        nd = self.new("ShaderNodeTexNoise", noise_dimensions=dim)
        for k, v in (("Vector", vec), ("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", dist)):
            self.set(nd.inputs[k], v)
        if w is not None:
            self.set(nd.inputs["W"], w)
        return nd.outputs[0]

    def white(self, vec):
        return self.new("ShaderNodeTexWhiteNoise", {"Vector": vec}, noise_dimensions="3D").outputs[0]

    def ss(self, x, a, b, lo=0., hi=1.):
        nd = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for i, v in enumerate((x, a, b, lo, hi)):
            self.set(nd.inputs[i], v)
        return nd.outputs[0]

    def mr(self, x, a, b, lo=0., hi=1.):
        nd = self.new("ShaderNodeMapRange")
        for i, v in enumerate((x, a, b, lo, hi)):
            self.set(nd.inputs[i], v)
        return nd.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        nd = self.new("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        self.set(nd.inputs[0], f)
        self.set(nd.inputs[6], a)
        self.set(nd.inputs[7], b)
        return nd.outputs[2]

    def fmix(self, f, a, b):
        nd = self.new("ShaderNodeMix", data_type="FLOAT")
        self.set(nd.inputs[0], f)
        self.set(nd.inputs[2], a)
        self.set(nd.inputs[3], b)
        return nd.outputs[0]

    def attr(self, name, kind="GEOMETRY"):
        return self.new("ShaderNodeAttribute", attribute_name=name, attribute_type=kind).outputs[2]

    def bump(self, h, dist=.01, strength=1., normal=None):
        nd = self.new("ShaderNodeBump")
        self.set(nd.inputs["Height"], h)
        self.set(nd.inputs["Distance"], dist)
        self.set(nd.inputs["Strength"], strength)
        self.set(nd.inputs["Normal"], normal)
        return nd.outputs[0]

    def obj(self):
        return self.new("ShaderNodeTexCoord").outputs["Object"]

    def ramp(self, f, stops):
        nd = self.new("ShaderNodeValToRGB")
        cr = nd.color_ramp
        while len(cr.elements) < len(stops):
            cr.elements.new(.5)
        for e, (p, col) in zip(cr.elements, stops):
            e.position = p
            e.color = (*col, 1) if len(col) == 3 else col
        self.set(nd.inputs[0], f)
        return nd.outputs[0]


def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    n = Nodes(m.node_tree)
    out = n.new("ShaderNodeOutputMaterial")
    return m, n, out


def principled(n, out, **kw):
    b = n.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        n.set(b.inputs[k.replace("_", " ")], v)
    n.set(out.inputs[0], b)
    return b


def simple(name, color, rough=.5, metal=0., bump=0., scale=8., var=.15):
    """Material con variacion sucia: nunca liso."""
    m, n, out = material(name)
    p = n.obj()
    a = n.noise(p, scale * .15, 5, .6)
    d = n.noise(p, scale, 4, .6)
    f = n.m("MULTIPLY_ADD", n.m("SUBTRACT", a, .5), 4 * var, 1)
    col = n.mix(1, color, n.new("ShaderNodeCombineColor", {0: f, 1: f, 2: f}), "MULTIPLY")
    r = n.m("ADD", rough, n.m("MULTIPLY", n.m("SUBTRACT", d, .5), .35))
    kw = dict(Base_Color=col, Roughness=r, Metallic=metal)
    if bump:
        kw["Normal"] = n.bump(d, bump)
    principled(n, out, **kw)
    return m


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
