"""open doors, hood, hatch and tail gate about the measured hinges. pose({'Hood': 1, 'Front door L': .8})"""
import bpy, json, math; from mathutils import Matrix, Vector
def rot(p, f): c = Vector((p['p'][1], p['p'][0], p['p'][2]))/1000; ax = Vector((p['axis'][1], p['axis'][0], p['axis'][2])); return Matrix.Translation(c) @ Matrix.Rotation(-math.radians(p['max'])*p['sign']*f, 4, ax) @ Matrix.Translation(-c)   # x and y swap places in Blender, which flips the turn
def pose(d):
    P = json.loads(bpy.context.scene['pivots'])
    for o in bpy.data.objects:
        g = o.get('grp') or ''
        if g in d: o.matrix_world = rot(P[g], d[g]) @ o.matrix_world
        k = o.get('on') or ''
        if o.get('strut') and k in d:                         # stretch the stay between its two ends
            a, b = [Vector((q[1], q[0], q[2]))/1000 for q in json.loads(o['strut'])]; b2 = rot(P[k], d[k]) @ b; q = (b-a).rotation_difference(b2-a).to_matrix().to_4x4(); u = (b-a).normalized(); s = (b2-a).length/(b-a).length
            o.data.transform(Matrix.Translation(a) @ q @ Matrix.Scale(s, 4, u) @ Matrix.Translation(-a))
