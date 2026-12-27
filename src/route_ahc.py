"""python -I route_ahc.py FIELD_DIR : routes the AHC lines through the free space beside the frame and writes lc_ahc_lines.json.
Generate FIELD_DIR/f*.npz with field.py from a raw.blend that omits
the line meshes. The checked-in JSON supplies the No.1 coil, frame
transitions and shock flange elbows. Preserve those when making a
new field. Run tools/sync_wires.py after any approved change."""
import sys, json, re, os, glob, numpy as np, math
from skimage.graph import MCP_Geometric
H = os.path.dirname(os.path.abspath(__file__)); src = open(H+'/lc_ahc.py', encoding='utf-8').read(); ns = dict(math=math, np=np)
exec(re.search(r'def unit.*?(?=def turned)', src, re.S).group(0), ns); exec(re.search(r'^def at.*?$', src, re.S | re.M).group(0), ns); exec(re.search(r'^FA, FD.*?(?=def actuator)', src, re.S | re.M).group(0), ns); exec(re.search(r'^fp, rp.*?(?=^def lines)', src, re.S | re.M).group(0), ns)
q = [np.load(f) for f in sorted(glob.glob(sys.argv[1]+'/f*.npz'))]; X, Y, Z = (q[0][k].astype(float) for k in 'XYZ'); D = np.zeros((len(X), len(Y), len(Z)), np.float32)
for f in q: D[:, f['ys']] = f['D']/4.
O = np.array([X[0], Y[0], Z[0]]); ix = lambda p: tuple(np.clip(np.round((np.array(p)-O)/12).astype(int), 0, np.array(D.shape)-1))
gx = np.arange(len(X))[:, None, None]; from scipy.ndimage import map_coordinates
def clr(a, b): n = max(2, int(np.linalg.norm(b-a)//5)); t = np.linspace(0, 1, n)[:, None]; return map_coordinates(D, ((a+(b-a)*t-O)/12).T, order=1, mode='nearest')
L = ns['LINES']; out = {}
target = H+'/lc_ahc_lines.json'
guides = json.load(open(target)) if os.path.exists(target) else {}
def occupy(S,r):
    # Keep the next line clear of the route chosen here.
    for u, v in zip(S[:-1], S[1:]):
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(v-u)//8))):
            p = u+(v-u)*t
            sl = tuple(slice(max(0, j-3), j+4) for j in ix(p))
            grid = np.stack(np.meshgrid(X[sl[0]], Y[sl[1]], Z[sl[2]], indexing='ij'), -1)
            D[sl] = np.minimum(D[sl], np.maximum(0, np.linalg.norm(grid-p, axis=-1)-r))

for n in sorted(L, key=lambda n: ('hose' not in n, 'pump' not in n, not n.endswith('L'))):
    a, b, r = L[n]
    a, b = np.array(a,float), np.array(b,float)
    need = r+4
    if n.endswith('pump to attenuator') and n in guides:
        S=np.array(guides[n],float)
        S[0],S[-1]=a,b
        out[n]=S.tolist()
        occupy(S,r)
        continue
    up = 24 if r < 5 else 34
    a1 = a+([0,36,0] if n.endswith('pump to attenuator') else
            [-35,0,0] if n.endswith('to accumulator') else [0,0,up])
    b1 = b+([-up,0,0] if n.endswith('to control valve') else [0,0,up])
    tail=[b]
    if 'hose' in n and n in guides:
        b1=np.array(guides[n][-3],float)
        tail=[np.array(guides[n][-2],float),b]
    c = np.where(D < need, 60, 1+np.minimum(D, 40)/40*1.6+np.where(D < need+5, 1.2, 0)).astype(np.float32); c *= 1+.8*(Z[None, None] > 640)*(X[:, None, None] > 560)
    for e in (a1, b1): i = ix(e); c[i] = 1
    path = MCP_Geometric(c); path.find_costs([ix(a1)], [ix(b1)]); P = O+12*np.array(path.traceback(ix(b1)), float); P[0], P[-1] = a1, b1
    k, S = 0, [P[0]]                                      # straighten: longest clear jump each time
    while k < len(P)-1:
        for j in range(min(len(P)-1, k+260), k, -1):
            if j == k+1 or clr(P[k], P[j])[1:-1].min(initial=99) >= need-1.5: break
        S.append(P[j]); k = j
    S = [a]+[s for i, s in enumerate(S) if i in (0, len(S)-1) or np.linalg.norm(s-S[i-1]) > 6]+tail; out[n] = [[round(float(v), 1) for v in s] for s in S]
    m = min(clr(u, v).min() for u, v in zip(S[1:-2], S[2:-1])); ln = sum(np.linalg.norm(v-u) for u, v in zip(S[:-1], S[1:])); print(f'{n:40s} bends {len(S)-2:2d} length {ln:5.0f} mm, least gap {m-r:5.1f}')
    occupy(S,r)
json.dump(out,open(target,'w'),indent=0)
