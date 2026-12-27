"""flat id-colour renders through the solved drawing cameras. blender -b work.blend -P ids.py -- outdir"""
import bpy, sys, math; from mathutils import Matrix
out = __import__('os').path.abspath(sys.argv[-1]); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.filter_width = .01; s.view_settings.view_transform = 'Raw'; s.cycles.max_bounces = 0; s.render.dither_intensity = 0
m = bpy.data.materials.new('id'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); i = t.nodes.new('ShaderNodeObjectInfo'); e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(i.outputs['Color'], e.inputs['Color']); t.links.new(e.outputs[0], o.inputs['Surface'])
obs = sorted((q for q in bpy.data.objects if q.type == 'MESH'), key=lambda q: q.name)
for k, q in enumerate(obs):
    q.data.materials.clear(); q.data.materials.append(m); v = (k+1)*37 % 4096; q.color = ((v % 16)/15*.8+.2, (v//16 % 16)/15*.8+.2, (v//256)/15*.8+.2, 1)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; s.render.use_persistent_data = True
def cam(name, W, H, make):
    c = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, c); s.collection.objects.link(ob); s.camera = ob; s.render.resolution_x, s.render.resolution_y = W*2, H*2; c.clip_end = 100; make(c, ob, W, H); s.render.filepath = f'{out}/id_{name}.png'; bpy.ops.render.render(write_still=True)
S0 = 2850/(1147-251)
def side(c, ob, W, H):                                    # perspective: axis pixel (612.7, 257), 15347 mm from the plane y = 947
    c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; D = 15.347; c.lens = 36*D/(W*S0/1000); c.shift_x = (W/2-612.7)/W; c.shift_y = -(H/2-257)/W
    ob.location = (.947+D, (612.7-251)*S0/1000, (570-257)*S0/1000); ob.rotation_euler = (math.pi/2, 0, math.pi/2)
def flat(u0, scale, sign, y):
    def f(c, ob, W, H): c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = W*scale/1000; ob.location = (-sign*(W/2-u0)*scale/1000*-1 if sign > 0 else -(W/2-u0)*scale/1000, y, .98); ob.rotation_euler = (math.pi/2, 0, 0 if sign > 0 else math.pi)
    return f
cam('side', 1463, 574, side); cam('front', 870, 803, flat(435, 1940/766, 1, -20)); cam('rear', 877, 724, flat(438.5, 1940/761, -1, 24))
