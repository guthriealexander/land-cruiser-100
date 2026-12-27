"""measure the built parts (mm) against Toyota's published sizes. Run: blender -b ../out/work.blend -P check_size.py"""
import bpy, numpy as np
def ext(f):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in bpy.data.objects:
        if o.type == 'MESH' and f(o):
            n = len(o.data.vertices); a = np.empty(n*3); o.data.vertices.foreach_get('co', a); M = np.array(o.matrix_world); a = a.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; a = a[:, [1, 0, 2]]*1000
            for m in o.modifiers:
                if m.type == 'MIRROR': a = np.vstack([a, a*[1, -1, 1]])
            lo, hi = np.minimum(lo, a.min(0)), np.maximum(hi, a.max(0))
    return lo, hi
g = lambda o: o.users_collection[0].name; print('groups', sorted({g(o) for o in bpy.data.objects}))
for k in sorted({g(o) for o in bpy.data.objects}): lo, hi = ext(lambda o: g(o) == k); print(f'{k:10s} x {lo[0]:8.1f} {hi[0]:8.1f}  y {lo[1]:8.1f} {hi[1]:8.1f}  z {lo[2]:8.1f} {hi[2]:8.1f}')
for n in ('bumper', 'plate', 'tyre', 'roof', 'mirror housing', 'side step', 'moulding'): lo, hi = ext(lambda o: n in o.name.lower()); print(f'{n:14s}', lo.round(1), hi.round(1))
