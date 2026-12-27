import bpy,sys,re,collections
a=sys.argv[sys.argv.index('--')+1:]; R=[]
for f in a:
    bpy.ops.wm.open_mainfile(filepath=f); d=collections.defaultdict(collections.Counter)
    for o in bpy.data.objects:
        if o.type=='MESH':
            for p in o.data.polygons: m=o.data.materials[p.material_index] if p.material_index<len(o.data.materials) else None; d[re.sub(r'\.\d+$','',o.name)][re.sub(r'\.\d+$','',m.name) if m else 'NONE']+=p.area
    R.append(d); print('FILE materials',len({re.sub(r"\.\d+$","",m.name) for m in bpy.data.materials if m.users}),len(bpy.data.materials))
n=0
for k in R[0]:
    A,B=R[0][k],R[1].get(k,{}); ta,tb=sum(A.values()),sum(B.values()) or 1
    for m in set(A)|set(B):
        x,y=A.get(m,0)/ta,B.get(m,0)/tb
        if abs(x-y)>.12 or (x>.01 and y==0) or (m not in A): n+=1; print('MAT',k,m,round(x,2),'->',round(y,2))
print('DIFF',n)
