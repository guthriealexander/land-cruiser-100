"""Geometry library: spline patches, trimmed panels with hemmed edges, mesh helpers.
Vehicle coordinates in mm: x rearward from the front axle, y to the vehicle's left, z up from the ground."""
import re
from contextlib import contextmanager
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt

# ---------- drawing calibration (Toyota NCF147E p.10, solved from published length, wheelbase, overhang, height)
S0 = 2850/(1147-251); CAM_D, CAM_C, CAM_Z = 15347.0, 612.7, 257.0
def side(px, py, y):
    k = (CAM_D+947-abs(y))/CAM_D
    return ((CAM_C-251)*S0+(px-CAM_C)*S0*k, (570-CAM_Z)*S0+(CAM_Z-py)*S0*k)
FS = 1940/766.0                       # mm per px, front drawing NCF229E p.144
def fy(u): return (435-u)*FS          # front drawing: lateral position
RS = 1940/761.0
def ry(u): return (438.5-u)*RS        # rear drawing: lateral position

# ---------- splines
def cubic(xk, yk):
    """natural cubic spline through knots; yk may have trailing dimensions"""
    xk = np.asarray(xk, float); yk = np.asarray(yk, float); n = len(xk); h = np.diff(xk)
    A = np.zeros((n, n)); r = np.zeros_like(yk); A[0, 0] = A[-1, -1] = 1
    for i in range(1, n-1):
        A[i, i-1] = h[i-1]; A[i, i] = 2*(h[i-1]+h[i]); A[i, i+1] = h[i]
        r[i] = 6*((yk[i+1]-yk[i])/h[i]-(yk[i]-yk[i-1])/h[i-1])
    M = np.linalg.solve(A, r.reshape(n, -1)).reshape(yk.shape)
    def f(x):
        x = np.asarray(x, float); i = np.clip(np.searchsorted(xk, x)-1, 0, n-2)
        e = (1,)*(yk.ndim-1); a = (xk[i+1]-x).reshape(x.shape+e); b = (x-xk[i]).reshape(x.shape+e); hh = h[i].reshape(x.shape+e)
        return (M[i]*a**3+M[i+1]*b**3)/(6*hh)+(yk[i]/hh-M[i]*hh/6)*a+(yk[i+1]/hh-M[i+1]*hh/6)*b
    return f
def pchip(xk, yk):
    """monotone cubic (no overshoot); yk may have trailing dimensions"""
    xk = np.asarray(xk, float); yk = np.asarray(yk, float); n = len(xk); e = (1,)*(yk.ndim-1)
    h = np.diff(xk).reshape((n-1,)+e); d = np.diff(yk, axis=0)/h; m = np.zeros_like(yk)
    if n > 2:
        w1 = 2*h[1:]+h[:-1]; w2 = h[1:]+2*h[:-1]; p = d[1:]*d[:-1]
        with np.errstate(divide='ignore', invalid='ignore'):
            m[1:-1] = np.where(p > 0, (w1+w2)/(w1/d[:-1]+w2/d[1:]), 0)
    m[0], m[-1] = d[0], d[-1]
    def f(x):
        x = np.asarray(x, float); i = np.clip(np.searchsorted(xk, x)-1, 0, n-2)
        hh = h[i].reshape(x.shape+e); t = ((x-xk[i])).reshape(x.shape+e)/hh
        return (2*t**3-3*t**2+1)*yk[i]+(t**3-2*t**2+t)*hh*m[i]+(-2*t**3+3*t**2)*yk[i+1]+(t**3-t**2)*hh*m[i+1]
    return f
