"""loose pieces that lost a large share of their surface in the fit stage. blender -b -P lost.py -- raw.blend fitted.blend"""
import bpy, sys, bmesh; from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index('--')+1:]
def load(f):
    bpy.ops.wm.open_mainfile(filepath=f); r={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        me=o.data; mw=o.matrix_world; bm=bmesh.new(); bm.from_mesh(me); bm.transform(mw); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); r[o.name]=(bm,[m.name if m else '' for m in me.materials])
    return r
A=load(a[0]); keep={}
for n,(bm,m) in A.items():
    bm.faces.ensure_lookup_table(); bm.faces.index_update(); seen=set(); P=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; g=[]; seen.add(f.index)
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        P.append([(tuple(((x.edges[0].verts[0].co+x.edges[0].verts[1].co)/2)),x.calc_area(),m[x.material_index] if x.material_index<len(m) else '',tuple(x.normal)) for x in g])
    keep[n]=P
T={n:(BVHTree.FromBMesh(bm),[min(v.co[i] for v in bm.verts) for i in range(3)],[max(v.co[i] for v in bm.verts) for i in range(3)]) for n,(bm,m) in A.items() if len(bm.faces)}
from mathutils import Vector
RAY=Vector((.4371,.2113,.8742)).normalized()
def hid(q):
    p=Vector(q[0])+Vector(q[3])*3e-4
    for n,(t,lo,hi) in T.items():
        if any(p[i]<lo[i]-.003 or p[i]>hi[i]+.003 for i in range(3)): continue
        if n!=cur and t.find_nearest(p)[3]<.004: return True
        c=0; o=p.copy()
        for _ in range(100):
            h,nn,i,d=t.ray_cast(o,RAY)
            if h is None: break
            c+=1 if nn.dot(RAY)>0 else -1; o=h+RAY*1e-6
        if c>0: return True
    return False
B=load(a[1]); R=[]
for n,P in keep.items():
    if n not in B: print('MISSING PART',n); continue
    bm=B[n][0]
    if not len(bm.faces): print('EMPTY PART',n); continue
    t=BVHTree.FromBMesh(bm); cur=n
    for g in P:
        s=sum(q[1] for q in g); l=sum(q[1] for q in g if t.find_nearest(q[0])[3]>.004 and not hid(q))
        if s>4e-4 and l/s>.30:
            c=[sum(q[0][i]*q[1] for q in g)/s*1000 for i in (1,0,2)]; R.append((l*1e4,l/s,n,g[0][2],[round(x) for x in c]))
R.sort(reverse=True); print('PIECES LOST',len(R))
for r in R: print('%7.0f cm2 %3.0f%% | %s | %s %s'%(r[0],100*r[1],r[2],r[3],r[4]))
