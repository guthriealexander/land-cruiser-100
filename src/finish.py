"""save the final files. blender -b ../out/work.blend -P finish.py -- blend|glb|view"""
import bpy, os, sys, json, struct, csv, collections, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(os.path.join(H, '..')); what = sys.argv[-1]; os.makedirs(OUT+'/model', exist_ok=True); os.makedirs(OUT+'/viewer', exist_ok=True); NAME = OUT+'/model/land_cruiser_100_2006_us'
KEYS = ('part','side','asm','src','tol','fix','tq','page','out','grp','first','strut','on','spring'); parts = sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name); pts = [o for o in bpy.data.objects if o.type == 'EMPTY' and 'pt' in o]
# Match the printed DI-3 symbols in all exports. On that sheet the
# left fender and radiator positions use lower case, right upper case.
for mark in pts:
    title=mark['pt']
    prefix='Engine bay: DI-3 '
    if not title.startswith(prefix):continue
    code,label=title[len(prefix):].split(' ',1)
    if mark.location.x>0:code=code.lower()
    if code=='g':mark['hole']='11 × 9 mm slot'
    if code in ('F','f'):mark['hole']='Ø12 mm'
    if code=='G':mark['hole']='Ø9 mm'
    mark['pt']=prefix+code+' '+label
    mark.name='PT '+mark['pt']
for o in parts:
    for k in list(o.keys()):
        if k not in KEYS and k != 'pid': del o[k]
def pn(e, side):
    """number and note of a part: 'in' means that Toyota sells it only inside a larger part, 'none' tells why there is no number"""
    n = e.get({'left': 'L', 'right': 'R'}.get(side, 'n')) or e.get('n') or ''
    return n, ' '.join(q for q in (f"Not sold alone. Number of the {e['in']}." if n and 'in' in e else '', e.get('x', '') if n else e.get('none') or ('The catalog lists a number for the other side only.' if side and ('L' in e or 'R' in e) else 'Not confirmed for the 2006 US truck.')) if q)
if what == 'blend':
    s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'; bpy.ops.wm.save_as_mainfile(filepath=NAME+'.blend', compress=True, copy=True)
    with open(OUT+'/model/parts.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); PN = json.load(open(H+'/page/pn.json', encoding='utf-8')); w.writerow(['Part','Side','Toyota part number','Part number note','Assembly','Shape source','Tolerance +- mm','Fasteners','Torque N.m','Torque source page','Likely in the way','x min','x max','y min','y max','z min','z max'])
        for o in parts: a = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3)[:, [1, 0, 2]]*1000; lo, hi = a.min(0), a.max(0); w.writerow([o['part'], o['side'], *pn(PN.get(o['part']) or {}, o['side'])]+[o[k] for k in ('asm','src','tol','fix','tq','page','first')]+[round(float(v)) for q in zip(lo, hi) for v in q])
    with open(OUT+'/model/measured_points.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['Point','x back from front axle mm','y left mm','z up from ground mm','Hole or thread','Source','Tolerance +- mm'])
        for o in pts: w.writerow([o['pt'], round(o.location.y*1000), round(o.location.x*1000), round(o.location.z*1000), o['hole'], o['src'], o['tol']])
    sources = dict(collections.Counter(o['src'] for o in parts))
    triangles = sum(len(p.vertices)-2 for o in parts for p in o.data.polygons)
    with open(OUT+'/out/counts.json','w',encoding='utf-8') as f:
        json.dump(dict(parts=len(parts), triangles=triangles, **sources), f)
    print('parts', len(parts), sources, 'with torque', sum(1 for o in parts if o['tq']), 'triangles', triangles)
    print('blend MB', round(os.path.getsize(NAME+'.blend')/1e6, 1))
if what == 'glb':
    bpy.ops.export_scene.gltf(filepath=NAME+'.glb', export_format='GLB', export_yup=True, export_apply=False, export_texcoords=False, export_extras=True, export_cameras=False, export_lights=False, export_animations=False); print('glb MB', round(os.path.getsize(NAME+'.glb')/1e6, 1))
if what == 'view':
    sys.path.insert(0, H); import lc_rig as RG; from lc_quantize import quantize; KEYS += ('rig',)
    for o in parts:
        r = RG.rig_of(o['part'], {'left': 'L', 'right': 'R'}.get(o['side'], ''))
        if r: o['rig'] = json.dumps(r)
# compact GLB: 16 bit positions, 8 bit normals, one node per part. Two files, because one file on the page can have 32 MiB at most: body and cabin, then the mechanical parts
def view(FILE, parts, pts, total):
    B, views, acc, meshes, nodes, mats, mi = bytearray(), [], [], [], [], [], {}
    def put(a, target, comp, typ, n, **k):
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=target)
        if 'stride' in k: v['byteStride'] = k.pop('stride')
        views.append(v); B.extend(a.tobytes()); acc.append(dict(bufferView=len(views)-1, componentType=comp, count=n, type=typ, **k)); return len(acc)-1
    def material(m):
        if m.name in mi: return mi[m.name]
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs; g = lambda k: p[k].default_value; c = [round(float(v), 4) for v in g('Base Color')[:3]]; tr = float(g('Transmission Weight')); al = float(g('Alpha')); a = min(al, 1-.72*tr) if tr > .3 else al
        d = dict(name=m.name, pbrMetallicRoughness=dict(baseColorFactor=c+[round(a, 3)], metallicFactor=round(float(g('Metallic')), 3), roughnessFactor=round(float(g('Roughness')), 3)), doubleSided=True)
        if a < .98: d['alphaMode'] = 'BLEND'
        e = float(g('Emission Strength'))
        if e > 0: d['emissiveFactor'] = [round(min(1, float(v)*e), 3) for v in g('Emission Color')[:3]]
        mats.append(d); mi[m.name] = len(mats)-1; return mi[m.name]
    tri = removed = adjusted = 0
    before = after = 0.
    for o in parts:
        me = o.data; me.calc_loop_triangles(); T = len(me.loop_triangles); tri += T; lt = np.empty(T*3, np.int32); me.loop_triangles.foreach_get('loops', lt); tm = np.empty(T, np.int32); me.loop_triangles.foreach_get('material_index', tm); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[:, [0, 2, 1]]*[1, 1, -1]; nr = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)[:, [0, 2, 1]]*[1, 1, -1]
        c, s, qp, keep, (initial, chosen) = quantize(co, vi[lt].reshape(-1, 3))
        adjusted += int(chosen != initial)
        before += initial[2]+initial[3]
        after += chosen[2]+chosen[3]
        empty = T-int(keep.sum())
        removed += empty
        tri -= empty
        if empty:
            lt = lt.reshape(-1, 3)[keep].ravel()
            tm = tm[keep]
        qn = np.clip(np.round(nr*127), -127, 127).astype(np.int8); prim = []
        for k in range(len(me.materials)):
            L = lt.reshape(-1, 3)[tm == k].ravel()
            if not len(L): continue
            key = np.c_[qp[vi[L]].astype(np.int32), qn[L].astype(np.int32)]; u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); n = len(u); P = np.zeros((n, 4), np.int16); P[:, :3] = u[:, :3]; N = np.zeros((n, 4), np.int8); N[:, :3] = u[:, 3:]
            ix = inv.astype(np.uint16 if n < 65535 else np.uint32); a = put(P, 34962, 5122, 'VEC3', n, stride=8, normalized=True, min=[int(v) for v in P[:, :3].min(0)], max=[int(v) for v in P[:, :3].max(0)]); b = put(N, 34962, 5120, 'VEC3', n, stride=4, normalized=True)
            prim.append(dict(attributes=dict(POSITION=a, NORMAL=b), indices=put(ix, 34963, 5123 if n < 65535 else 5125, 'SCALAR', len(ix)), material=material(me.materials[k])))
        meshes.append(dict(primitives=prim)); nodes.append(dict(name=o['pid'], mesh=len(meshes)-1, translation=[float(v) for v in c], scale=[s]*3, extras={k: o[k] for k in KEYS if k in o and o[k] != ''}))
    for o in pts: nodes.append(dict(name=o.name, translation=[o.location.x, o.location.z, -o.location.y], extras={k: o[k] for k in ('pt','src','tol','hole')}))
    while len(B) % 4: B.append(0)
    J = dict(asset=dict(version='2.0', generator='land-cruiser-100 finish.py'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))), extras=dict(pivots=json.loads(bpy.context.scene['pivots']), rig=RG.table()))], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(B))])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); f = OUT+f'/viewer/{FILE}.glb'
    with open(f, 'wb') as h: h.write(struct.pack('<III', 0x46546C67, 2, 12+8+len(j)+8+len(B))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(B), 0x004E4942)+B)
    print('viewer glb', FILE, 'MB', round(os.path.getsize(f)/1e6, 1), 'triangles', tri, 'materials', len(mats), 'parts', len(parts))
    print('viewer quantization', FILE, 'adjusted', adjusted, 'empty faces omitted', removed,
          'lost or reversed area, mm²', round(before, 4), '->', round(after, 4))
    total.append(tri)
