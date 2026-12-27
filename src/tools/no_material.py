import bpy
for o in bpy.data.objects:
    if o.type=='MESH' and (not o.data.materials or any(m is None for m in o.data.materials)): print('NOMAT',o.name,[m and m.name for m in o.data.materials],len(o.data.polygons))
