"""Check the ACIS linkage and all eight bypass bores in the assembled model.

Run in Blender on both out/raw.blend and out/work.blend. This verifies the
motion of the illustration, not a stroke dimension or a Toyota specification.
"""
from pathlib import Path
import math,sys
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_glove import mesh,tree
from check_cams import rotate
import lc_acis as a
from lc_powertrain import ENGINE


def check():
    parts={o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}
    fixed=[a.DECK,a.ACT,a.LINE,a.SUP,a.LEAD,a.MAN,a.VSV,'Engine wire','V-bank cover',
           'Water bypass joint, rear','Air injection vacuum hose L','Air injection vacuum hose R']
    solid={n:tree(*mesh(parts[n])) for n in fixed}
    v,f=mesh(parts[a.CUT])
    r,g=mesh(parts[a.ROD])
    p0,d0=a.joint(0)
    contacts={}
    def test(h,k,v,f,u,t):
        hits=h.overlap(t)
        if not hits:return
        q=v[f[np.unique([j for j,_ in hits])]].mean(1)
        contacts.setdefault(k,[]).append((len(hits),round(float(u),1),q.mean(0).round(1).tolist(),
                                           q.min(0).round(1).tolist(),q.max(0).round(1).tolist()))
    stroke=[]
    for angle in np.linspace(0,a.STOP,87):
        p,d=a.joint(angle)
        tilt=math.degrees(math.atan2(d[1],d[2])-math.atan2(d0[1],d0[2]))
        assert np.linalg.norm(rotate(p0,a.SHAFT,angle)-p)<.00001
        assert np.linalg.norm(rotate(d0,d0*0,tilt)-d)<.00001
        stroke.append(float(np.linalg.norm(p-a.GUIDE)))
        for name,(v0,f0) in [(a.CUT,(rotate(v,a.SHAFT,angle),f)),
                            (a.ROD,(rotate(r,p0,tilt)+p-p0,g))]:
            t=tree(v0,f0)
            for n,h in solid.items():
                test(t,(name,n),v0,f0,angle,h)
            if name==a.CUT:discs=t
            else:test(t,('rod','crank'),v0,f0,angle,discs)
    for k,z in contacts.items():print(k,len(z),'poses',max(z))
    assert np.min(np.diff(stroke))>0
    if contacts:raise AssertionError('ACIS stroke touches a neighboring part')
    # An open disc leaves both sides of the central spindle clear for
    # the short path from plenum to upper duct. Check actual bore geometry.
    for x in a.AXES:
        for y in (-10.,10.):
            p=np.array([x+ENGINE,y,1062.])
            for t in (solid[a.DECK],solid[a.MAN],discs):
                pt,_,_,_=t.ray_cast(p,a.Z,31.)
                assert pt is None,(x,y,list(pt))
    print('ACIS, 87 poses. Rod stroke %.3f mm. 8 open bores, 16 rays.'%(stroke[-1]-stroke[0]))


if __name__=='__main__':check()
