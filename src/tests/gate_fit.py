"""Run in Blender on out/work.blend. Geometry queries only, no rendering.

Guard the viewing passage to the spare tire hoist and the sight line
through the seam below the liftgate garnish. Vehicle coordinates in mm.
The sampling radii belong to this model, not to a Toyota tool drawing.
"""
import math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def surface(obj):
    me = obj.data
    p = np.empty(3*len(me.vertices),dtype=np.float32)
    me.vertices.foreach_get('co',p)
    mat = np.array(obj.matrix_world)
    v = (p.reshape(-1,3) @ mat[:3,:3].T + mat[:3,3])[:,[1,0,2]]*1000
    me.calc_loop_triangles()
    tri = np.empty(3*len(me.loop_triangles),dtype=np.int32)
    me.loop_triangles.foreach_get('vertices',tri)
    return BVHTree.FromPolygons(v.tolist(),tri.reshape(-1,3).tolist(),all_triangles=True)

def near(obj,mn,mx):
    m = np.array(obj.matrix_world)
    box = (np.array(obj.bound_box) @ m[:3,:3].T + m[:3,3])[:,[1,0,2]]*1000
    return (box.max(axis=0)>=mn).all() and (box.min(axis=0)<=mx).all()

parts = {o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}
door = surface(parts['Tail gate panel'])
hatch = surface(parts['Hatch panel'])

def check_seam():
    from collections import Counter
    blocked=0
    stops=Counter()
    nearby={k:surface(obj) for k,obj in parts.items()
              if k not in {'Hatch panel','Tail gate panel'} and near(obj,[3650,-565,945],[4080,565,1060])}
    holes=[]
    for y in range(-555,556,3):
        x = float(np.interp(abs(y),[0,60,115,220,330,405,465,510,550,576],
                            [3839,3841,3845,3845,3841,3831,3821,3814,3810,3808.47]))
        for z in range(996,1027):
            for dz in (-.12,0.,.16):
                direction=Vector((-1,0,dz)).normalized()
                start=Vector((x,y,z+.25))-direction*250
                if any(b.ray_cast(start,direction,440)[0] is not None for b in (door,hatch)):
                    blocked+=1
                else:
                    all_hits=[]
                    for k,part in nearby.items():
                        p=part.ray_cast(start,direction,440)
                        if p[0] is not None:all_hits.append((p[3],k))
                    if all_hits:
                        stops[min(all_hits)[1]]+=1
                        blocked+=1
                    else:
                        holes.append((y,z,dz))
    print('Gate garnish, handle and hardware rays',sum(stops.values()))
    print('Gate seam rays',blocked+len(holes),'open',len(holes),'sample misses',holes[:6])
    return holes

def check_hoist():
    cap='Spare wheel carrier lid'
    drive='Spare tire carrier'
    parts_near={name:surface(obj) for name,obj in parts.items()
                if near(obj,[3480,-14,465],[4010,40,692])}
    start=Vector((3940.5,22,653.4))
    end=Vector((3503,0,487.2))
    d=(end-start).normalized()
    u=d.cross(Vector((0,1,0))).normalized()
    w=d.cross(u)
    length=(end-start).length+52
    faults=[]
    tested=0
    for radius in (0,4,6.5,8,9):
        count=201 if radius else 1
        for j in range(count):
            a=j*2*math.pi/count
            origin=start-d*52+radius*(math.cos(a)*u+math.sin(a)*w)
            if not radius:
                assert parts_near[drive].ray_cast(origin,d,length+64)[0] is not None
                assert parts_near[cap].ray_cast(origin,d,96)[0] is not None
            for name,b in parts_near.items():
                if name in (cap,drive):
                    continue
                p=b.ray_cast(origin,d,length)[0]
                if p is not None:
                    faults.append((name,tuple(round(x,1) for x in p)))
            tested+=1
    print('Spare hoist rays',tested,'parts nearby',len(parts_near),'obstructions',len(faults),faults[:5])
    return faults

if __name__=='__main__':
    missed=check_seam()
    faults=check_hoist()
    assert not missed and not faults
