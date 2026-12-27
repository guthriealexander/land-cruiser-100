"""Measure actual wiring center-line clearance in the Blender assembly.

blender -b out/raw.blend -t 4 --python-exit-code 1 -P src/tools/check_harness.py -- out/tmp/clearance.csv

Checks nominal bundle radius at 4 mm intervals. Intersections near a socket
or retainer are reported too. A surface approach is not proof of a physical
clash, particularly at grommets, thin/approximate trim or connections.
Does not infer a pin assignment, a fastener location or a cut length.
"""
from pathlib import Path
import csv, sys, json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
S=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(S))
import lc_wiring as W
root=S.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=Path(args[0]) if args else root/'out/tmp/clearance.csv'
target.parent.mkdir(exist_ok=True,parents=True)
L=W.paths()
actual={o.get('pid'):o for o in bpy.data.objects if o.type=='MESH' and o.get('pid')}
if len(actual)<900:raise RuntimeError('Load the assembled truck')
A={};T={}
def vertices(o):
    a=np.empty(len(o.data.vertices)*3)
    o.data.vertices.foreach_get('co',a)
    m=np.asarray(o.matrix_world)
    return ((a.reshape(-1,3)@m[:3,:3].T+m[:3,3])*1000)[:,[1,0,2]]
for k,o in actual.items():
    v=vertices(o)
    if not len(v):raise ValueError(k)
    A[k]=(v.min(0),v.max(0))
def obstacle(name):
    if name not in T:
        o=actual[name]
        mesh=o.data
        mesh.calc_loop_triangles()
        f=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices',f)
        T[name]=BVHTree.FromPolygons(vertices(o).tolist(),f.reshape(-1,3).tolist(),all_triangles=True)
    return T[name]
names=list(A)
bounds=np.asarray(list(A.values()))
rows=[]
def measure(n,line,r,key):
    orig=np.asarray(line,dtype=float)
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(orig,axis=0),axis=1))]
    u=np.linspace(0,dist[-1],max(2,1+int(np.ceil(dist[-1]/4))))
    v=np.column_stack([np.interp(u,dist,d) for d in orig.T])
    for idx in np.where(np.all((bounds[:,0]<v.max(0)+r)&(bounds[:,1]>v.min(0)-r),axis=1))[0]:
        other=names[idx]
        if other==n:continue
        a,b=A[other]
        inside=np.where(np.all((v>a-r)&(v<b+r),axis=1))[0]
        if not len(inside):continue
        q=obstacle(other)
        contacts=[]
        for j in inside:
            result=q.find_nearest(v[j],r)
            if result[0] is not None and result[3]<r-.15:contacts.append((j,result[3]))
        if not contacts: continue
        ends=np.r_[0,1+np.where(np.diff([c[0] for c in contacts])>1)[0],len(contacts)]
        for start,stop in zip(ends,ends[1:]):
            group=contacts[start:stop]
            lo,hi=group[0][0],group[-1][0]
            mid=int((lo+hi)*.5)
            rows.append([key,n,other,round(float(u[hi]-u[lo]),1),round(r,2),
                  round(r-min(d for j,d in group),1),
                  *(round(float(a),1) for a in v[mid]),
                  round(float(u[lo]),1),round(float(u[-1]-u[hi]),1),
                  'end' if u[lo]<1.5*r or u[-1]-u[hi]<1.5*r else 'interior'])
for i,(name,r,a,_,b) in enumerate(W.SEG):
    measure(name,L[i],r,a+' > '+b)
with target.open('w',newline='',encoding='utf-8-sig') as stream:
    write=csv.writer(stream)
    write.writerow(['Route','Harness','Surface','Span mm','Bundle radius mm','Max radius inside mm',
                   'Center x','Center y','Center z','From start mm','From end mm','Region'])
    write.writerows(sorted(rows,key=lambda x:-x[3]))
print(len(W.SEG),'branches checked.',len(rows),'surface contacts.',
      sum(r[3]>15 and r[-1]=='interior' for r in rows),'interior spans over 15 mm.')
