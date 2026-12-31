"""Check installed vehicle wiring on out/raw.blend or out/work.blend.

blender -b out/work.blend -t 4 --python-exit-code 1 -P src/tests/harness_fit.py

Distances below are model regression tolerances in millimetres. They do
not specify service clearances, installation positions or cable lengths.
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

SRC=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(SRC))
import lc_wiring as W
from lc_harness_pose import MIXED, distance

objects={o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}

@lru_cache(None)
def surface(name):
    o=objects[name]
    me=o.data
    p=np.empty(3*len(me.vertices),dtype=np.float32)
    me.vertices.foreach_get('co',p)
    m=np.asarray(o.matrix_world)
    p=(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])[:,[1,0,2]]*1000
    me.calc_loop_triangles()
    f=np.empty(3*len(me.loop_triangles),dtype=np.int32)
    me.loop_triangles.foreach_get('vertices',f)
    return p,BVHTree.FromPolygons(p.tolist(),f.reshape(-1,3).tolist(),all_triangles=True)

# A place marks the end of a jacket, which can be well behind the face.
# Check the real mating parts instead of just comparing connector centers.
devices={
    'BPOS':'Battery','FL19':'Fusible link block','ED1':'Connector ED2',
    'AG1':'Alternator coil','AG2':'Alternator coil','ALT':'Alternator coil',
    'STB':'Starter magnetic switch','STA':'Starter magnetic switch',
    'J6D':'Junction block No.6','JC17':'Connector J17','JC27':'Connector J27',
    'EG':'Dash panel (firewall)','THR':'Throttle body','ECT':'Engine coolant temperature sensor',
    'ckp':'Crankshaft position sensor','cmp':'Camshaft position sensor','ops':'Oil pressure sender',
    'CMC':'A/C compressor lock sensor','vsv':'Purge valve (VSV for EVAP)','acv':'ACIS VSV wire',
    'noi':'Ignition noise filter','noi5':'Ignition noise filter No.2',
    'aip':'Air injection pump','aiv':'Air injection control valve, electric',
    'aps':'Air pressure sensor (air injection)','E1P':'Transmission solenoid plug (E1)',
    'NSW':'Neutral start switch','NTP':'Input speed sensor (NT)','SPP':'Output speed sensor (SP2)',
    'SWL':'Transfer L position switch','SWN':'Transfer neutral position switch',
    'VSS':'No.1 vehicle speed sensor','LKM':'Center differential lock motor',
    'LKI':'Center differential lock indicator switch'
}
devices.update({k:'Connector '+k for k in ('EB1','EB2','EB3','EC1','EC2','EE2')})
devices.update({k:'Ground point '+k for k in ('ED','EN','EO')})
devices.update(dict.fromkeys(('EU5','EU6','EU7'),'Engine ECU'))
for i,side in enumerate((' L',' R'),1):
    devices.update({k:name+side for k,name in [
        ('o%d1'%i,'Air-fuel ratio sensor'),('o%d2'%i,'Oxygen sensor, between catalyst bricks'),
        ('k%d'%i,'Knock sensor'),('as%d'%i,'Air injection vacuum valve (VSV)'),
        ('oc'+side[-1].lower(),'Camshaft timing oil control valve'),
        ('vt'+side[-1].lower(),'VVT sensor')]})
    for j in range(i,9,2):
        devices['coil%d'%j]='Ignition coils'+side
        devices['inj%d'%j]='Fuel delivery pipe and injectors'+side

def contact(key,harness):
    part=devices[key]
    p=places[key]
    vertices,unit=surface(part)
    _,wire=surface(harness)
    # On a large flat face use its projection as well as its vertices.
    # A remote piece of the same long harness cannot satisfy the check.
    face,_,_,d=unit.find_nearest(p)
    assert d<33,(key,part,'misplaced device',d)
    nearby=vertices[np.linalg.norm(vertices-p,axis=1)<34]
    gap=min(wire.find_nearest(v)[3] for v in [face,*nearby])
    assert gap<2.6,(key,part,harness,'open connection',gap)

def length(q):
    return np.linalg.norm(q,axis=1)

places=json.loads((SRC/'page'/'places.json').read_text())
paths=W.paths()
terminations=set()
samples=0
# These free spans pass close to other components on the installed truck.
nearby={
    ('GL','ERB'):('A/C liquid tube, rear, across the dash','Dash panel (firewall)'),
    ('EG','HR0'):('A/C suction tube','Brake tube, rear right'),
    ('EBout','E1P'):('Transmission shift control rod','Oxygen sensor, between catalyst bricks L')
}
for i,(name,r,a,_,b) in enumerate(W.SEG):
    for k in (a,b):
        if k in devices:terminations.add((k,name))
    if name not in MIXED and 'ERB' not in (a,b):continue
    line=np.asarray(paths[i])
    for key,p in ((a,line[0]),(b,line[-1])):
        assert np.linalg.norm(p-places[key])<.1,(key,'misplaced trace',p,places[key])
    # Exclude the deliberate spread of single wires at a connector.
    # Every sample on a free span must have a jacket on the same PID.
    d=distance(line)
    if (a,b)==('ALF','ALT'):
        # The inside of the jacket folds through itself when the local
        # radius of its return bend is smaller than the jacket radius.
        delta=np.diff(line[d>d[-1]-65],axis=0)
        u,v=delta[:-1],delta[1:]
        assert len(u)>1 and np.all(length(u)*length(v)*length(u+v)>
            2*r*length(np.cross(u,v))),'folded alternator jacket'
    s=np.arange(32,d[-1]-32,5)
    _,wire=surface(name)
    for v in np.column_stack([np.interp(s,d,x) for x in line.T]):
        assert wire.find_nearest(v,r+.8)[0] is not None,(name,a,b,'missing jacket',v)
        for part in nearby.get((a,b),()):
            assert surface(part)[1].find_nearest(v,r)[0] is None,(name,a,b,'crosses',part,v)
        samples+=1

assert set(devices)=={k for k,_ in terminations},'Unreferenced terminal'
for key,harness in sorted(terminations):contact(key,harness)
print(len(devices),'connections,',len(terminations),'harness ends,',samples,'sweep samples verified')