def smooth(a, b, t):
    t = np.clip((np.asarray(t, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ---------- surface patch
class Patch:
    """net[i][j] = xyz control points interpolated in both directions. Parameters are approximate arc length in mm."""
    def __init__(s, net, disp=None, ku='cubic', kv='pchip'):
        s.net = np.asarray(net, float); s.disp = disp; nu, nv = s.net.shape[:2]
        s.uk = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.net, axis=0), axis=2).mean(1))]
        s.vk = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.net, axis=1), axis=2).mean(0))]
        s.fv = (cubic if kv == 'cubic' else pchip)(s.vk, np.swapaxes(s.net, 0, 1)); s.ku = cubic if ku == 'cubic' else pchip
        s.nvs = 160; s.vv = np.linspace(0, s.vk[-1], s.nvs); rows = s.fv(s.vv)              # (nvs,nu,3)
        s.nus = 900; s.uu = np.linspace(0, s.uk[-1], s.nus)
        s.g = np.swapaxes(s.ku(s.uk, np.swapaxes(rows, 0, 1))(s.uu), 0, 1)                    # (nvs,nus,3)
        if disp is not None: s.g = s.g+disp(s.g)
        s.U, s.V = s.uk[-1], s.vk[-1]; s.sg = 1.0
        a, b = np.meshgrid(np.linspace(.05, .95, 12)*s.U, np.linspace(.05, .95, 12)*s.V); q = np.c_[a.ravel(), b.ravel()]
        if ((s.normal(q)*(s(q)-[1550, 0, 850])).sum(1)).mean() < 0: s.sg = -1.0          # normals always point out of the car
    def __call__(s, uv):
        uv = np.asarray(uv, float); a = np.clip(uv[..., 0]/s.U, 0, 1)*(s.nus-1); b = np.clip(uv[..., 1]/s.V, 0, 1)*(s.nvs-1)
        return s._bic(a, b)
    def _bic(s, a, b):
        i = np.clip(a.astype(int), 0, s.nus-2); j = np.clip(b.astype(int), 0, s.nvs-2); fa = a-i; fb = b-j
        def w(t): return [(-t**3+2*t**2-t)/2, (3*t**3-5*t**2+2)/2, (-3*t**3+4*t**2+t)/2, (t**3-t**2)/2]
        wa, wb = w(fa), w(fb); out = 0
        for m in range(4):
            for n in range(4):
                out = out+(wa[m]*wb[n])[..., None]*s.g[np.clip(j+n-1, 0, s.nvs-1), np.clip(i+m-1, 0, s.nus-1)]
        return out
    def normal(s, uv, flip=1, e=3.0):
        uv = np.asarray(uv, float); lo, hi = np.array([0, 0.]), np.array([s.U, s.V])
        du = s(np.clip(uv+[e, 0], lo, hi))-s(np.clip(uv-[e, 0], lo, hi)); dv = s(np.clip(uv+[0, e], lo, hi))-s(np.clip(uv-[0, e], lo, hi))
        n = np.cross(du, dv)*flip*s.sg; return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    def inv(s, pts, axes, region=None):
        """parameters of points given two known coordinates, e.g. axes=(0,2) for a side view; region limits u"""
        pts = np.atleast_2d(np.asarray(pts, float)); ax = list(axes); u0, u1 = region or (0, s.U); lo, hi = np.zeros(2), np.array([s.U, s.V])
        i0, i1 = int(u0/s.U*(s.nus-1)), int(u1/s.U*(s.nus-1))+1; sub = s.g[::2, i0:i1:2][..., ax]; w = sub.shape[1]; sub = sub.reshape(-1, 2).astype(np.float32); k = []
        for c in range(0, len(pts), 64): k.append(((pts[c:c+64, None].astype(np.float32)-sub[None])**2).sum(2).argmin(1))
        k = np.concatenate(k); uv = np.c_[((k % w)*2+i0)/(s.nus-1)*s.U, (k//w)*2/(s.nvs-1)*s.V]; h = 2.0
        for _ in range(10):
            r = pts-s(uv)[:, ax]
            if np.hypot(r[:, 0], r[:, 1]).max() < .02: break
            Ju = (s(uv+[h, 0])-s(uv-[h, 0]))[:, ax]/(2*h); Jv = (s(uv+[0, h])-s(uv-[0, h]))[:, ax]/(2*h)
            A = (Ju*Ju).sum(1)+1e-4; D = (Jv*Jv).sum(1)+1e-4; C = (Ju*Jv).sum(1); p = (Ju*r).sum(1); q = (Jv*r).sum(1); de = np.maximum(A*D-C*C, 1e-5)
            st = np.c_[(D*p-C*q)/de, (A*q-C*p)/de]; n = np.linalg.norm(st, axis=1, keepdims=True); uv = np.clip(uv+st*np.minimum(1, 40/np.maximum(n, 1e-6)), lo, hi)
        return uv

# ---------- 2D polygons
def area(p): x, y = p[:, 0], p[:, 1]; return .5*np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
def ccw(p): p = np.asarray(p, float); return p if area(p) > 0 else p[::-1]
def resample(p, step, closed=True):
    p = np.asarray(p, float); q = np.vstack([p, p[:1]]) if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    n = max(int(round(d[-1]/step)), 4); t = np.linspace(0, d[-1], n+1); t = t[:-1] if closed else t
    return np.stack([np.interp(t, d, q[:, k]) for k in range(q.shape[1])], 1)
def fillet(p, r, seg=6):
    """round polygon corners; r is a number or one radius per vertex"""
    p = np.asarray(p, float); n = len(p); rs = np.full(n, r, float) if np.isscalar(r) else np.asarray(r, float); out = []
    for i in range(n):
        a, b, c = p[i-1], p[i], p[(i+1) % n]; u = a-b; v = c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u = u/lu; v = v/lv
        ang = math.acos(np.clip(u@v, -1, 1)); t = min(rs[i]/max(math.tan(ang/2), 1e-6), lu*.49, lv*.49)
        if rs[i] <= 0 or ang > 3.05: out.append(b); continue
        s, e = b+u*t, b+v*t
        for k in range(seg+1): w = k/seg; out.append((1-w)**2*s+2*w*(1-w)*b+w*w*e)
    return np.array(out)
def offset(p, d):
    """shrink (d>0) a dense CCW polygon"""
    p = ccw(p); e = np.roll(p, -1, 0)-p; ln = np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); n = np.c_[-e[:, 1], e[:, 0]]/ln
    m = n+np.roll(n, 1, 0); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-6); c = np.clip((m*n).sum(1), .35, 1)
    return p+m*(d/c)[:, None]
