"""blender -b -P build.py                         everything, into raw.blend (then lc_fit.py makes work.blend)
blender -b -P build.py -- only=lc_frame,lc_bay   rebuilds only the parts of those modules inside raw.blend"""
import sys, os, time, traceback, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.abspath(os.path.join(HERE, '..', 'out'))
import bpy
ONLY = next((a[5:].split(',') for a in sys.argv if a.startswith('only=')), None)
if ONLY and {'lc_cabin', 'lc_open'} & set(ONLY): sys.exit('these modules add to the doors, whose skins come from other modules: do a full build')
if ONLY: bpy.ops.wm.open_mainfile(filepath=OUT+'/raw.blend')
else: bpy.ops.wm.read_factory_settings(use_empty=True)
import lc_lib, lc_panels as P, lc_detail, lc_open, lc_frame, lc_engine, lc_bay, lc_cabin, lc_ahc, lc_brakes, lc_steering, lc_cooling, lc_elec, lc_fuel, lc_inner, lc_drive, lc_air, lc_exh, lc_vvti, lc_wiring, lc_parts
bad = []; MODS = dict(lc_open=lc_open, lc_frame=lc_frame, lc_engine=lc_engine, lc_bay=lc_bay, lc_cabin=lc_cabin, lc_ahc=lc_ahc, lc_brakes=lc_brakes, lc_steering=lc_steering, lc_cooling=lc_cooling, lc_elec=lc_elec, lc_fuel=lc_fuel, lc_inner=lc_inner, lc_drive=lc_drive, lc_air=lc_air, lc_exh=lc_exh, lc_vvti=lc_vvti, lc_wiring=lc_wiring)
def run(F):
    for f in F:
        t = time.time()
        print('Section',f.__module__,f.__name__,flush=True)
        try: f()
        except Exception: lc_lib.CUR.clear(); bad.append(f.__name__); print('FAILED', f.__name__, '\n  '.join(traceback.format_exc().strip().splitlines()[-5:]))
        if time.time()-t > 4: print(f'{f.__name__:12s} {time.time()-t:5.1f} s')
if ONLY:
    old = {o['pid']: o for o in bpy.data.objects if 'pid' in o}; REG0 = json.load(open(OUT+'/reg.json'))
    for c in bpy.data.collections: lc_lib.COL[c.name] = c
    for o in old.values(): del o['pid']; o.name = 'old '+o.name
    run([f for m in ONLY for f in MODS[m].SECTIONS]); left = []; lc_lib.fuse(); lc_parts.lower(); new = {o['pid'] for o in bpy.data.objects if 'pid' in o}
    for k, o in old.items():
        if k in new: d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
        else: o['pid'] = k; o.name = k
    REG0.update(lc_lib.REG); lc_lib.REG.update(REG0); np_ = 'kept'
else:
    run([P.build_body]+lc_detail.SECTIONS); bpy.ops.wm.save_as_mainfile(filepath=OUT+'/ext.blend', copy=True)      # outer body alone, for the drawing overlay
    run([f for m in MODS.values() for f in m.SECTIONS]); left = lc_parts.assign()
    print('Joining meshes',len(bpy.data.objects),flush=True)
    lc_lib.fuse()
    lc_parts.lower()
    np_ = lc_parts.points()
if bad:
    raise RuntimeError('Build failed in '+', '.join(bad)+'. Not replacing raw model or part registry.')
lc_parts.pivots(); miss, unres, unused = lc_parts.stamp(); bpy.context.scene['pivots'] = json.dumps(lc_parts.PIV)
# Validate the registry before replacing either artifact. A non-native
# number in a direction vector must not truncate a previous good file.
reg_text=json.dumps(lc_lib.REG,allow_nan=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/raw.blend', compress=False)
with open(OUT+'/reg.json.new','w',encoding='utf-8') as f:f.write(reg_text)
os.replace(OUT+'/reg.json.new',OUT+'/reg.json')
print('parts', sum('pid' in o for o in bpy.data.objects), 'triangles', sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons), 'points', np_); print('no part name:', left or 'none', '| no data:', miss or 'none'); print('remove-first names not found:', unres); print('torque rows not used:', unused); print('FAILED SECTIONS:', bad or 'none')
