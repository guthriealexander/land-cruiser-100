# blender -b model.blend -P dump.py -- out.npz : every part as triangles in vehicle millimetres, with loose pieces
import bpy, sys, json, time, numpy as np
t0=time.time(); out=sys.argv[-1]
MI=[];V=[];T=[];vo=[0];to=[0];meta=[];piece=[]
def pieces(nv,tri,co):
    # weld by position (0.02 mm), then label connected components
    key=np.round(co/0.02).astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); n=w.max()+1
    lab=np.arange(n); a=w[tri]
    while True:
        m=np.minimum(np.minimum(lab[a[:,0]],lab[a[:,1]]),lab[a[:,2]]); new=lab.copy()
        for k in range(3): np.minimum.at(new,a[:,k],m)
        new=new[new]
        if (new==lab).all(): break
        lab=new
    _,l=np.unique(lab,return_inverse=True); return l.ravel()[w[tri[:,0]]]
for o in sorted((o for o in bpy.data.objects if o.type=='MESH' and 'part' in o),key=lambda o:o.name):
    me=o.data; me.calc_loop_triangles(); n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    M=np.array(o.matrix_world); co=(co@M[:3,:3].T+M[:3,3])
    tri=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3)
    mi=np.empty(len(tri),np.int32); me.loop_triangles.foreach_get('material_index',mi); names=[bpy.data.materials.find(m.name) for m in me.materials] or [0]; MI.append(np.array(names)[mi]); V.append(co.astype(np.float32)); T.append(tri); vo.append(vo[-1]+n); to.append(to[-1]+len(tri))
    meta.append({k:(o[k] if not hasattr(o[k],'to_list') else o[k].to_list()) for k in o.keys() if k in('part','side','asm','out','first','grp','on','fix','tq')}|{'name':o.name})
scale=float(np.abs(np.concatenate(V)).max()); print('max coordinate',scale)
f=1000. if scale<50 else 1.
P=[pieces(len(v),t,v*f) for v,t in zip(V,T)]
np.savez(out,M=np.concatenate(MI),mats=json.dumps([m.name for m in bpy.data.materials]),V=np.concatenate(V)*f,T=np.concatenate(T),vo=vo,to=to,P=np.concatenate(P),meta=json.dumps(meta)); print(len(V),'parts',to[-1],'triangles',sum(p.max()+1 for p in P),'pieces',round(time.time()-t0,1),'s')
