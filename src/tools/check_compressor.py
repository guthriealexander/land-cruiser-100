"""Clutch faces and ten working cylinder ends in the interactive model.

All measurements here describe this model. Run against raw and fitted
geometry. The viewer motion has a separate end-to-end test in air_test.js.
"""
import bpy, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_glove import tree, mesh
import lc_compressor as ac

def sweep():
    d={o['pid'].removeprefix('NEW A/C ').removeprefix('A/C '):mesh(o)
        for o in bpy.data.objects if o.type=='MESH' and
        o.get('pid','').removeprefix('NEW ').startswith(('A/C compressor','A/C clutch'))}
    housing=tree(*d['compressor'])
    stator=tree(*d['clutch coil (stator)'])
    rotor=tree(*d['compressor pulley (rotor)'])
    v,_=d['clutch armature']
    r=np.linalg.norm((v-ac.ORIGIN)[:,1:],axis=1)
    front=v[(r<48.5)&(r>=28.95),0].max()
    v,_=d['compressor pulley (rotor)']
    r=np.linalg.norm((v-ac.ORIGIN)[:,1:],axis=1)
    rear=v[(r<48.1)&(r>=28.95),0].min()
    gap=rear-front
    print('Unpowered face clearance',round(gap,4),'mm')
    assert abs(gap-.5)<.002
    sf='compressor shaft and swash plate'
    pcs=['compressor piston '+str(i+1) for i in range(5)]
    # Sleeve and stator are axisymmetric at the running surfaces.
    hits={}
    def compare(a,x,b,y,t):
        n=len(x.overlap(y))
        if n:hits.setdefault((a,b),[]).append((t,n))
    for a in ('clutch pressure plate','clutch shims','clutch armature'):
        v,f=d[a]
        for n,g in [('snout',housing),('stator',stator),('rotor',rotor)]:
            for j in range(11 if a=='clutch armature' else 1):
                # Omit the intentional clutch contact at full travel.
                dv=np.array([j*(gap-.003)/10.,0,0])
                compare(a,tree(v+dv,f),n,g,j)
    for j in range(90):
        t=np.radians(j*4.)
        c,s=np.cos(t),np.sin(t)
        m=np.array([[1,0,0],[0,c,s],[0,-s,c]])
        v,f=d[sf]
        disk=tree((v-ac.ORIGIN)@m.T+ac.ORIGIN,f)
        compare(sf,disk,'case',housing,j)
        for k,a in enumerate(pcs):
            w=ac.TAU*k/5.
            dx=ac.THROW*(np.cos(w-t)-np.cos(w))
            v,f=d[a]
            b=tree(v+np.array([dx,0,0]),f)
            compare(a,b,'disk',disk,j)
            compare(a,b,'case',housing,j)
    print('Compressor, 90 positions, 450 piston checks, stroke',
          round(2*ac.THROW,3),'mm, conflicts',len(hits))
    for key,a in hits.items():print(key,len(a),a[0],a[-1])
    if hits:raise RuntimeError('Compressor motion needs review')
if __name__=='__main__':sweep()
