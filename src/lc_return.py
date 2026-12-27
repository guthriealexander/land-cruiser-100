"""2UZ-FE regulator return. U.S. plates 221766G, 771712-A.

The short rubber hose (23271F No.2) ends at the bent No.3 pipe.
23273C links the pipe to the 77255D hard line. Connector details are
estimates based on RM0000018RB000X §9 and RM0000018R8000X §2.
"""
import math
import numpy as np
from lc_lib import loft,part,pipe,tube
from lc_frame import turn
from lc_plenum import drill
from lc_mat import BLACK,STEEL,mat

HOSE='Fuel return hose, to the frame'
LINE='Fuel return tube'
CLAMP='Fuel return pipe clamp'
G='Fuel'
Z=np.array([0,0,1.])
METAL=mat('Fuel line finish',(150,154,148),.74,.3)
INS=mat('Return connector retainer',(194,188,162),0,.54)
SEAL=mat('Return connector gasket',(98,56,41),0,.63)
COVER=mat('Return clamp finish',(36,39,42),.14,.43)
NYLON=mat('Return hose nylon',(51,49,46),.07,.45)

def unit(d):
    return np.asarray(d,float)/np.linalg.norm(d)

# The upper connector has to share one axis with both pipe ends.
UPPER=unit((4,4,-3))

def split_return(q):
    """Split the shared guide above the filter-side hard line."""
    q=np.asarray(q,float)
    # Toyota shows the second coupling on the downward run near the
    # first set of frame clips. Its position on that run is estimated.
    i=next(k for k in range(1,len(q)) if q[k,2]<=720<q[k-1,2])
    a,b=q[i-1:i+1]
    joint=a+(b-a)*(720-a[2])/(b[2]-a[2])
    return np.vstack((q[:i],joint)),np.vstack((joint,q[i:]))

def male(p,d):
    # The rounded retention bead locks inside the nylon coupler. The
    # shank is hollow so the opening stays visible when disconnected.
    turn('return pipe lip',p,d,[(-15,2.75),(-15,4.07),(-10.9,4.07),
         (-9.67,4.93),(-8.32,4.93),(-7.35,4.01),(2.45,4.01),
         (3.48,5.12),(4.72,5.12),(5.56,4.01),(13.74,4.01),
         (14.2,3.85),(14.49,3.46),(14.49,2.75)],METAL,26)

def profile(p,d):
    v=unit(np.cross(Z,d))
    up=np.cross(d,v)
    return lambda t,a,b:p+d*t+v*a+up*b

def coupler(p,d):
    at=profile(p,d)
    # The rear shoulder narrows only beyond the male spigot.
    body=turn('return socket',p,d,[(-5.85,5.83),(-5.85,8.44),(-5.13,9.08),
         (-3,9.08),(-2.32,10.19),(6.85,10.19),(7.41,9.66),
         (7.41,9.18),(9.21,9.18),(9.21,9.65),(10.71,9.65),
         (13.18,8.68),(16.65,8.68),(17.12,8.19),(18.45,8.19),
         (18.45,7.55),(20.2,7.55),(20.2,8.19),(21.26,8.19),
         (22.63,6.41),(25.48,6.41),(26.16,5.83)],BLACK,28)
    turn('tail shoulder',p,d,[(15.28,3.08),(15.28,5.91),(21.38,5.91),
         (21.38,4.96),(25.52,4.96),(25.52,3.08)],BLACK,24)
    for t in (7.55,11.86):
        turn('sealing ring',p,d,[(t+1.38*math.sin(a),5.17+.84*math.cos(a))
             for a in np.linspace(0,math.tau,15)],SEAL,28)
    turn('spacer',p,d,[(9.1,4.36),(9.1,5.96),(10.5,5.96),(10.5,4.36)],INS,26)
    # Opposed pinch tabs. The male end remains visible through each
    # side window after the clamp is off.
    for h in (-1,1):
        for face in (True,False):
            def f(t,a,b):return at(t,a,h*b) if face else at(t,h*b,a)
            sz=3.56 if face else 2.26
            top=4.66 if face else 3.26
            start=-3.86 if face else -.97
            hole=loft('passage',[[f(i,a,b)for a,b in
                ((-sz,1),(sz,1),(sz,14),(-sz,14))]for i in (start,top)],BLACK,G)
            drill(hole,body)
        loft('pinch tab',[[at(i,a,h*b)for i,b in
              ((-3.65,6.23),(-2.88,5.49),(2.26,5.49),(4.31,7.67),
               (4.31,9.19),(2.78,9.19),(2.78,11.04),(-1.94,11.04),
               (-2.38,9.24),(-3.65,8.85))]for a in (-3.19,3.19)],INS,G)
        for i in (-.84,.24,1.32):
            loft('release rib',[[at(t,a,h*b)for a,b in
                 ((-2.53,10.97),(2.53,10.97),(2.53,11.39),(-2.53,11.39))]
                 for t in (i-.23,i+.23)],INS,G)

