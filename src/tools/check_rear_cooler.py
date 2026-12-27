"""Check the working space at the rear A/C joints on the US 2006 model.

Use Blender on both out/raw.blend and out/work.blend. This checks the
estimated geometry, not access to a live refrigerant system. RM0000018PT000X
step 3 and RM0000018PU000X step 7 address different connections.
"""
from pathlib import Path
import sys
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_glove import mesh,tree

def test():
    objs={o.get('pid'):o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}
    # On the disassembled evaporator, check that both tool axes are clear
    # above the two hex recesses, including between the curved inlet pipes.
    core=tree(*mesh(objs['Rear evaporator']))
    for y in (-786,-772):
        radius=5/np.sqrt(3)
        d=min(core.find_nearest((3334,y,z))[3] for z in np.arange(1033,1124,.5))
        print('Hex key radial clearance',y,round(d-radius,2),'mm')
        if d<radius+.12:raise RuntimeError('Valve driver reaches evaporator')
    # Slide off both retained tubes. The bolt and washer are out first.
    part='Rear cooler tube plate'
    v,f=mesh(objs[part])
    faces=f[v[f,2].min(1)>788.9]
    assert len(faces)>45
    fixed={}
    for name,o in objs.items():
        if name==part:continue
        q=np.asarray(o.bound_box)[:,[1,0,2]]*1000
        if (q.max(0)<[3372,-871,785]).any() or (q.min(0)>[3434,-798,797]).any():continue
        fixed[name]=tree(*mesh(o))
    assert 'Rear cooler floor tubes' in fixed
    assert 'A/C suction tube, rear, under the floor' in fixed
    assert 'A/C liquid tube, rear, under the floor' in fixed
    collisions={}
    steps=np.linspace(0,25,101)
    for d in steps:
        tool=tree(v+[0,d,0],faces)
        for k,b in fixed.items():
            if tool.overlap(b):
                collisions.setdefault(k,[]).append(float(d))
    print('Sliding plate',len(steps),'positions,',len(fixed),'neighbors,',len(collisions),'conflicts')
    for name,d in collisions.items():print(name,'first/last mm',d[0],d[-1])
    if collisions:raise RuntimeError('Check tube slot and well clearance')

if __name__=='__main__':test()
