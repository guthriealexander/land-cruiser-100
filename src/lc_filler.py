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
    from lc_panels import CAB,FUEL,CAB_SIDE,s_poly
    from lc_lib import fillet
    surround(CAB,s_poly(CAB,fillet(np.array(FUEL,float),6),-4.5,CAB_SIDE),layers[0])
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


# U.S. UZJ100 fuel lid. The 77-01 catalog lists hinge spring 77366
# and lid lock 77037 (the latter changes at 09/2005). The shape of the
# return, hinge axis and latch are illustrative. All dimensions in mm.
AXIS=normal([0.,-.21,1.])
ORIGIN=np.array([3180,917.5,1009.])
PIN=ORIGIN+AXIS*((1060-ORIGIN[2])/AXIS[2])
X=np.array([1.,0.,0.])
Y=np.cross(AXIS,X)
def hinge_point(x,y,z):
    return PIN+x*X+y*Y+z*AXIS

def door_return(cab,profile):
    """Fold the door hem back into its pressing, leaving the skin intact."""
    from lc_lib import resample,ccw,offset
    from lc_mat import PAINT
    p=resample(ccw(profile),9)
    rings=[]
    for w,d in ((0,12),(1,12.35),(2.6,12.35),(4,11.95),(5.3,10.4),
                (7.4,5.6),(8.7,3.7),(10.6,2.8),(11.5,2.75)):
        q=offset(p,w) if w else p
        rings.append(cab(q)-d*cab.normal(q,1))
    loft('lid return',rings,PAINT,'Body',caps=False,sharp=38)
    # Shallow pressed face, rolled into a stiffening bead. Follow the
    # varying crown of the quarter panel, including its lower corner.
    path=offset(p,11.5)
    q,f=triangulate([path],8)
    sheet=cab(q)-2.75*cab.normal(q,1)
    mesh('lid inner',sheet,[tuple(reversed(t)) for t in f],PAINT,'Body',42)
    # Concealed swan-neck arm. The crank passes behind the painted lip
    # before swinging through the cutout. Axis matches the viewer.
    outline=[(-2,-.1),(-16,-2.35),(-17.6,-4.4),(-17.3,-8.3),(-15.3,-12),(-11.85,-15.1),
             (-6.6,-17.55),(-1,-18.7),(4,-18.35),(10,-16.65),
             (14,-14.2),(17.8,-10.8),(20.2,-7.5),(23,-1.7),(28,-.18),
             (43,-.42),(43,1.1),(28,1.3),(22.3,-.05),(19,-6.35),
             (16.5,-9.7),(13,-12.9),(9.2,-15.1),(3.5,-16.9),
             (-1,-17.05),(-6.1,-16),(-11.3,-13.6),(-14.1,-10.95),(-15.7,-7.9),(-16,-4.8),(-14.9,-3.85),(-1.25,-1.7)]
    loft('hinge leaf',[[hinge_point(x,y,z) for x,y in outline]
                      for z in (-5,5)],PAINT,'Body',sharp=35)
    turn('hinge barrel',PIN,AXIS,[(-5.2,1.24),(-5.2,2.35),(5.2,2.35),(5.2,1.24)],LIP,18)
    for x in (29,39):
        turn('spot weld',hinge_point(x,1.72-.015*x,0),-Y,
             [(-.5,.1),(-.5,2.75),(1.9,2.75),(2.2,2.3),(2.35,.7)],LIP,14)
    # Short spring clip folded around the lower margin of the leaf.
    loft('lid spring',[[hinge_point(x,y,z) for y,z in
          ((-.35,1),(-1.05,1),(-1.05,-4.65),(-2,-7.7),(-4.4,-11.7),
           (-5.75,-15.7),(-5.9,-19.7),(-5.25,-21.5),(-4.7,-21.2),
           (-5.2,-19.55),(-5.1,-15.9),(-3.8,-12),(-1.4,-8),(-.35,-5))]
          for x in (31.3,36.7)],DARK,'Body',sharp=37)
    # The stamped striker has an actual opening for the lock plunger.
    def strike(z,points):
        return [(x,y-.067*z,1008+z) for x,y in points]
    rim=[(3340,909.72),(3355,909.55),(3357,908.2),(3357,897.5),
         (3358.2,896.6),(3360,896.6),(3360,895.25),(3357,895.25),
         (3355.65,896.9),(3355.65,907.5),(3354.9,908.2),(3340,908.37)]
    for v in (-1,1):
        loft('striker', [strike(z*v,rim) for z in (4.9,10.3)],PAINT,'Body',sharp=40)
    for a in (rim[:2]+rim[-2:],rim[3:9]):
        loft('striker', [strike(z,a) for z in (-4.9,4.9)],PAINT,'Body',sharp=42)

