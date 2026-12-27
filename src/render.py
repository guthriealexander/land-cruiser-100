"""final stills. blender -b ../model/x.blend -P render.py -- outdir view[,view]"""
import bpy, sys, math, os; from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; out = os.path.abspath(a[0]); os.makedirs(out, exist_ok=True); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lc_pose import pose; s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 160; s.cycles.use_adaptive_sampling = True; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1920, 1080; s.view_settings.look = 'AgX - Medium High Contrast'
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; s.cycles.device = 'GPU'
prof = [(0,0),(8,0),(13,0)]+[(13+4*math.sin(t), 4-4*math.cos(t)) for t in [math.pi/2*i/12 for i in range(1, 13)]]+[(17,14)]; n = 96; V = [(r*math.cos(2*math.pi*k/n), 1.55+r*math.sin(2*math.pi*k/n), z) for k in range(n) for r, z in prof]; m = len(prof)
me = bpy.data.meshes.new('cyc'); me.from_pydata(V, [], [(k*m+j, ((k+1) % n)*m+j, ((k+1) % n)*m+j+1, k*m+j+1) for k in range(n) for j in range(m-1)]); me.shade_smooth(); o = bpy.data.objects.new('cyc', me); s.collection.objects.link(o)
mt = bpy.data.materials.new('cyc'); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (.20, .205, .21, 1); b.inputs['Roughness'].default_value = .55; me.materials.append(mt)
W = bpy.data.worlds.new('W'); s.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.8, .87, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .35
def lamp(loc, sx, sy, e, tgt=(0, 1.5, .8)):
    l = bpy.data.lights.new('softbox', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = e; q = bpy.data.objects.new('softbox', l); q.location = loc; q.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(q)
lamp((0, 1.5, 6.5), 3.2, 7.5, 750); lamp((8, -2, 3.2), 5, 2.2, 520); lamp((-8, 5, 3), 5, 2, 380); lamp((3, 10, 3), 4, 2, 330); lamp((-5, -7, 2.5), 3, 2, 260)
D = dict(Hood=1, Hatch=1); D['Tail gate'] = 1; ALL = dict(D); ALL.update({f'{e} door {k}': 1 for e in ('Front','Rear') for k in 'LR'})
V = dict(front=((4.6,-5.4,1.55),(.05,1.2,.80),48,{}), rear=((4.7,8.6,1.7),(0,1.75,.85),48,{}), side=((10.6,1.55,1.05),(0,1.55,.93),62,{}), open=((5.6,-4.6,2.5),(.1,1.35,.95),44,ALL), openrear=((4.6,8.8,2.4),(0,1.9,.95),44,ALL),
    bay=((.0,-2.0,2.15),(0,-.05,.98),40,dict(Hood=1)), dash=((0,1.62,1.42),(.0,.75,1.02),19,ALL), seats=((2.35,1.95,1.5),(-.1,1.3,.98),30,{'Front door L': 1}), cargo=((.0,5.2,1.65),(0,3.0,1.02),36,ALL), under=((3.3,-2.4,-1.7),(0,1.45,.4),38,{}))
v = a[1]
if v in ('dash','seats','cargo'): lamp((0,2.4,1.72), 1.0, 1.8, 14, (0,2.4,.6)); lamp((0,1.35,1.70), .8, .5, 6, (0,1.0,.8))
loc, t, f, d = V[v]; pose(d); o.hide_render = v == 'under'; c = bpy.data.cameras.new(v); c.lens = f; c.clip_start = .02; q = bpy.data.objects.new(v, c); q.location = loc; q.rotation_euler = (Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(q); s.camera = q
if len(a) > 2: s.cycles.samples = int(a[2]); s.render.resolution_percentage = 50
s.render.filepath = f'{out}/{v}.png'; bpy.ops.render.render(write_still=True)
