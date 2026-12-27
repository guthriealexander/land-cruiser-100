"""Check the illustrated front fan withdrawal against the model.

Use Blender in background on raw.blend and work.blend. The short
blower lead has been unplugged and pulled aside, as in the walkthrough.
These offsets are for the viewer, not workshop measurements.
"""
from pathlib import Path
import sys
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_glove import mesh,tree
OFFSETS=((0,0,0),(0,0,-102),(34,0,-137),(180,0,-150))
def sweep():
    local={}
    for o in bpy.data.objects:
        if o.type!='MESH' or 'pid' not in o:continue
        a=o['pid'].removeprefix('NEW ')
        b=np.asarray(o.bound_box)[:,[1,0,2]]*1000
        if (b.max(0)<[650,-624,610]).any() or (b.min(0)>[1080,-378,960]).any():continue
        if a=='Blower motor wire':continue
        v,f=mesh(o)
        if a=='Front blower motor':
            vertices,faces=v,f
        else:
            local[a]=tree(v,f)
    assert {'Front floor carpet','Front floor panel','Blower unit case','Blower motor controller'}<=local.keys()
    hits={}
    path=np.concatenate([np.linspace(a,b,36)[:-1] for a,b in zip(OFFSETS,OFFSETS[1:])]+[np.array(OFFSETS[-1:])])
    for i,dp in enumerate(path):
        p=vertices+dp
        spec=tree(p,faces)
        for a,t in local.items():
            hit=spec.overlap(t)
            if hit:
                h=p[faces[[l for l,_ in hit]]].mean(axis=1)
                hits.setdefault(a,[]).append((i,len(h),h.mean(0).round(1).tolist()))
    print('BLOWER',len(path),'positions',len(local),'neighbors',len(hits),'conflicts')
    for a,h in hits.items():print(a,len(h),h[0],h[-1])
    if hits:raise RuntimeError('Review fan motion')
if __name__=='__main__':sweep()
