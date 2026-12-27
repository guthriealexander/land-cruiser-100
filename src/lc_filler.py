"""US 2006 UZJ100 neck, vent pipe, filler recess and tethered cap.

Toyota NCF275U p. 76, RM0010U early EVAP layout and catalog photos
of 77210-60080, 77201-60780 and 77300-52040. The two long runs follow
the available space above the chassis. Their shapes, the panel pressing
and the cap's internal profile are illustrative, not fabrication data.
"""
import math
import numpy as np
from lc_lib import bolt, box, curve, cut, loft, mesh, part, pipe, triangulate, tube
from lc_mat import BLACK, DARK, STEEL, RESERV, mat
from lc_engine import HOSE, RUBBER, BOLT
from lc_frame import turn

G='Fuel'
COAT=mat('Filler pipe enamel',(40,42,42),.61,.39)
LIP=mat('Fuel pocket paint',(92,96,101),.65,.42)
FILL=[(3282,861,1006),(3281,831,994),(3270,799,935),(3268,794,847),
      (3274,775,785),(3270,741,737),(3236,637,722),(3180,520,720),
      (3060,397,718),(2860,323,716),(2660,318,710),(2570,333,704),
      (2494,345,664),(2450,383,590),(2412,384,528)]
VENT=[(3298,837,993),(3314,819,980),(3304,796,935),(3301,786,846),
      (3304,775,782),(3301,733,729),(3268,642,710),(3215,507,717),
      (3083,372,719),(2945,310,722),(2854,290,718),(2660,285,711),
      (2570,299,691),(2499,306,668),(2451,332,592),(2411,345,524)]
def normal(v):return np.asarray(v,float)/np.linalg.norm(v)

def liner(P,faces,g):
    """Open just the left inner panel. The outer panel already has a hem."""
    mesh('is',P,faces,DARK,g,40,'R')
    x0,_,z0=FILL[0]
    a=(P[:,0]-x0)/77
    b=(P[:,2]-z0)/68
    cut=a*a+b*b<1.0
    outer=[]
    border=set()
    for face in faces:
        if not any(cut[j] for j in face):
            outer.append(face)
            continue
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in border:border.remove((j,i))
            else:border.add((i,j))
    path=dict(border)
    ring=[min(path)]
    while len(ring)<len(border):ring.append(path[ring[-1]])
    if len(set(ring))!=len(border) or path[ring[-1]]!=ring[0]:
        raise ValueError('Check the left fuel pocket against the inner panel')
    # Interpolate the original crown where the inner sheet meets the bowl.
    def poly(u,v):return np.stack([np.ones_like(u),u,v,u*v,u*u,v*v],axis=-1)
    near=a*a+b*b<4
    coeff=np.linalg.lstsq(poly(a[near],b[near]),P[near,1],rcond=None)[0]
    def y(u,v):return poly((u-x0)/77,(v-z0)/68)@coeff
    ang=np.linspace(0,math.tau,56,endpoint=False)
    U,V=np.cos(ang),np.sin(ang)
    edge=P[ring][:,[0,2]]
    xy,triangles=triangulate([edge,np.c_[x0+77*U,z0+68*V]],10)
    used=sorted({i for face in outer for i in face})
    vertices=[P[i] for i in used]
    ids={t:i for i,t in enumerate(used)}
    outside=[tuple(ids[i] for i in face) for face in outer]
    key=lambda x,z:(round(x,2),round(z,2))
    lut={key(P[i,0],P[i,2]):ids[i] for i in ring}
    def index(x,z):
        k=key(x,z)
        if k not in lut:
            lut[k]=len(vertices)
            vertices.append((x,y(x,z),z))
        return lut[k]
    q=[index(x,z) for x,z in xy]
    ccw=sum(p[0]*r[1]-p[1]*r[0] for p,r in zip(edge,np.roll(edge,-1,0)))>0
    outside.extend(tuple(q[i] for i in (t if ccw else t[::-1])) for t in triangles)
    mesh('is',vertices,outside,DARK,g,40,'L')
    layers=[]
    for rx,rz,h in [(77,68,0),(74,65,1.2),(72,63,.4),(70,62,-4),
                    (66,59,-37),(63,56,-43),(59,53,-47),(51,49,-48)]:
        x=x0+rx*U;z=z0+rz*V
        layers.append(np.c_[x,y(x,z)+h if h>-47 else np.full_like(x,839 if h==-47 else 838),z])
    loft('inset',layers,LIP,g,caps=False,mirror='L')
    turn('gasket seat',(x0,838,z0),(0,1,0),[(-1,48),(-1,52),
         (1,52),(1,48)],DARK,44,mirror='L')

def band(p,d,r):
    turn('hose band',p,d,[(-4,r-.1),(-4,r+1.2),(4,r+1.2),(4,r-.1)],STEEL,22)
    p=np.asarray(p)+[0,-r,0]
    turn('clamp screw',p,(0,0,1),[(-4,.1),(-4,2),(3,2),(3,3.2),(6,3.2),(6,.1)],BOLT,6)