def inside(pts, poly):
    a, b = poly, np.roll(poly, -1, 0); dy = b[:, 1]-a[:, 1]; dy = np.where(dy == 0, 1e-12, dy); out = []
    for c in range(0, len(pts), 4000):
        x, y = pts[c:c+4000, 0:1], pts[c:c+4000, 1:2]; hit = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0]-a[:, 0])*(y-a[:, 1])/dy+a[:, 0]); out.append(hit.sum(1) % 2 == 1)
    return np.concatenate(out) if out else np.zeros(0, bool)
def dist(pts, poly):
    a = poly; e = np.roll(poly, -1, 0)-a; l2 = np.maximum((e*e).sum(1), 1e-9); out = []
    for c in range(0, len(pts), 2000):
        d = pts[c:c+2000, None]-a; t = np.clip((d*e).sum(2)/l2, 0, 1); out.append(np.sqrt((((d-t[..., None]*e))**2).sum(2).min(1)))
    return np.concatenate(out) if out else np.zeros(0)
def curve(pts, step=12, closed=False):
    """smooth curve through a few traced points"""
    p = np.asarray(pts, float)
    if closed: p = np.vstack([p[-2:], p, p[:3]])
    t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(p, axis=0), axis=1)))]; f = cubic(t, p)
    a, b = (t[2], t[-3]) if closed else (t[0], t[-1]); q = f(np.linspace(a, b, 400)); q = resample(q, step, False)
    return q[:-1] if closed else q
def triangulate(loops, spacing):
    outer = ccw(loops[0]); holes = [ccw(h)[::-1] for h in loops[1:]]; lo, hi = outer.min(0), outer.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], spacing), np.arange(lo[1], hi[1], spacing*.866)); gx[1::2] += spacing/2
    g = np.c_[gx.ravel(), gy.ravel()]; m = inside(g, outer)
    for h in holes: m &= ~inside(g, h)
    g = g[m]
    if len(g):
        d = dist(g, outer)
        for h in holes: d = np.minimum(d, dist(g, h))
        g = g[d > spacing*.45]
    V, Ed, k = [], [], 0
    for L in [outer]+holes: n = len(L); V += [Vector(p) for p in L]; Ed += [(k+i, k+(i+1) % n) for i in range(n)]; k += n
    V += [Vector(p) for p in g]
    r = delaunay_2d_cdt(V, Ed, [], 1 if not holes else 2, 1e-4); P = np.array([v[:] for v in r[0]]); F = [tuple(f) for f in r[2]]
    if holes:
        c = np.array([P[list(f)].mean(0) for f in F]); ok = inside(c, outer)
        for h in holes: ok &= ~inside(c, h)
        F = [f for f, o in zip(F, ok) if o]
    return P, F