if what == 'view':                                          # split so that both files have about the same number of triangles
    # Split by estimated packed bytes, including hard edges and material
    # boundaries. A triangle count underestimates small detailed parts.
    # Keep a whole assembly in one file for consistent load behavior.
    asm=collections.Counter()
    for o in parts:
        me=o.data
        me.calc_loop_triangles()
        count=len(me.loop_triangles)
        # A row of quantized position + normal occupies 12 bytes, an
        # index 2 below the 65k vertex boundary for each material.
        loops=np.empty(3*count,np.int32)
        me.loop_triangles.foreach_get('loops',loops)
        ids=np.empty(len(me.loops),np.int32)
        me.loops.foreach_get('vertex_index',ids)
        materials=np.empty(count,np.int32)
        me.loop_triangles.foreach_get('material_index',materials)
        nr=np.empty(3*len(me.loops),np.float32)
        me.corner_normals.foreach_get('vector',nr)
        q=np.clip(np.rint(nr*127),-127,127).astype(np.int8).reshape(-1,3)
        # Include the material in the deduplication key.
        n0=np.zeros(len(q),dtype=np.uint64)
        n0[:]=ids
        for col in q.T:n0=(n0<<8)+col.view(np.uint8)
        sizes=np.unique((np.repeat(materials,3).astype(np.uint64)<<52)|n0[loops])>>52
        index_n=np.bincount(materials,minlength=len(me.materials))*3
        unit=np.where(np.bincount(sizes.astype(int),minlength=len(me.materials))<=65535,2,4)
        asm[o['asm']] += int(12*len(sizes)+index_n@unit+765*len(unit)+490)
    one=set()
    amounts=[0,0]
    for a,c in sorted(asm.items(),key=lambda x:(-x[1],x[0])):
        i=0 if amounts[0]<=amounts[1] else 1
        if i==0:one.add(a)
        amounts[i]+=c
    total = []; view('parts', [o for o in parts if o['asm'] in one], pts, total); view('parts2', [o for o in parts if o['asm'] not in one], [], total); print('triangles', sum(total))
    import subprocess
    subprocess.run(['node',os.path.join(H,'tools','pack_view.mjs'),
                   *(os.path.join(OUT,'viewer',f+'.glb') for f in ['parts','parts2'])],check=True)
