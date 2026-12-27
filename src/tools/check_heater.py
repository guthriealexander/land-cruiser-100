"""Check the heater assembly and the illustrated bench sequence.

Run using Blender, first on the raw model and again on work.blend.
Only the removed heater is present. Pipes and both servos are separated
in Toyota's bench order, not while the housing is still in the vehicle.
"""
import sys
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_glove import mesh, tree
import lc_front_heater as h

ACTIONS=[
    (h.P,(-56,0,0)),
    (h.B,(0,0,53)),
    (h.K,(0,0,55)),
    (h.CORE,(0,0,278)),
    (h.O,(0,72,0)),
    (h.M,(0,0,-66)),
    (h.F,(0,0,-85)),
    (h.LINK,(0,54,0)),
    (h.V,(102,0,0))
]
def test():
    remain={name for name,_ in ACTIONS}|{h.H,h.MIX,h.OUT,h.AS}
    assembly={o['pid']:mesh(o)for o in bpy.data.objects if o.get('pid') in remain}
    assert not (remain-set(assembly)),sorted(remain-set(assembly))
    fixed={a:tree(*x) for a,x in assembly.items()}
    count=0
    contacts={}
    for name,dp in ACTIONS:
        remain.remove(name)
        vertices,faces=assembly[name]
        n=max(15,int(np.linalg.norm(dp)/3))
        for i,point in enumerate(np.linspace((0,0,0),dp,n+1)):
            p=vertices+point
            body=tree(p,faces)
            count+=1
            for q in remain:
                hits=body.overlap(fixed[q])
                if hits:
                    v=p[faces[[l for l,_ in hits]]].mean(axis=1)
                    contacts.setdefault((name,q),[]).append((i,round(float(np.linalg.norm(point)),2),len(hits),np.mean(v,axis=0).round(1)))
    print('Heater',count,'positions,',len(ACTIONS),'bench operations,',len(contacts),'conflicts')
    for (a,b),rows in sorted(contacts.items()):
        print(a,'/',b,'steps',len(rows),rows[0],rows[-1])
    if contacts:raise RuntimeError('Check the heater housing, core and link positions above')
if __name__=='__main__':test()
