"""python -I unspur.py MODULE_lines.json : removes places where a route runs to a point and back over itself (route.py leaves them at via points)"""
import json, sys, numpy as np
f = sys.argv[1]; L = json.load(open(f))
for k, p in L.items():
    p = [np.array(q, float) for q in p]; n = len(p); go = True
    while go:
        go = False
        for i in range(1, len(p)-1):
            u, v = p[i]-p[i-1], p[i+1]-p[i]; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
            if lu < .5 or lv < .5 or u@v < -.2*lu*lv: del p[i]; go = True; break
    if len(p) != n: print('spur removed', k, n, '->', len(p))
    L[k] = [[round(float(c), 1) for c in q] for q in p]
json.dump(L, open(f, 'w'))
