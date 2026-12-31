"""Check both small oil service openings in the installed model.

Blender -b out/work.blend --python-exit-code 1 -P src/tools/check_oil_access.py
Also run on raw.blend. See RM000000PXT002X, figures A115997 through
A116000E01. Rays, tool envelope and travel are modelling checks only.
"""
from functools import lru_cache
from pathlib import Path
import sys
import bpy
import numpy as np
SRC=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(SRC),str(SRC/'tools')]
from check_glove import mesh,tree
from lc_cooling import OC,OD,SHIFT
from lc_powertrain import filter_travel

FILTER='Oil filter'
PLUG='Oil pan drain plug'
SEAL='Engine oil drain plug gasket'
DOOR='Oil filter service cover'
DRAIN='Engine under cover No.3'

def check(objects):
    bounds={}
    for name,o in objects.items():
        v=np.array(o.bound_box)[:,[1,0,2]]*1000
        bounds[name]=(v.min(0),v.max(0))

    @lru_cache(None)
    def solid(name):
        return tree(*mesh(objects[name]))

    def nearby(a,b):
        return [name for name,(lo,hi) in bounds.items()
                if (lo<=b).all() and (hi>=a).all()]

    def first(eye,point,removed=()):
        lo,hi=np.minimum(eye,point),np.maximum(eye,point)
        hits=[]
        for name in nearby(lo,hi):
            if name in removed:continue
            delta=point-eye
            _,_,_,d=solid(name).ray_cast(eye,delta,np.linalg.norm(delta))
            if d is not None:hits.append((d,name))
        return min(hits)[1] if hits else None

    # In the intact truck, each panel masks its own working area. Test
    # again with just that two-fastener cover lifted away. The full
    # crossmembers, rack, hoses and both large shields stay in place.
    plug=np.mean(bounds[PLUG],axis=0)
    seat=OC+SHIFT
    center=seat+OD*48
    for eye,target,door,name in (
        ([100,6,-179],plug,DRAIN,PLUG),
        ([-508,229,128],center,DOOR,FILTER),
        ([-508,229,128],seat+OD*93,DOOR,FILTER)):
        assert first(eye,target)==door,(door,'closed')
        assert first(eye,target,(door,))==name,(door,'open')

    # Rule out a false positive through one of the small slots in the
    # No.3 beam. Allow a straight tool path around the whole drain boss.
    bottom=bounds[PLUG][0][2]
    stops=nearby([plug[0]-60,plug[1]-60,160],[plug[0]+60,plug[1]+60,bottom])
    assert 'Front suspension crossmember' in stops
    gaps={name:min(solid(name).find_nearest((plug[0],plug[1],h))[3]
                   for h in np.arange(160,bottom,1.))
          for name in stops if name not in (DRAIN,PLUG,SEAL)}
    assert min(gaps.values())>16,('Insufficient drain access',gaps)
    pickup=solid('Oil strainer')
    distance=min(pickup.find_nearest(p)[3] for p in mesh(objects[PLUG])[0])
    assert distance>10,('Strainer/drain plug gap',distance)
    print('Drain axis',np.round(plug[:2],1),'radial free space',
          round(min(gaps.values()),2),'mm, plug to pickup',round(distance,2),'mm')

    # A straight drop from the installed filter would hit the steering
    # gear. Sample withdrawal from the union, then forward through the
    # actual panel aperture. Keep the complete spin-on can, rolled base,
    # seal and stamped end in the collision test.
    points,faces=mesh(objects[FILTER])
    points-=center
    lo,hi=points.min(0),points.max(0)
    path=center+np.array(filter_travel())
    assert np.allclose(path,[center,center+OD*32,(-367,235,518),(-399,224,326),(-399,224,186)])
    neighbors=nearby(path.min(0)+lo,path.max(0)+hi)
    assert {'Engine under cover','Steering gear','Engine wire'}<=set(neighbors)
    samples=0
    for leg,(a,b) in enumerate(zip(path,path[1:])):
        for c in np.linspace(a,b,1+int(np.ceil(np.linalg.norm(b-a)/3))):
            can=tree(points+c,faces)
            samples+=1
            for name in neighbors:
                if name in (FILTER,DOOR):continue
                if leg==0 and name in ('Engine oil cooler','Oil cooler union bolt'):continue
                p,q=bounds[name]
                if (p>hi+c).any() or (q<lo+c).any():continue
                assert not can.overlap(solid(name)),(name,c,'filter travel blocked')
    assert path[-1,2]+hi[2]<bounds['Engine under cover'][0][2]
    print('Oil filter passed through service opening at',samples,
          'sampled positions with both large shields in place')

if __name__=='__main__':
    check({o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o})
