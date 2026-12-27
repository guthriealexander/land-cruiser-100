"""python -I route.py MODULE FIELD_DIR : routes the lines of MODULE (dict LINES: name -> (radius, points)) through free space, writes MODULE_lines.json.
A point may be ('coil', position): the line turns three times there, between the body and the frame. Make the field with field2.py, without the lines."""
import sys, json, re, os, glob, math, ast, numpy as np
from skimage.graph import MCP_Geometric; from scipy.ndimage import map_coordinates
H = os.path.dirname(os.path.abspath(__file__)); MOD, FD = sys.argv[1:3]; S0 = 14.
D0 = json.load(open(f'{FD}/{MOD}_ends.json')); LINES, coil0 = D0['lines'], lambda c, R=17, n=3., h=20: [(c[0]+R*math.cos(2*math.pi*n*t), c[1]+R*math.sin(2*math.pi*n*t), c[2]+h/2-h*t) for t in np.linspace(0, 1, int(n*14)+1)]
q = [np.load(f) for f in sorted(glob.glob(FD+'/f*.npz'))]; X, Y, Z = (q[0][k].astype(float) for k in 'XYZ'); D = np.zeros((len(X), len(Y), len(Z)), np.float32)
for f in q: D[:, f['ys']] = f['D']/6.
O = np.array([X[0], Y[0], Z[0]]); ix = lambda p: tuple(np.clip(np.round((np.array(p)-O)/S0).astype(int), 0, np.array(D.shape)-1))
def clr(a, b): n = max(2, int(np.linalg.norm(b-a)//5)); t = np.linspace(0, 1, n)[:, None]; return map_coordinates(D, ((a+(b-a)*t-O)/S0).T, order=1, mode='nearest')
def leg(a, b, need, w):
    box = 260; lo, hi = np.array(ix(np.minimum(a, b)-box)), np.array(ix(np.maximum(a, b)+box))+1; s = tuple(slice(*e) for e in zip(lo, hi)); d = D[s]
    c = (np.where(d < need, 50, 1+np.minimum(d, 32)/32*w+np.where(d < need+4, 1.5, 0))).astype(np.float64); i, j = tuple(np.array(ix(a))-lo), tuple(np.array(ix(b))-lo); c[i] = c[j] = 1
    m = MCP_Geometric(c); m.find_costs([i], [j]); P = O+S0*(np.array(m.traceback(j), float)+lo); P[0], P[-1] = a, b; k, R = 0, [P[0]]
    while k < len(P)-1:
        for e in range(min(len(P)-1, k+200), k, -1):
            if e == k+1 or clr(P[k], P[e])[1:-1].min(initial=99) >= need-1.: break
        R.append(P[e]); k = e
    return R
def fil(p, r):
    p = [np.array(v, float) for v in p]; out = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1 or lv < 1: continue
        d = min(r, lu*.45, lv*.45); A, C = b+u/lu*d, b+v/lv*d; out += [(1-t)**2*A+2*t*(1-t)*b+t*t*C for t in np.linspace(0, 1, 6)]
    return out+[p[-1]]
OUT = {}
for n, (r, pts) in LINES.items():
    need = r+4; full, legs, cur = [], [], None; w = .9
    P = []; 
    for p in pts:
        if p[0] == 'coil': cl = coil0(p[1]); P.append(('c', cl))
        else: P.append(('p', np.array(p, float)))
    start = P[0][1]; path = [start]; gap = 99
    for kind, p in P[1:]:
        if kind == 'c': e = np.array(p[0])
        else: e = p
        path += leg(path[-1] if not isinstance(path[-1], tuple) else np.array(path[-1]), e, need, w)[1:]
        if kind == 'c': path = [('L', path), ('C', p)] if not isinstance(path[0], tuple) or not isinstance(path[0][0], str) else path; full += [fil(path[0][1], 16), p]; path = [np.array(p[-1])]
    full.append(fil(path, 16 if r < 4 else 45)); Q = [v for s in full for v in s]; C = [Q[0]]
    for v in Q[1:]:
        if np.linalg.norm(np.array(v)-C[-1]) > 2: C.append(np.array(v, float))
    g = np.concatenate([clr(u, v) for u, v in (list(zip(C[3:-4], C[4:-3])) or list(zip(C[:-1], C[1:])))]); OUT[n] = [[round(float(x), 1) for x in v] for v in C]; print(f'{n:28s} length {sum(np.linalg.norm(b-a) for a, b in zip(C[:-1], C[1:])):6.0f} mm, points {len(C):3d}, share too close {float((g < r).mean()):.3f}')
    for u, v in zip(C[:-1], C[1:]):
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(v-u)//8))):
            i = np.array(ix(u+(v-u)*t)); s = tuple(slice(max(0, k-2), k+3) for k in i); g = np.stack(np.meshgrid(X[s[0]], Y[s[1]], Z[s[2]], indexing='ij'), -1); D[s] = np.minimum(D[s], np.maximum(0, np.linalg.norm(g-(u+(v-u)*t), axis=-1)-r-2))
json.dump(OUT, open(f'{H}/{MOD}_lines.json', 'w'), indent=0)