# ---------- Blender objects
COL = {}
CUR, REG = [], {}
_WIRE_X=[]
@contextmanager
def wire_x(dx):
    """Override the mounting station for a subset of a mixed harness."""
    _WIRE_X.append(dx)
    try:yield
    finally:_WIRE_X.pop()

def coll(name):
    if name not in COL: COL[name] = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(COL[name])
    return COL[name]
def to_b(v): v = np.asarray(v, float); return np.stack([v[..., 1], v[..., 0], v[..., 2]], -1)*.001
FKIND = ('', r'bolt|^cb$', r'\bnut', r'screw', r'\bstud\b', r'\bclip', r'clamp', r'union'); FNUM = [0]
def mesh(name, V, F, mat, group='Body', sharp=35, mirror=False, recalc=False):
    objs = []
    for sgn in {'L': (1,), 'R': (-1,)}.get(mirror, (1, -1) if mirror else (1,)):          # mirror='L' or 'R' makes that side only
        W = np.array(V, float); 
        if sgn < 0: W[:, 1] *= -1
        me = bpy.data.meshes.new(name); fs = [tuple(int(i) for i in f) for f in F]
        # to_b swaps two axes, which flips handedness: reverse unmirrored faces
        me.from_pydata([tuple(p) for p in to_b(W)], [], [f[::-1] for f in fs] if sgn > 0 else fs); me.validate()
        nm = name if not mirror else name+(' L' if sgn > 0 else ' R'); ob = bpy.data.objects.new(nm, me); coll(group).objects.link(ob); me.materials.append(mat)
        if recalc:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.shade_smooth()
        if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
        if CUR: ob['pid'] = CUR[-1]+((' L' if sgn > 0 else ' R') if mirror else '')
        if _WIRE_X: ob['wire_x']=_WIRE_X[-1]
        k = next((i for i, w in enumerate(FKIND) if i and re.search(w, name, re.I)), 0) if CUR and not re.search(r'ear$|boss|hole|cutter|plate|seat', name) else 0      # tag fasteners, so that their places can be read from the finished part
        if k: FNUM[0] += 1; me.attributes.new('fst', 'INT', 'FACE').data.foreach_set('value', [FNUM[0]*10+k]*len(me.polygons))
        objs.append(ob)
    return objs if mirror else objs[0]
def panel(name, patch, loops, mat, group='Body', flip=1, off=0, spacing=18, hem=12, r=1.6, mirror=True, step=9, crown=0, perforations=(), hole_hem=None):
    """trimmed piece of a patch with a rounded, folded edge. loops are in patch parameters."""
    loops = [resample(ccw(L), step) for L in loops]; true = [loops[0]]+loops[1:]
    ins = [offset(loops[0], r)]+[offset(h, -r) for h in loops[1:]]
    # Additional contours may meet a separate pressing or a small
    # fastener passage. Only the primary edges below receive folded hems.
    P, F = triangulate(ins+list(perforations), spacing); n = patch.normal(P, flip); base = patch(P)+n*off
    if crown: 
        d = dist(P, ins[0]); base = base+n*(crown*(1-np.exp(-d/18)))[:, None]
    V = [base]; F = list(F); k = len(P)
    for a in F[:1]:
        q = base[list(a)]; w = np.cross(q[1]-q[0], q[2]-q[0]) @ n[a[0]]
    if w < 0: F = [f[::-1] for f in F]
    for L, I in zip(true, ins):
        L = ccw(L); I = ccw(I); hole = L is not true[0] and len(true) > 1 and not np.array_equal(ccw(true[0]), L)
        nn = patch.normal(L, flip); pl = patch(L); pi = patch(ccw(I))+patch.normal(ccw(I), flip)*off
        if len(pi) != len(pl): continue
        depth = hole_hem if hole and hole_hem is not None else hem
        A = pi; B = pl+nn*(off-r*.9); C = pl+nn*(off-depth); m = len(L); V += [A, B, C]
        for a, b in ((0, 1), (1, 2)):
            for i in range(m):
                j = (i+1) % m; f = (k+a*m+i, k+b*m+i, k+b*m+j, k+a*m+j)
                q = np.vstack([A, B, C]); fn = np.cross(q[f[1]-k]-q[f[0]-k], q[f[3]-k]-q[f[0]-k]); out = (pl[i]-pi[i]) if a == 0 else (pl[i]-pi[i])
                F.append(f if fn@(out+nn[i]*.01) > 0 else f[::-1])
        k += 3*m
    return mesh(name, np.vstack(V), F, mat, group, 40, mirror)
