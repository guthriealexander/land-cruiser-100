# free space for route.py, in final heights: blender -b ../out/raw.blend -P field2.py -- k n out.npz [regex of parts to leave out]
import bpy,sys,re,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0]); import lc_rig as RG
a=sys.argv[sys.argv.index('--')+1:]; k,n,out=int(a[0]),int(a[1]),a[2]; skip=re.compile(a[3]) if len(a)>3 else None
PL,PH=RG.pose2(*RG.LO),RG.pose2(*RG.HI); V=[];F=[];c=0
for o in bpy.data.objects:
    if o.type!='MESH' or (skip and skip.search(o.name)): continue
    me=o.data; v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)[:,[1,0,2]]*1000
    if v[:,0].min()>(3800 if len(a)>4 else 3080) or v[:,0].max()<(-680 if len(a)>4 else -420) or v[:,2].min()>1200: continue
    me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',f); V.append(v);F.append(f.reshape(-1,3)+c);c+=len(v)
    r=RG.rig_of(o['part'],{'left':'L','right':'R'}.get(o['side'],'')) if 'part' in o else None
    for p in (PL,PH) if r else (): V.append(RG.moved(v,r,p));F.append(f.reshape(-1,3)+c);c+=len(v)
T=BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(F).tolist(),all_triangles=True)
WIDE=len(a)>4; X=np.arange(-660,3790,14) if WIDE else np.arange(-420,3080,14);Y=np.arange(-868,869,14) if WIDE else np.arange(-798,799,14);Z=np.arange(340,1181,14); ys=[j for j in range(len(Y)) if j%n==k]; D=np.zeros((len(X),len(ys),len(Z)),np.uint8)
for b,j in enumerate(ys):
    for i,x in enumerate(X):
        for m,z in enumerate(Z):
            if (z>(860 if abs(Y[j])>540 else 760) and x>1240) if WIDE else (z>760 and x>1000): continue
            r=T.find_nearest(Vector((x,Y[j],z)),32); D[i,b,m]=200 if r[3] is None else int(r[3]*6)
np.savez_compressed(out,D=D,ys=ys,X=X,Y=Y,Z=Z)
