"""Writes the corrected torque sources of lc_torque.py into the finished files without a new build.
blender part: blender -b model.blend -P patch_torque.py     file part: python -I patch_torque.py"""
import sys, os; sys.path.insert(0, (__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/') + '/src')); from lc_torque import T
N = ['Tie rod end', 'Starter motor', 'Fuel delivery pipe and injectors']; R = (__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/') + '/')
try: import bpy
except ImportError: bpy = None
if bpy:
    k = 0
    for o in bpy.data.objects:
        if o.get('part') in N: o['fix'], o['tq'], o['page'] = T[o['part']]; k += 1
    bpy.ops.wm.save_mainfile(compress=True) if k else None; print('PATCHED', k)
else:
    import csv, json, struct
    f = R+'model/parts.csv'; r = list(csv.reader(open(f, encoding='utf-8-sig'))); h = r[0]; k = 0
    for q in r[1:]:
        if q[0] in N: q[h.index('Fasteners')], q[h.index('Torque N.m')], q[h.index('Torque source page')] = T[q[0]]; k += 1
    csv.writer(open(f, 'w', encoding='utf-8-sig', newline='')).writerows(r); print('csv', k)
    for f in (R+'viewer/parts.glb', R+'viewer/parts2.glb', R+'model/land_cruiser_100_2006_us.glb'):
        b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); k = 0
        for o in j['nodes']+j.get('meshes', []):
            e = o.get('extras', {})
            if e.get('part') in N: e['fix'], e['tq'], e['page'] = T[e['part']]; k += 1
        if k: c = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); c += b' '*(-len(c) % 4); b2 = b[20+n:]; open(f, 'wb').write(b[:8]+struct.pack('<II', 20+len(c)+len(b2), len(c))+b[16:20]+c+b2)
        print(f.split('/')[-1], k)
