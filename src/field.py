# distance field (mm, capped) around the truck's lower structure, 12 mm grid, split over y slabs
# free space around the lower structure for route_ahc.py: blender -b ../out/raw.blend -P field.py -- k n out.npz
import bpy,sys,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
sys.path.insert(0,__file__.replace('\\','/').rsplit('/',1)[0]); import lc_points as M; import lc_rig as RG
step=lambda t: np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); fin=lambda x,y,z: z-M.drop(x)*(1-(step((z-745)/230) if x>200 and y<-380 else 0))          # drawn height -> height in the finished model
PL,PH=RG.pose2(*RG.LO),RG.pose2(*RG.HI)
k,n,out=int(sys.argv[-3]),int(sys.argv[-2]),sys.argv[-1]
V=[];F=[];c=0
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)[:,[1,0,2]]*1000
    me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',f); V.append(a);F.append(f.reshape(-1,3)+c);c+=len(a)
    r=RG.rig_of(o['part'],{'left':'L','right':'R'}.get(o['side'],'')) if 'part' in o else None
    for p in (PL,PH) if r else (): V.append(RG.moved(a,r,p));F.append(f.reshape(-1,3)+c);c+=len(a)
T=BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(F).tolist(),all_triangles=True)
X=np.arange(-140,3080,12);Y=np.arange(-804,805,12);Z=np.arange(380,1240,12); ys=[j for j in range(len(Y)) if j%n==k]
D=np.zeros((len(X),len(ys),len(Z)),np.uint8)
for b,j in enumerate(ys):
    for i,x in enumerate(X):
        for m,z in enumerate(Z):
            if z>700 and x>1000: continue
            r=T.find_nearest(Vector((x,Y[j],fin(x,Y[j],z))),40); D[i,b,m]=200 if r[3] is None else min(200,int(r[3]*4))
np.savez_compressed(out,D=D,ys=ys,X=X,Y=Y,Z=Z)