def surround(cab,profile,throat):
    """Painted filler well, hinge pin, released lock and rubber stops."""
    from lc_lib import resample,ccw
    from lc_mat import PAINT
    p=resample(ccw(profile),9)
    rim=cab(p)-14*cab.normal(p,1)
    cen=np.array([3282.,0.,1006.])
    def angle(a):
        return np.arctan2(a[:,2]-cen[2],a[:,0]-cen[0])
    u=angle(rim)
    a=np.stack([np.interp(u,angle(throat),col,period=2*math.pi) for col in throat.T],axis=1)
    # The margin steps inward to meet the paint on the neck opening.
    # Keep a passage at the upper front edge for the moving leaf.
    def band(t,h):
        return rim*(1-t)+a*t-[0,h,0]
    rings=[rim,band(.055,1.1),band(.14,1.5),band(.4,.55),band(.79,-1.1),
           band(.95,-.62),a+[0,.4,0]]
    layers=np.array(rings).transpose(1,0,2)
    # The opening for the gooseneck has square shoulders. Clip just
    # the leading corner rather than omitting the whole radial strip.
    # Keep the outer margin continuous at the quarter panel hem.
    x,y,z=layers.transpose(2,0,1)
    y+=1.55*np.clip((x-3340)/16,0,1)*np.clip((3372-x)/8,0,1)*np.clip((37-abs(z-1009))/13,0,1)
    vertices=[];indices={};faces=[]
    def ix(p):
        k=tuple(np.round(p,4))
        if k not in indices:
            indices[k]=len(vertices)
            vertices.append(p)
        return indices[k]
    def clip(poly,j,edge):
        keep=[];omit=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            lo=a[j]<edge
            (keep if lo else omit).append(a)
            if lo!=(b[j]<edge):
                q=a+(b-a)*((edge-a[j])/(b[j]-a[j]))
                keep.append(q);omit.append(q)
        return keep,omit
    def face(poly):
        f=tuple(dict.fromkeys(ix(p) for p in poly))
        if len(f)>=3:faces.append(f)
    n,k=layers.shape[:2]
    for i in range(n):
        j=(i+1)%n
        for e in range(k-1):
            q=[layers[i,e],layers[i,e+1],layers[j,e+1],layers[j,e]]
            if min(p[0] for p in q)>3206 or min(p[2] for p in q)>1070 or max(p[2] for p in q)<1041:
                face(q)
            else:
                q,r=clip(q,0,3205.8);face(r)
                low,q=clip(q,2,1041.4);face(low)
                _,top=clip(q,2,1069.7);face(top)
    mesh('fuel recess',vertices,faces,PAINT,'Body',42,'L',recalc=True)
    # Fixed hinge cradle and captive hinge pin.
    turn('pin',PIN,AXIS,[(-9,.1),(-9,1.65),(-8.2,1.65),(-8.2,1.1),
         (8.1,1.1),(8.1,1.65),(8.9,1.65),(8.9,.1)],STEEL,16,'L')
    for sign in (-1,1):
        turn('ear',PIN,AXIS,[(sign*z,r)for z,r in ((5.5,1.22),(5.5,2.55),(8,2.55),(8,1.22))],LIP,16,'L')
        back=-20.89 if sign>0 else -22.31
        loft('cradle',[[hinge_point(x,y,z*sign) for x,y in
             ((-1,1.42),(-2,2.55),(-15,2.55),(-17,1.55),(-17,back),(-15.3,back),(-15.3,.8),(-2,.8))] for z in (5.8,7.6)],
             LIP,'Body',mirror='L',sharp=40)
    # Cable-operated pin in its released position. The lock itself
    # stays on the body as the folded striker passes beside it.
    turn('lock sleeve',(3364,895.25,1008),X,[(-1,.1),(-1,3.2),(.5,3.25),
         (3,3.38),(5,3.2),(6.5,3.3),(6.5,.1)],BLACK,20,'L')
    turn('plunger',(3364,895.8,1008),X,[(-3,.1),(-3,1.6),(-2,2.35),
         (-.8,2.35),(-.8,.1)],RESERV,16,'L')
    for z,y,back in ((950,896,-2),(1060,890,-3.95)):
        turn('lid cushion',(3360,y,z),(0,1,0),[(back,.1),(back,3.5),(0,4.5),(1.1,5.2),
             (2,4),(5.6,3.8),(6.3,3.3),(6.5,.1)],BLACK,16,'L')
