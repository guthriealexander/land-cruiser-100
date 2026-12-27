"""parts whose surfaces cross each other: blender -b work.blend -P clash.py -- out.json"""
import bpy, sys, json, time, numpy as np
from mathutils.bvhtree import BVHTree
t0=time.time(); out=sys.argv[-1]; P={}
for o in bpy.data.objects:
    if o.type!='MESH' or not len(o.data.polygons): continue
    pid=o.get('pid') or o.name
    me=o.data; n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',f); e=P.setdefault(pid,[[],[],0]); e[0].append(v*1000); e[1].append(f.reshape(-1,3)+e[2]); e[2]+=n
Q={}
for k,(v,f,_) in P.items(): v=np.vstack(v); f=np.vstack(f); Q[k]=(v,f,BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),v.min(0),v.max(0))
K=sorted(Q); R=[]
for i,a in enumerate(K):
    A=Q[a]
    for b in K[i+1:]:
        C=Q[b]
        if (A[3]>C[4]).any() or (C[3]>A[4]).any(): continue
        ov=A[2].overlap(C[2])
        if len(ov)<3: continue
        c=A[0][A[1][sorted({x for x,_ in ov})]].mean(1); d=c.max(0)-c.min(0); m=c.mean(0)
        ia=np.unique(A[1][sorted({x for x,_ in ov})]); s1=[0,0]
        for q in A[0][ia[::max(1,len(ia)//400)]]:
            h=C[2].find_nearest(q.tolist())
            if h[0] is None: continue
            w=np.array(q)-np.array(h[0]); t=float(w@np.array(h[1])); s1[t>0]=max(s1[t>0],abs(t))
        deep=round(min(s1),1)
        R.append([deep,a,b,len(ov),round(float(np.linalg.norm(d))),[round(m[1]),round(m[0]),round(m[2])]])
json.dump(sorted(R,key=lambda r:-r[0]),open(out,'w')); print('CLASH parts',len(K),'pairs',len(R),'time %.0f'%(time.time()-t0))
