# flat colour per part, parallel views from all around, glass solid. Lists the parts that can be seen, and where.  args: out.json  part/parts
import bpy, math, sys, json, collections, numpy as np; from mathutils import Vector
out=sys.argv[-2]; me,of=map(int,sys.argv[-1].split('/')); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.filter_width=.01; s.cycles.max_bounces=0; s.view_settings.view_transform='Raw'; r.dither_intensity=0; r.use_persistent_data=True; r.use_compositing=False; r.use_sequencer=False
m=bpy.data.materials.new('id'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); i=t.nodes.new('ShaderNodeObjectInfo'); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(i.outputs['Color'],e.inputs['Color']); t.links.new(e.outputs[0],o.inputs['Surface'])
obs=sorted((q for q in bpy.data.objects if q.type=='MESH'),key=lambda q:q.name)
for k,q in enumerate(obs): q.data.materials.clear(); q.data.materials.append(m); v=k+1; q.color=((v%16+.5)/16,(v//16%16+.5)/16,(v//256+.5)/16,1)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
W,H,R=1800,1000,3e-3; r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100; r.image_settings.file_format='PNG'
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.sensor_fit='HORIZONTAL'; c.ortho_scale=W*R; ob=bpy.data.objects.new('c',c); s.collection.objects.link(ob); s.camera=ob
dirs=[(a,e_) for e_ in (0,25,50) for a in range(0,360,30)]+[(0,89)]; C=Vector((0,1.54,.95)); seen=collections.defaultdict(list); dg=None
for n,(a,el) in enumerate(dirs):
    if n%of!=me: continue
    d=Vector((math.cos(math.radians(a))*math.cos(math.radians(el)),math.sin(math.radians(a))*math.cos(math.radians(el)),math.sin(math.radians(el)))); ob.location=C+d*8; ob.rotation_euler=d.to_track_quat('Z','Y').to_euler(); r.filepath=f'{out}_{a}_{el}.png'; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(r.filepath); im.colorspace_settings.name='Non-Color'; px=np.empty(W*H*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(H,W,4); q=np.floor(px[...,:3]*16+.0).astype(int); ids=q[...,0]+16*q[...,1]+256*q[...,2]; ids[px[...,:3].sum(2)<.02]=0
    dg=bpy.context.evaluated_depsgraph_get(); M=ob.matrix_world
    for k in np.unique(ids):
        if k==0 or k>len(obs): continue
        ys,xs=np.nonzero(ids==k); p=[]
        for j in np.linspace(0,len(ys)-1,min(12,len(ys))).astype(int):
            ok,h,_,_,oo,_=s.ray_cast(dg,M@Vector(((xs[j]+.5-W/2)*R,(ys[j]+.5-H/2)*R,0)),-d)
            if ok and oo.name==obs[k-1].name: p.append([round(h.y*1000),round(h.x*1000),round(h.z*1000)])
        o_=obs[k-1]; seen['|'.join([o_.get('part') or o_.name,o_.get('asm') or '',o_.get('side') or ''])].append([a,el,len(ys),p])
    bpy.data.images.remove(im)
json.dump(seen,open(out+'.json','w'))
