"""Installed engine checks on out/raw.blend and out/work.blend.

blender -b out/work.blend -t 4 --python-exit-code 1 -P src/tests/engine_fit.py

All dimensions in vehicle mm. These are alignment checks for this model.
Do not apply them as Toyota specifications, hose lengths or service limits.
"""
from functools import lru_cache
from pathlib import Path
import json, sys
import bpy
import numpy as np

SRC=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(SRC),str(SRC/'tools')]
from check_glove import mesh,tree
from lc_powertrain import ENGINE,TRANS,TRANSFER
import lc_engine_mount as mounts
import lc_vcover as cover

parts={o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}
@lru_cache(None)
def geometry(n):
    o=parts[n]
    assert np.allclose(np.array(o.matrix_world),np.eye(4)),n
    return mesh(o)

@lru_cache(None)
def solid(n):
    return tree(*geometry(n))

def ring(n,center,direction,radius,minimum=10,tol=.12):
    v=geometry(n)[0]-center
    d=np.array(direction)
    a=v@d
    r=np.linalg.norm(v-a[:,None]*d,axis=1)
    count=int(np.count_nonzero((abs(a)<tol)&(abs(r-radius)<tol)))
    assert count>=minimum,(n,center,radius,count)

def mounting():
    assert ENGINE==TRANS==TRANSFER
    for sign,side in ((1,' L'),(-1,' R')):
        at,d=mounts.frame(sign)
        def p(x,y,z):return at(x,y,z)+[ENGINE,0,0]
        name='Engine mount'+side
        bracket='Engine mount bracket'+side
        y=[0,sign,0]
        for h in (-1,1):
            x=h*mounts.EAR
            ring('Engine crossmember',p(x,0,-21.2),d,10)
            ring(name,p(x,0,5.31),d,10.71)
            ring(name,p(x,0,5.31-25.2+.68),d,4.94)
            for z in (640,688):
                block=mounts.X0+ENGINE+h*46
                ring('Cylinder block',[block,sign*170,z],y,13.28)
                ring(bracket,[block,sign*180.11,z],y,10.1)
        ring(name,p(0,mounts.STUD,81.25),d,5.69)
        ring(bracket,p(0,mounts.STUD,65.06),d,13.1)
    print('Both inclined perches, four base bolts, two center posts and eight block bolts aligned')
    for no,s,x,u,v in cover.POSTS:
        n='V-bank cover bracket No.'+str(no)
        ring('Intake manifold',[x+ENGINE,s*86,cover.BASE],[0,0,1],6.8)
        ring(n,[x+ENGINE,s*86,cover.BASE+.12+2.31],[0,0,1],2.95)
        z=cover.PAD+cover.rise(u)
        ring(n,[u+ENGINE,s*v,z+(9 if no<3 else -2.2-5)],[0,0,1],2.94 if no<3 else 6.5,tol=.21)
        z=cover.WELL+.12+cover.rise(u)
        ring('V-bank cover',[u+ENGINE,s*v,z+(0 if no<3 else .1)],[0,0,1],7 if no<3 else 2.92,tol=.23)
    print('Four cover bracket feet, upper hardware and manifold bosses aligned')

def gap(a,b):
    v=geometry(a)[0]
    w=geometry(b)[0]
    lo,hi=w.min(0),w.max(0)
    t=solid(b)
    # Lower bound for point to face distance. Checking in this order
    # avoids casting every vertex of a large housing.
    d=np.linalg.norm(np.maximum(np.maximum(lo-v,v-hi),0),axis=1)
    m=1e9
    for i in np.argsort(d):
        if d[i]>=m:break
        e=t.find_nearest(v[i],m)[3]
        if e is not None:m=min(m,e)
    return m

