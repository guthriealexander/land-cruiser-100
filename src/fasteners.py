"""blender -b ../out/work.blend -P fasteners.py : places of all modeled fasteners -> page/fast.json
{part id: [[kind, x, y, z, axis x, axis y, axis z, radius], ...]} in mm, vehicle axes. Kinds: 1 bolt 2 nut 3 screw 4 stud 5 clip 6 clamp 7 union"""
import bpy, json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = {}; n = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or 'fst' not in o.data.attributes: continue
    me = o.data; f = np.empty(len(me.polygons), np.int32); at = me.attributes['fst']
    if at.domain != 'FACE': continue
    at.data.foreach_get('value', f)
    if not f.any(): continue
    co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[:, [1, 0, 2]]*1000; L = {}
    for p in me.polygons:
        if f[p.index]: L.setdefault(int(f[p.index]), set()).update(p.vertices)
    Q = []
    for k, v in L.items():
        if len(v) < 4: continue
        p = co[list(v)]; c = (p.min(0)+p.max(0))/2; w, u = np.linalg.eigh(np.cov((p-p.mean(0)).T)); i = 2 if w[2]-w[1] > w[1]-w[0] else 0; a = u[:, i]; r = float(np.linalg.norm(np.cross(p-c, a), axis=1).max()); Q.append([k % 10, *[round(float(x), 1) for x in c], *[round(float(x), 2) for x in a], round(r, 1)])
    Q.sort(key=lambda q: (q[0] == 4, q[0])); K = []                      # a stud, washer or second piece at the same place counts once
    for q in Q:
        if all(np.linalg.norm(np.array(q[1:4])-t[1:4]) > max(14, 1.2*min(q[7], t[7])) for t in K): K.append(q)
    R[o.get('pid', o.name)] = K; n += len(K)
json.dump(R, open(H+'/page/fast.json', 'w'), separators=(',', ':')); print('FAST parts', len(R), 'fasteners', n)