def loft(name, rings, mat, group='Body', closed=True, caps=True, mirror=False, sharp=35):
    R = np.asarray(rings, float); n, m = R.shape[:2]; F = []
    for i in range(n-1):
        for j in range(m if closed else m-1): k = (j+1) % m; F.append((i*m+j, i*m+k, (i+1)*m+k, (i+1)*m+j))
    if caps and closed: F += [tuple(range(m))[::-1], tuple((n-1)*m+j for j in range(m))]
    return mesh(name, R.reshape(-1, 3), F, mat, group, sharp, mirror, recalc=True)
def tube(name, path, rad, mat, group='Body', seg=12, mirror=False, squash=(1, 1), up=(0, 0, 1),transport=False):
    p=np.asarray(path,float)
    rad=np.broadcast_to(rad,len(p))
    nonzero=np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1.e-6]
    p,rad=p[nonzero],rad[nonzero]
    if len(p)<2: raise ValueError(f'Zero-length path in {CUR!s}: {name}')
    t=np.gradient(p,axis=0)
    # A deliberate hairpin in a printed symbol has a zero central
    # derivative. The outgoing segment still gives a valid cross section.
    for k in np.where(np.linalg.norm(t,axis=1)<1.e-6)[0]: t[k]=p[k+1]-p[k]
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    # A fixed up vector flips through 180 degrees when a vertical wire
    # turns back on itself. Carry a perpendicular along open cable runs.
    A=np.cross(up,t)
    degenerate=np.linalg.norm(A,axis=1)<1e-3
    for j in np.flatnonzero(degenerate):
        A[j]=np.cross(np.eye(3)[np.argmin(np.abs(t[j]))],t[j])
    A/=np.linalg.norm(A,axis=1)[:,None]
    if transport:
        for j in range(1,len(A)):
            prev,cur=t[j-1:j+1]
            h=prev+cur
            if h@h>1.e-8:
                a=A[j-1]-h*(2*(A[j-1]@h)/(h@h))
                A[j]=a/np.linalg.norm(a)
            elif A[j]@A[j-1]<0:A[j]*=-1
    B=np.cross(t,A)
    w=np.linspace(0,2*math.pi,seg,endpoint=False)[None,:,None]
    R=p[:,None,:]+rad[:,None,None]*(np.cos(w)*A[:,None]*squash[0]+np.sin(w)*B[:,None]*squash[1])
    return loft(name, R, mat, group, mirror=mirror)
def box(name, lo, hi, mat, group='Body', bevel=0, mirror=False, seg=3):
    a, b = np.asarray(lo, float), np.asarray(hi, float); V = [(x, y, z) for z in (a[2], b[2]) for y in (a[1], b[1]) for x in (a[0], b[0])]
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]; o = mesh(name, V, F, mat, group, 35, mirror, True)
    if bevel:
        # Blender clamps an oversized radius to exactly half the narrow
        # edge. The opposite bevels then share positions and produce
        # zero-area strips on thin walls, fins and connector recesses.
        # Keep a small flat between them without changing the envelope.
        width=min(float(bevel), .44*float(np.abs(b-a).min()))
        if width:
            for q in (o if mirror else [o]):
                m=q.modifiers.new('bevel','BEVEL')
                m.width=width*.001
                m.segments=seg
                m.limit_method='ANGLE'
    return o
def lathe(name, prof, mat, centre, group='Wheels', seg=96, mirror=False):
    """revolve (radius, y) profile about an axis parallel to y through centre"""
    R = []
    for w in np.linspace(0, 2*math.pi, seg, endpoint=False): R.append([(centre[0]+r*math.cos(w), centre[1]+y, centre[2]+r*math.sin(w)) for r, y in prof])
    R = np.array(R); n, m = R.shape[:2]; F = [(i*m+j, i*m+j+1, ((i+1) % n)*m+j+1, ((i+1) % n)*m+j) for i in range(n) for j in range(m-1)]
    return mesh(name, R.reshape(-1, 3), F, mat, group, 30, mirror, True)
