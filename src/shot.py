"""blender -b work.blend -P shot.py -- outprefix view[,view] [w h samples]"""
import bpy, sys, math; from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; pre, views = __import__('os').path.abspath(a[0]), a[1].split(','); w, h, n = (list(map(int, a[2:5]))+[1400, 900, 32][len(a[2:5]):])
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = n; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = w, h
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('cpu', e)
W = bpy.data.worlds.new('W'); s.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.75, .8, .88, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .55
def lamp(loc, size, e, tgt=(0, 1.4, .8)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
lamp((5, -3, 6), 5, 900); lamp((-6, 5, 5), 5, 500); lamp((0, 1.5, 7), 4, 400)
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.32, .33, .34, 1); g.data.materials.append(m)
V = {'dash': ((-.12, 1.98, 1.38), (.17, 1.0, 1.08), 20), 'seats': ((.1, .95, 1.5), (-.1, 2.6, 1.1), 18), 'fl': ((4.2, -5.2, 1.75), (0, 1.15, .82), 50), 'fr': ((-4.2, -5.2, 1.75), (0, 1.15, .82), 50), 'rl': ((4.3, 8.0, 1.8), (0, 1.8, .85), 50), 'side': ((16, 1.55, 1.0), (0, 1.55, .95), 110), 'front': ((0, -14, 1.2), (0, 0, .95), 170), 'rear': ((0, 17, 1.2), (0, 3, .95), 170), 'top': ((0.01, 1.55, 16), (0, 1.55, 0), 100),
     'nose': ((1.5, -2.9, 1.25), (.3, -.6, .85), 50), 'tail': ((1.9, 6.0, 1.35), (.35, 3.8, .95), 50), 'wheel': ((3.0, -.9, .75), (.9, 0, .42), 60), 'cab': ((3.2, .2, 1.9), (0, 1.5, 1.2), 45), 'under': ((3.5, -2.5, -1.8), (0, 1.4, .4), 40), 'hi': ((3.6, -4.2, 3.9), (0, 1.4, .9), 50), 'sidelow': ((5, 1.4, .6), (0.9, 1.4, .6), 40)}
# mm in vehicle axes (x back, y left, z up), ground hidden when the camera is below it
V.update({k: tuple((q[1]/1000, q[0]/1000, q[2]/1000) for q in (a, b))+(f,) for k, a, b, f in (
    ('eng', (-1900, 900, 1750), (-60, 0, 760), 60), ('engfront', (-2600, 0, 800), (0, 0, 800), 70), ('engrear', (1700, -1200, 1700), (-60, 0, 780), 60), ('bay', (-2350, 0, 2350), (-80, 0, 950), 55), ('bayl', (-1500, 1500, 2100), (-50, 100, 950), 50), ('bayr', (-1500, -1500, 2100), (-50, -100, 950), 50), ('baytop', (-60, 1, 4200), (-60, 0, 900), 80),
    ('frtop', (1550, 1, 9000), (1550, 0, 500), 65), ('frside', (1550, 9000, 600), (1550, 0, 600), 60), ('fr3', (-2600, 3600, 2300), (1400, 0, 450), 45), ('fru', (3600, 2300, -1500), (1500, 0, 450), 32),
    ('drv', (2000, 350, 1420), (1000, 60, 1080), 20), ('dashc', (1900, 0, 1400), (1050, 0, 1050), 24), ('row1', (900, 0, 1560), (1900, 0, 1000), 18), ('row2', (1950, 700, 1560), (2700, -250, 1000), 17), ('cargo', (4600, 0, 1500), (3000, 0, 1050), 30), ('doorl', (1250, -500, 1250), (1200, 850, 1000), 18), ('cut', (1700, 7000, 1700), (1650, 0, 1000), 55), ('openl', (-3300, 4600, 2300), (1300, 0, 900), 50), ('openr', (7600, 3800, 2300), (2200, 0, 900), 50), ('openside', (1700, 6500, 1250), (1700, 0, 1000), 42), ('roofin', (2500, 0, 900), (1700, 0, 1800), 14))})
import re
if len(a) > 6:
    sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from lc_pose import pose; pose({k.split('=')[0]: float(k.split('=')[1]) for k in a[6].split(',')})
if len(a) > 5 and a[5]:
    for o in bpy.data.objects:
        if re.search(a[5], (o.users_collection[0].name if o.users_collection else '')+'|'+o.name): o.hide_render = True
for v in views:
    loc, t, f = V[v]; g.hide_render = loc[2] < 0; c = bpy.data.cameras.new(v); c.lens = f; o = bpy.data.objects.new(v, c); o.location = loc; o.rotation_euler = (Vector(t)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); s.camera = o
    s.render.filepath = f'{pre}{v}.png'; bpy.ops.render.render(write_still=True)