def clamp(p,d):
    at=profile(p,d)
    # U-shaped guide and two offset gripping wings. The upper clamp is
    # separately selectable. The lower guide stays on its hose.
    def bar(label,a,b,poly):
        return loft(label,[[at(i,j,k)for j,k in poly]for i in (a,b)],COVER,G)
    bar('clamp arch',-5.26,5.87,[(-12.07,-8.48),(-12.07,9.82),
        (-9.43,13.65),(9.43,13.65),(12.07,9.82),(12.07,-8.48),
        (10.58,-8.48),(10.58,9.16),(8.82,11.71),(-8.82,11.71),
        (-10.58,9.16),(-10.58,-8.48)])
    for h in (-1,1):
        bar('clamp ear',-3.06,4.34,[(h*a,b)for a,b in
             ((11.88,-4.7),(13.85,-6.06),(13.85,-9.76),
              (12.54,-10.76),(10.58,-9.92),(10.58,-7.9),(11.88,-7.9))])
        loft('clamp tongue',[[at(t,h*a,b)for t,b in
             ((1.86,13.47),(2.9,15.36),(6.34,15.36),(13.27,11.5),
              (17.56,11.5),(23.06,15.76),(26.28,15.76),(26.28,14.12),
              (23.52,14.12),(18.08,9.91),(12.93,9.91),(5.88,13.43))]
             for a in (.69,4.86)],COVER,G)

def hose(path):
    p=path[0]
    q=path[-1]
    lower=unit(path[-2]-q)
    if np.dot(unit(path[1]-p),UPPER)<.998:
        raise ValueError('Check return connector axis at the upper spigot')
    with part(CLAMP,G,'estimated',35,'hand release','',tuple(profile(p,UPPER)(0,0,1)-p)):
        clamp(p,UPPER)
    with part(HOSE,G,'estimated',60,'quick couplings','',(0,.5,1),
              move='V-bank cover; '+CLAMP):
        coupler(p,UPPER)
        coupler(q,lower)
        clamp(q,lower)
        k=next(i for i,x in enumerate(path)if np.linalg.norm(x-p)>31)
        bends=[p+21.1*UPPER,p+26.3*UPPER,*path[k:-1],q+42*lower,q+21.09*lower]
        pipe('return hose',bends,4,NYLON,G,14,step=7)

def hard_line(path,r):
    start=path[0]
    d=unit(start-path[1])
    # The tank elbow spans the last segment of the tube.
    points=[start-13*d,start-29*d,*path[1:-1]]
    pipe('return hard line',points,r,STEEL,G,12,step=8)
    male(start,d)

def barb(p,d):
    turn('barb',p,d,[(-2.8,2.56),(-2.8,4.13),(-1.75,4.85),
         (-.47,4.85),(-.47,3.71),(12,3.71),(13.45,4.1),(14.3,4.1),
         (15.74,3.68),(15.74,2.56)],STEEL,18)

def regulator(p):
    d=np.array([1.,0,0])
    tube('outlet bend',[p+[-26,0,7],p+[-20,0,7],p+[-15,0,6.6],
         p+[-12,0,5.15],p+[-9,0,1.1],p+[-6.7,0,0],p+[-2.12,0,0]],
         3.89,STEEL,G,16,transport=True)
    barb(p,d)

def short_hose(path):
    # 23271F No.2 has a simple spring band at each end. Keep those
    # separate from the U-shaped coupling clamps on 23273C.
    p,q=path[0],path[-1]
    f=unit(path[1]-p);b=unit(path[-2]-q)
    for end,axis in ((p,f),(q,b)):
        turn('hose end',end,axis,[(0,4.38),(0,5.47),(.59,5.89),
             (17.56,5.89),(19.18,5.72),(19.18,4.38)],NYLON,22)
        turn('spring band',end,axis,[(4.15,5.84),(4.15,6.41),
             (10.35,6.41),(10.35,5.84)],STEEL,22)
        at=profile(end,axis)
        for side in (-1,1):
            low=4.18 if side<0 else 7.45
            loft('spring tab',[[at(t,j*side,k)for j,k in
                 ((1.29,6.05),(3.5,8),(3.5,11.05),(2.58,11.05),
                  (2.58,8.44),(.84,6.89),(.84,5.98))]for t in (low,low+2.86)],
                  STEEL,G)
    pipe('regulator hose',[p+17.9*f,*path[1:-1],q+26*b,q+17.9*b],
         5.74,NYLON,G,16,step=4)