def prism(name, poly, y0, y1, mat, group='Body', bevel=0, mirror=False, frame=None):
    """extrude a 2D polygon; frame maps (a,b,depth) to xyz, default side view (x,z) along y"""
    p = ccw(poly); n = len(p); frame = frame or (lambda a, b, d: np.stack([a, d, b], -1))
    V = np.vstack([frame(p[:, 0], p[:, 1], np.full(n, y0)), frame(p[:, 0], p[:, 1], np.full(n, y1))]); F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o = mesh(name, V, F, mat, group, 35, mirror, True)
    if bevel:
        for q in (o if mirror else [o]): m = q.modifiers.new('bevel', 'BEVEL'); m.width = bevel*.001; m.segments = 3; m.limit_method = 'ANGLE'
    return o

# ---------- parts: one named object per serviceable part, with data for repair steps and fit checks
class part:
    """with part('Alternator', 'Charging', out=(-1,0,0)): every mesh made inside becomes one object. mirrored meshes become an L and an R part.
    src: Toyota (published number), traced (from a Toyota drawing), estimated. tol: +- mm to the vehicle. out: removal direction (x back, y left, z up)."""
    def __init__(s, name, asm, src='estimated', tol=20, fix='', tq='', out=(0, 0, 1), move=None, **kw): s.n = name; s.m = dict(asm=asm, src=src, tol=tol, fix=fix, tq=tq, out=tuple(v.item() if isinstance(v, np.generic) else v for v in out), move=move, **kw)
    def __enter__(s): CUR.append(s.n); return s
    def __exit__(s, *a):
        CUR.pop(); x, y, z = s.m['out']; mv = s.m['move']
        for suf, sg in (('', 1), (' L', 1), (' R', -1)): REG[s.n+suf] = dict(s.m, out=(x, sg*y, z), move=(mv.replace('#', suf.strip()) if mv else mv))
