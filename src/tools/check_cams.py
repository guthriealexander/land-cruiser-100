"""Exercise the valve train of the real-time model in Blender.

blender -b out/raw.blend -t 4 --python-exit-code 1 -P src/tools/check_cams.py
Run again after fit. Mechanical orientation check only. This cannot prove
timing, clearances or safe procedures on a truck.
"""
from pathlib import Path
import math
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_glove import mesh,tree
import lc_inner as I
import lc_camprofile as cp
import lc_camdrive as cd
import lc_vvti as vv
from lc_powertrain import ENGINE


def rotate(v,c,a):
    t=math.radians(a)
    u,s=math.cos(t),math.sin(t)
    return (v-c)@np.array([[1,0,0],[0,u,-s],[0,s,u]])+c


def sweep():
    obj={o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}
    cache={}
    def geo(n):
        if n not in cache:cache[n]=mesh(obj[n])
        return cache[n]
    hits={}
    names=['Camshaft bearing caps','Camshaft oil seal','Camshaft housing plug',
           'Camshaft oil feed pipe','Cylinder head','Spark plug tubes','Oil control valve filter']
    def overlap(source,v,f,obstacles,pose):
        a=tree(v,f)
        for name,target in obstacles.items():
            ov=a.overlap(target)
            if ov:
                ids=np.array([j for j,_ in ov])
                p=v[f[ids]].mean((0,1))
                hits.setdefault((source,name),[]).append((pose,len(ov),p.round().astype(int).tolist()))
        return a
    errors=[]
    pulls=0
    for s,L in ((1,' L'),(-1,' R')):
        c=vv.CAM[s]; e=vv.EXC[s]
        fixed={n:tree(*geo(n+L)) for n in names}
        wall=tree(*geo(cd.TUBE+L))
        # Pins, pulley bores, the LH pulse target and both stampings.
        # Pull each part parallel to the cam axis. Leave the four small
        # setting screws integral with the controller at every step.
        front=['Camshaft timing pulley bolts','Camshaft timing pulley',
               'Rear No.2 timing belt plate','Rear timing belt plate']
        seated={n:tree(*geo(n+L)) for n in (*front,cd.TUBE,cd.CAP,cd.WASHER)}
        for n,distance in zip(front,(32,81,108,117)):
            seated.pop(n)
            v,f=geo(n+L)
            for dx in np.linspace(0,distance,1+int(distance)):
                overlap(n+L,v-cd.X*dx,f,seated,dx)
                pulls+=1
        # One pulley carries the three-window pulse target. Check the
        # full revolution against the stationary pickup and rear plates.
        static={n:tree(*geo(n+L)) for n in front[2:]}
        if s>0:static['C31']=tree(*geo('Camshaft position sensor'))
        for n in front[:2]:
            v,f=geo(n+L)
            for a in np.arange(0,360.,5):
                overlap(n+L,rotate(v,c,a),f,static,a)
        for a in np.linspace(0,22.5,46):
            for n in ['VVT-i vane rotor','VVT-i lock pin','Camshaft, intake',cd.CENTRE]:
                v,f=geo(n+L)
                q=rotate(v,c,a)
                if n=='VVT-i lock pin' and a==0:q[:,0]-=3.2
                overlap(n+L,q,f,{'housing':wall},a)
        for a in np.arange(0,360.,5):
            drive={}
            for n,axis,angle in ((cd.TUBE,c,a),(cd.GEAR,c,a),(cd.SCREWS,c,a),
                        ('Camshaft, intake',c,a+11.25),('Camshaft, exhaust',e,-a),
                        ('Camshaft sub gear',e,-a)):
                v,f=geo(n+L)
                q=rotate(v,axis,angle)
                other={**fixed,**drive} if axis is e else fixed
                a0=overlap(n+L,q,f,other,a)
                if n in (cd.GEAR,cd.SCREWS,'Camshaft, exhaust'):drive[n]=a0
        for n in range(1,9):
            if I.cylinder(n)[0]!=s:continue
            fire=I.FIRE[n]
            for ex,word in ((0,'Intake'),(1,'Exhaust')):
                va,fa=geo(word+' valves, cylinder '+str(n))
                vs,fs=geo('Valve springs, '+word.lower()+' '+str(n))
                vc,fc=geo('Camshaft, '+word.lower()+L)
                x=I.cylinder(n)[2]+ENGINE
                u,v=I.valve(s,x,ex)
                d=(u-v)/np.linalg.norm(u-v)
                low=v+cp.SPRING_SEAT*d
                start=cp.lift(ex,fire,0)
                h=cp.SPRING_STOP-cp.SPRING_SEAT-start
                for j,travel in enumerate(np.linspace(0,cp.TOTAL-cp.LASH[ex],9)):
                    q=va+(start-travel)*d
                    spr=vs+(start-travel)*((vs-low)@d)[:,None]*d/h
                    current=overlap(word+str(n),q,fa,{'head':fixed['Cylinder head']},j)
                    overlap('springs '+word+str(n),spr,fs,{'head':fixed['Cylinder head'],
                            'retainer':current},j)
                # Actual support surfaces of the two assembled lobes and
                # flat buckets. Examine every crank degree at both stops.
                for dx in (-17,17):
                    cid=np.abs(vc[:,0]-x-dx)<4.19
                    lob=vc[cid]
                    contact=np.abs(va[:,0]-x-dx)<15.5
                    bucket=va[contact]
                    fulcrum=u if dx==0 else u+cd.X*dx
                    seat=((bucket-fulcrum)@(-d)).min()
                    assert len(lob)>80
                    diff=[]
                    for adv in ((0,) if ex else (0,45)):
                        angles=np.arange(720)
                        theta=np.deg2rad(angles*(-.5 if ex else .5)+adv*.5)
                        rel=lob-fulcrum
                        y,z=-d[1:]
                        rise=np.outer(rel[:,1],y*np.cos(theta)-z*np.sin(theta))+np.outer(
                              rel[:,2],y*np.sin(theta)+z*np.cos(theta))
                        lift=np.array([cp.lift(ex,fire,k,adv) for k in angles])
                        clearance=seat+lift-start-rise.max(0)
                        diff.extend(clearance[lift>.02])
                        if clearance.min()<-.04:
                            raise AssertionError((word,n,dx,adv,'bucket interference',clearance.min()))
                    errors.extend(diff)
    for pair,contacts in hits.items():
        print(pair,len(contacts),'poses. Worst',max(contacts,key=lambda v:v[1]))
    print('Timing drive',pulls,'axial positions, both banks')
    print('Lobes',len(errors),'samples on lift. Gap range',round(min(errors),4),round(max(errors),4))
    assert max(errors)<.06
    if hits:raise AssertionError('Inspect contact areas above.')
    print('Both phasers, cam gears, 32 buckets and 32 springs passed.')


if __name__=='__main__':sweep()