def build():
    p=np.asarray(FILL,float)
    q=np.asarray(VENT,float)
    a=p[0];d=normal(a-p[1])
    with part('Fuel filler pipe',G,'estimated',80,'clamps and supports','',
              (0,1,0),'Rear wheel and tire'):
        o=np.array([3282,838,1006])
        turn('recess seal',o,(0,1,0),[(-8,19),(-8,27),(-4,28),(-5,50),(-3,53),
            (-1.1,53),(-1.1,47.8),(1.1,47.8),(2.5,50),(5,50),(5,44),(4,43),(4,25),(7,23),(7,19)],RUBBER,48)
        cut(tube('fresh air bore',[(3246,822,1006),(3246,850,1006)],8.6,BLACK,G,24))
        turn('fresh air seal',(3246,842,1006),(0,1,0),[(-6,7.2),(-6,8.4),
             (.9,8.4),(1.2,9.1),(2.6,9.1),(2.6,7.2)],RUBBER,22)
        # The upper rigid pipe, lower coupling, small parallel breather and
        # separate filtered fresh-air hose must not merge into one line.
        tube('neck',curve(p,9)[3:-14],17.8,COAT,G,22,transport=True)
        turn('filler inlet',a,d,[(-34,16.5),(-34,17.8),(-18,17.8),(-10,21.8),
             (-2,21.8),(0,23),(2,23),(3,21),(3,17.1),(-8,17.1),(-20,16.5)],STEEL,36)
        turn('neck reinforcement',a,d,[(-17,18),(-16,22.6),(-10,23),(-9,22),(-9,18)],COAT,32)
        r=curve(p,8)
        tube('lower coupling',r[-18:],20.3,HOSE,G,18,transport=True)
        for k in range(-14,-7):
            turn('bellows',r[k],r[k+1]-r[k-1],[(-3,20),(-1.8,22.5),
                 (1.8,22.5),(3,20)],RUBBER,18)
        for k in (-16,-6):band(r[k],r[k+1]-r[k-1],20.3)
        r=curve(q,8)
        tube('vent tube',r[:-13],6.8,COAT,G,12,transport=True)
        tube('vent hose',r[-14:],8,HOSE,G,12,transport=True)
        for k in (-12,-6):band(r[k],r[k+1]-r[k-1],8)
        for i,j in ((3,3),(7,7),(10,11)):
            b=p[i];c=q[j]
            turn('retainer',b,p[i+1]-p[i-1],[(-6,17.8),(-6,19.1),(6,19.1),(6,17.8)],COAT,20)
            turn('retainer',c,q[j+1]-q[j-1],[(-6,6.9),(-6,8.3),(6,8.3),(6,6.9)],COAT,16)
            tube('bridge',[b,c],2.3,COAT,G,8,squash=(1,2.2))
        # Three supports and both coupling clamps on plate 3 of
        # RM0000018YA000X. Bolt access faces the wheel or the ground.
        for x,y,i,j in ((2670,251,2660,302),(3060,437,3060,397)):
            box('pad',(x-12,y-10,751),(x+12,y+10,754),COAT,G,1.2)
            tube('stay',[(x,y,752),(i,y,741),(i,j,734),(i,j,722)],
                 2.4,COAT,G,8,squash=(3,1),transport=True)
            bolt((x,y,751),8,'z',-1,G,BOLT)
        box('pad',(3317,890,834),(3345,893,858),COAT,G,1)
        tube('stay',[(3331,891,846),(3331,872,846),(3301,829,846),
             (3276,811,846)],2.4,COAT,G,8,squash=(1,3.6))
        bolt((3331,890,846),8,'y',-1,G,BOLT)
    with part('Fuel filler cap',G,'estimated',40,'threaded, with tether','',
              (0,1,0),'Fuel filler door'):
        turn('seal',a,d,[(2.95,17.2),(2.95,21.4),(3.2,21.7),(5,21.7),(5,17.2)],RUBBER,32)
        turn('valve insert',a,d,[(-16,9.3),(-16,15.7),(-14,16.5),(0,16.5),
             (1,15.6),(5,15.6),(5,9.3)],RESERV,28)
        for i in range(3):
            t=-13+i*4.5
            turn('cap thread',a,d,[(t,16.3),(t+1,16.75),(t+2,16.75),(t+2.6,16.3)],RESERV,26)
        turn('valve',a,d,[(-11,.1),(-11,7.4),(-8,9.4),(-5,9.4),(-5,.1)],RESERV,20)
        turn('cap',a,d,[(4,.1),(4,25),(6,28.6),(8,28.6),(8,30.5),(11,30.5),
             (11.5,29.8),(13,29.8),(14.5,31),(17,31),(18.8,28.5),(19,.1)],BLACK,38)
        x=normal(np.cross(d,[0,0,1]));z=np.cross(x,d)
        def face(u,v,h):return a+x*u+z*v+d*h
        loft('handle',[[face(u,v,h) for u,v in
              ((-w,-b),(w,-b),(w+1.5,-b+2),(w+1.5,b-2),(w,b),(-w,b),
               (-w-1.5,b-2),(-w-1.5,-b+2))] for h,w,b in
              [(18,27,5.8),(20,28,5.8),(30,27,5),(31,26,4.3)]],BLACK,G)
        pipe('cap tether',[face(-28,3,10),face(-34,2,11),face(-37,-3,12),
             face(-42,3,14),face(-46,2,13),(3226,885,1005),(3218,892,1020),
             (3210,897,1037),(3201,898,1047)],1.65,BLACK,G,9,step=3)
        turn('tether eye',(3201,898,1047),(0,1,0),[(-1,.1),(-1,4),
             (2,4),(2,2),(8,2),(8,.1)],BLACK,12)