TOOLS = []
def pocket(lo, hi, both=False):
    """cut a box out of the part being built (the space in which another part sits)"""
    pid = CUR.pop() if CUR else None; objs = [o for o in bpy.data.objects if pid and o.get('pid') in (pid, pid+' L', pid+' R')]
    for s in (1, -1):
        t = objs if both else [o for o in objs if (o.data.vertices[0].co.x > 0) == (s > 0)]
        if not t: continue
        a, b = np.array(lo, float), np.array(hi, float)
        if s < 0: a[1], b[1] = -hi[1], -lo[1]
        c = box('cutter', a, b, t[0].data.materials[0], 'Cutters'); c.hide_render = True; TOOLS.append(c)
        for o in t: m = o.modifiers.new('pocket', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
    if pid: CUR.append(pid)
def cut(tool,targets=None):
    """Cut the current part, or the specified components of its casting only."""
    pid = tool.get('pid'); tool.hide_render = True; tool.name = 'cutter'; TOOLS.append(tool)
    if 'pid' in tool: del tool['pid']
    # A recess can be named after the nut or stud that fits there.
    # Boolean cut faces must never inherit its fastener marker.
    if 'fst' in tool.data.attributes:
        if tool.data.users > 1: tool.data = tool.data.copy()
        tool.data.attributes.remove(tool.data.attributes['fst'])
    if targets is None:targets=bpy.data.objects
    for o in [o for o in targets if o.type == 'MESH' and pid and o.get('pid') == pid and o not in TOOLS]: m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = tool
def strip_unreferenced(bm):
    # Polygon geometry only. Boolean and split operations on open
    # surfaces can leave loose elements far outside the visible bounds.
    # Never pass them to the fit, articulation or camera calculations.
    wires=[e for e in bm.edges if not e.link_faces]
    if wires:bmesh.ops.delete(bm,geom=wires,context='EDGES')
    isolated=[v for v in bm.verts if not v.link_faces]
    if isolated:bmesh.ops.delete(bm,geom=isolated,context='VERTS')

def fuse():
    """join the meshes of each part into one object, modifiers applied, materials kept"""
    from lc_harness_pose import MIXED
    dg = bpy.context.evaluated_depsgraph_get(); G = {}
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'pid' in o: G.setdefault(o['pid'], []).append(o)
    # Evaluate the complete source graph before removing input objects.
    # A boolean cutter, plate, and lead can share the same graph update.
    fused=[]
    for pid, obs in G.items():
        bm = bmesh.new(); mats = []; bm.faces.layers.int.new('fst')
        for o in obs:
            e = o.evaluated_get(dg); me = e.to_mesh()
            if pid=='Intake manifold' and o.name.split('.')[0]=='runner' and len(me.vertices)<len(o.data.vertices)*.95:
                raise ValueError('Lost a long intake passage when cutting the ACIS or injector port')
            me.transform(o.matrix_world)
            # Keep the cutters and molded terminal in one space until
            # evaluation, then mount each end before joining the harness.
            if pid in MIXED:
                dx=o.get('wire_x',MIXED[pid])
                if dx:me.transform(Matrix.Translation(to_b((dx,0,0))))
            n = len(bm.faces); bm.from_mesh(me); m = o.data.materials[0]
            if m not in mats: mats.append(m)
            k = mats.index(m); bm.faces.ensure_lookup_table()
            for i in range(n, len(bm.faces)): bm.faces[i].material_index = k
            e.to_mesh_clear()
        strip_unreferenced(bm)
        me = bpy.data.meshes.new(pid); bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        c = obs[0].users_collection[0]; ob = bpy.data.objects.new('tmp', me); c.objects.link(ob); ob['pid'] = pid
        fused.append((ob,pid))
    inputs=set(TOOLS)
    for obs in G.values():inputs.update(obs)
    meshes={o.data for o in inputs if o.data.users==1}
    if inputs:bpy.data.batch_remove(ids=inputs|meshes)
    for ob,pid in fused:ob.name=pid
    TOOLS.clear()
    return len(G)
def lathe_v(name, c, pr, mat, group, seg=32, mirror=False):
    R = np.array([[(c[0]+r*math.cos(t), c[1]+r*math.sin(t), c[2]+d) for r, d in pr] for t in np.linspace(0, 2*math.pi, seg, endpoint=False)]); n, m = R.shape[:2]
    return mesh(name, R.reshape(-1, 3), [(i*m+j, i*m+j+1, ((i+1) % n)*m+j+1, ((i+1) % n)*m+j) for i in range(n) for j in range(m-1)], mat, group, 30, mirror, True)
def lathe_x(name, c, pr, mat, group, seg=32, mirror=False):
    """revolve (radius, x offset) about an axis parallel to x"""
    R = np.array([[(c[0]+d, c[1]+r*math.cos(t), c[2]+r*math.sin(t)) for r, d in pr] for t in np.linspace(0, 2*math.pi, seg, endpoint=False)]); n, m = R.shape[:2]
    return mesh(name, R.reshape(-1, 3), [(i*m+j, i*m+j+1, ((i+1) % n)*m+j+1, ((i+1) % n)*m+j) for i in range(n) for j in range(m-1)], mat, group, 30, mirror, True)
def bolt(p, d=8, ax='z', sg=1, group='Hardware', mat=None, name='Bolt', mirror=False):
    """hex head for an M-d bolt; head seat at p, head points along sg*axis"""
    a = d*.92; h = d*.62; w = d*1.15; prof = [(w, 0), (w, d*.14)]; i = 'xyz'.index(ax); o1, o2 = [k for k in range(3) if k != i]; R = []
    def ring(r, t, n, off=0): 
        q = []
        for k in range(12): an = 2*math.pi*k/12; rr = r if n == 12 else r/math.cos(((an+off) % (math.pi/3))-math.pi/6); v = np.array(p, float); v[o1] += rr*math.cos(an); v[o2] += rr*math.sin(an); v[i] += sg*t; q.append(v)
        return q
    R = [ring(w, 0, 12), ring(w, d*.14, 12), ring(a*.94, d*.15, 6), ring(a*.94, d*.15+h, 6)]; return loft(name, R, mat, group, mirror=mirror, sharp=25)
def pipe(name, pts, r, mat, group, seg=12, mirror=False, step=18): return tube(name, curve(pts, step), r, mat, group, seg, mirror, transport=True)