def pairs():
    count=0
    for group in [
        ('Intake air connector','Air cleaner cap','Throttle body'),
        ('Fuel main hose','Fuel filter','Fuel pressure pulsation damper'),
        ('Fuel return hose','Fuel pressure regulator','Fuel return pipe'),
        ('Fuel return hose, to the frame','Fuel return pipe','Fuel return tube'),
        ('EVAP line, canister to purge valve','Purge valve (VSV for EVAP)'),
        ('EVAP hose, purge valve to manifold','Purge valve (VSV for EVAP)','Intake manifold'),
        ('Front fuel pipe','Fuel delivery pipe and injectors L','Fuel delivery pipe and injectors R',
         'Intake manifold'),
        ('Starter end cover','Starter armature','Starter motor'),
        ('Power steering suction hose','Power steering reservoir','Power steering suction port union'),
        ('Power steering pressure hose','Power steering pressure port union','Steering control valve housing','Power steering tube clamp'),
        ('Power steering return hose','Steering control valve housing','Power steering tube clamp'),
        ('A/C discharge hose','A/C compressor manifold','A/C discharge tube','A/C discharge pipe clamps'),
        ('A/C suction hose','A/C compressor manifold','A/C suction tube'),
        ('Transmission oil cooler pipe, to the cooler','Transmission oil cooler tube unions','Transmission oil cooler hose, to radiator'),
        ('Transmission oil cooler pipe, from the cooler','Transmission oil cooler tube unions','Transmission oil cooler hose, return'),
        ('Exhaust front pipe L','Exhaust pipe gasket, front L','Exhaust front pipe No.2'),
        ('Exhaust front pipe R','Exhaust pipe gasket, front R','Exhaust center pipe'),
        ('Fuel return pipe clamp','Fuel return hose, to the frame'),
        ('Fuel return and EVAP hose clips','Fuel return hose, to the frame','EVAP line, canister to purge valve'),
        ('Transmission oil cooler tube clamp','Transmission oil cooler pipe, to the cooler','Transmission oil cooler pipe, from the cooler'),
        ('Exhaust manifold L','Air-fuel ratio sensor L','Exhaust pipe gasket, front L'),
        ('Exhaust manifold R','Air-fuel ratio sensor R','Exhaust pipe gasket, front R'),
        ('Drive plate and ring gear','Crankshaft','Torque converter setting bolts'),
        ('Windshield wiper motor','Dash panel (firewall)'),
        ('Transfer case (HF2A)','Transfer front extension housing'),
        ('Automatic transmission (A750F)','Cylinder block','Transmission mount','Transfer case (HF2A)'),
        ('Transmission mount','Transmission crossmember'),
        ('Engine crossmember','Frame side rail L','Frame side rail R'),
        ('V-bank cover','V-bank cover bracket No.1','V-bank cover bracket No.2',
         'V-bank cover bracket No.3','V-bank cover bracket No.4')]:
        a=group[0]
        for b in group[1:]:
            d=min(gap(a,b),gap(b,a))
            assert d<1.1,(a,b,d,'open joint')
            count+=1
    print(count,'connections and retaining clips within 1.1 mm')
    # Non-mating surfaces must stay apart. Measure both ways to include
    # small protrusions and compare actual faces rather than AABBs.
    for a,other in {
        'V-bank cover':['Hood insulator','Hood inner panel','Windshield wiper motor',
                        'Dash panel (firewall)','Oil filler cap'],
        'Dash panel (firewall)':['Intake manifold','Water bypass joint, rear',
                                 'Air switching valve L','Air switching valve R'],
        'Hood insulator':['Intake air connector','Radiator hose, upper'],
        'Engine wire':['V-bank cover','Heater hose, engine to inlet tee'],
        'Starter end cover':['Starter armature','Starter motor'],
        'Front fuel pipe':['Intake manifold'],
        'Rear heater inlet pipe':['Rear heater outlet pipe'],
        'Windshield wiper motor':['Dash panel (firewall)','Brake tube, front right','Brake tube, rear right',
                                  'A/C suction tube','A/C suction tube, rear, in the engine bay',
                                  'A/C liquid tube, rear, in the engine bay']
    }.items():
        for b in other:
            d=min(gap(a,b),gap(b,a))
            hits=len(solid(a).overlap(solid(b)))
            print('Clearance',a,'|',b,'%.2f'%d,'mm',hits,'overlaps')
            assert hits==0 and d>.01,(a,b,d,hits)
            if a=='Rear heater inlet pipe':assert d>=3.,('Heater pipe clearance',d)
    # A continuous drive spindle must pass cleanly through its seat.
    ring('Dash panel (firewall)',[576,-418,1179],[0,0,1],8.6)
    ring('Windshield wiper motor',[576,-418,1200],[0,0,1],8.)

def overlays():
    total=checked=0
    for group in ('str','fue','air','coo'):
        src=json.loads((SRC/'page'/(group+'_lines.json')).read_text('utf8'))
        for name,route in src.items():
            if name not in parts or min(route[0][0],route[-1][0])>610:continue
            pts=np.asarray(route,float)
            distances=np.array([solid(name).find_nearest(q)[3] for q in pts])
            # The throttle return continues through the steel nipple to
            # the junction on the oil cooler pipe after leaving the rubber.
            if name=='Throttle body water hose, pipe':
                neck=solid('Oil cooler pipe')
                distances[-1]=neck.find_nearest(pts[-1])[3]
                assert all(neck.find_nearest(p)[3]<5 for p in np.linspace(*pts[-2:],25))
            limit={'str':10,'fue':6.5,'air':12.5,'coo':11.5}[group]
            if name.startswith('Radiator hose,'):limit=19.5
            if name.startswith(('Heater hose,','Rear heater')):limit=8.
            if name.startswith(('Oil cooler hose,','Throttle body water hose,')):limit=7.
            assert np.max(distances)<limit,(name,np.max(distances),'route detached')
            total+=len(pts)
            checked+=1
    assert checked>=43 and total>=2880
    print('Registered overlays',checked,'sampled points',total)

if __name__=='__main__':
    overlays()
    pairs()
    mounting()
