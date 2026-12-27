"""Sweep the bin and cord against the passenger dash, in millimeters.

blender -b out/work.blend -P src/tools/check_glove.py
Run on raw.blend too. The hinge pin, bearings and mating trim are included.
"""
import bpy,sys,json
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import lc_glove as gl

def mesh(o):
    m=o.data
    m.calc_loop_triangles()
    v=np.empty(len(m.vertices)*3)
    f=np.empty(len(m.loop_triangles)*3,np.int32)
    m.vertices.foreach_get('co',v)
    m.loop_triangles.foreach_get('vertices',f)
    return v.reshape(-1,3)[:,[1,0,2]]*1000,f.reshape(-1,3)
def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def sweep():
    local={}
    for o in bpy.data.objects:
        if o.type!='MESH' or 'pid' not in o:continue
        a=o['pid'].removeprefix('NEW ')
        b=np.asarray(o.bound_box)[:,[1,0,2]]*1000
        if (b.max(0)<[938,-596,820]).any() or (b.min(0)>[1240,-205,1050]).any():continue
        v,f=mesh(o)
        if a==gl.D:
            assert o['grp']==gl.M
            vertices,faces=v,f
        elif a==gl.S:
            assert o['on']==gl.M and not o['grp']
        else:local[a]=tree(v,f)
    hinge=np.asarray(gl.PIVOT)
    A=np.asarray(gl.STOP)
    points={}
    crossings={}
    cord=[]
    for i in range(gl.ANGLE+1):
        c=np.cos(np.deg2rad(i))
        s=np.sin(np.deg2rad(i))
        rot=np.array(((c,0,s),(0,1,0),(-s,0,c)))
        p=hinge+(vertices-hinge)@rot.T
        spec=tree(p,faces)
        q=hinge+rot@(gl.END-hinge)
        cord.append(float(np.linalg.norm(q-A)))
        for a,t in local.items():
            hit=spec.overlap(t)
            if hit:
                h=p[faces[[l for l,_ in hit]]].mean(axis=1)
                crossings.setdefault(a,[]).append((i,len(h),h.min(0).round(1).tolist(),h.max(0).round(1).tolist()))
            if a!=gl.B:
                for v in np.linspace(A,q,24):
                    if t.find_nearest(v,1.28)[0] is not None:
                        points.setdefault(a,[]).append((i,v.round(1).tolist()))
                        break
    print('GLOVE',len(local),'neighbors',gl.ANGLE+1,'positions','cord mm',np.round([min(cord),max(cord)],2).tolist())
    for a,h in crossings.items():print('Glove contact',a,len(h),h[0],h[-1])
    for a,h in points.items():print('Cord contact',a,len(h),h[0],h[-1])
    if crossings or points:raise RuntimeError('Check glove compartment contacts above')
if __name__=='__main__':sweep()
