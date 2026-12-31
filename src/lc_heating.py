"""Dual heater lines for a US 2006 UZJ100.

EPC water piping: front hoses 87245A/B and 87246A/B, two 87248X
tees, 87255A to 87248Y and 87248 to 87256C below. The front heater
and the unit below the driver seat are parallel branches. Dimensions
and bends are illustrative, not templates for cutting or forming hoses.
"""
import numpy as np
from lc_lib import part, tube, box, bolt, loft
from lc_lube import hollow
from lc_frame import turn
from lc_mat import mat, STEEL, DARK, RUBBER
from lc_engine import HOSE, BOLT, EX
from lc_powertrain import ENGINE

G='Cooling'
AIR='Air conditioning'
I='Heater inlet tee'
O='Heater outlet tee'
FEED='Heater hose, engine to inlet tee'
FRONT='Heater hose, inlet tee to core'
BACK='Heater hose, core to outlet tee'
RETURN='Heater hose, outlet tee to engine'
DOWN='Rear heater hose, inlet tee to pipe'
UP='Rear heater hose, pipe to outlet tee'
PI='Rear heater inlet pipe'
PO='Rear heater outlet pipe'
CL='Rear heater pipe supports'
REAR='Rear heater hose, in'
RETOUR='Rear heater hose, out'
RESIN=mat('Heater T, black resin',(39,42,43),.12,.41)
CLIP=mat('Hose spring band',(144,151,143),.72,.38)

def unit(d):
    d=np.asarray(d,float)
    return d/np.linalg.norm(d)

# Two separate parallel galleries on the bulkhead, on the driver side
# of the intake plenum. The two small branches point down at the floor.
# Model the rear water bridge and bypass pipe in installed coordinates.
# Both tees sit on flexible branches, with the core and floor stubs fixed.
HOT=np.array([ENGINE+EX(848),40.,1009.])
COLD=np.array([ENGINE+325.,-52.,980.])
T0=np.array([462.+ENGINE*.19,163.,1059.])
T1=np.array([407.+ENGINE*.60,81.,1060.])
X0=unit([1,.18,.02])
X1=unit([1,.05,.01])
D0=unit([.02,0,-1])
D1=unit([.11,.07,-1])
CORE=[(587,184,1060),(587,135,1077)]
def heater_rim(radius):
    """Two pipe centers shared with the packing and the firewall punch."""
    a,b=np.asarray(CORE,float)[:,1:]
    length=np.linalg.norm(a-b)
    u=(a-b)/length
    v=np.array([-u[1],u[0]])
    arc=np.linspace(-np.pi/2,np.pi/2,17)
    cap=radius*(np.cos(arc)[:,None]*u+np.sin(arc)[:,None]*v)
    return np.vstack((a+cap,b-cap))

P0=np.array([510.,199.,910.])
P1=np.array([456.+ENGINE*.44,121.,912.])
P2=np.array([1442.,494.,562.])
P3=np.array([1442.,520.,562.])
END0=(1613,476,568)
END1=(1613,508,568)
OUTLETS=[[(1636,424,644),(1636,441,644),(1660,456,635),(1660,456,568),
          (1640,476,568),END0],
         [(1636,424,678),(1662,447,678),(1690,456,659),(1690,456,568),
          (1675,493,568),(1642,508,568),END1]]
GUIDES={
    FEED:[HOT,HOT+[0,0,58],HOT+[29,15,62],
          (328+ENGINE*.65,105,1072),T0-X0*56,T0-X0*15],
    FRONT:[T0+X0*15,T0+X0*51,(549,184,1060),CORE[0]],
    BACK:[CORE[1],(549,135,1077),(518+ENGINE*.24,104,1065),
          T1+X1*56,T1+X1*15],
    RETURN:[T1-X1*15,T1-X1*51,(354+ENGINE*.50,49,1057),
            (337+ENGINE*.71,2,1051),COLD+[0,6,55],COLD],
    DOWN:[T0+D0*14.25,T0+D0*55,(478+ENGINE*.15,171,985),
          (499,195,974),(510,199,956),P0],
    UP:[P1,P1+[-10,-15,40],T1+D1*53,T1+D1*14.25],
    PI:[P0,(510,199,865),(541,218,832),(559,257,789),(566,276,691),
        (569,297,621),(613,309,584),(767,312,561),(868,310,559),
        (1072,315,552),(1162,328,546),(1205,420,537),(1232,476,543),
        (1274,494,552),(1340,494,562),P2],
    # Leave the fixed firewall bend inboard of the inlet pipe. Only
    # the upper leg approaches the repositioned tee.
    PO:[P3,(1327,520,562),(1255,520,560),(1213,497,556),(1178,422,541),
        (1137,361,543),(1085,347,556),(836,340,561),(738,337,570),
        (611,340,588),(571,334,613),(555,317,715),(537,263,803),
        (492,178,858),P1+[8,12,-32],P1],
    REAR:[P2,(1514,494,562),(1547,484,566),(1578,476,568),END0],
    RETOUR:[END1,(1576,508,568),(1528,518,566),(1514,520,562),P3]}
# The pipes change direction twice behind the firewall. Share the
# seating coordinates with the angled core, independent of the matrix
# option. Both ports are on the upper header in the Toyota drawing.
HEADER=np.array([713.,-107.,1123.5])
SPREAD=unit([.197,1,0])
FRONT_TUBES=[
    [CORE[0],(624,184,1060),(624,184,1094),(624,184,1158),
     (624,137,1158),(624,44,1158),(624,-162,1155),
     HEADER-SPREAD*56+[0,0,31.5],HEADER-SPREAD*56],
    [CORE[1],(624,135,1077),(624,135,1114),(629,135,1126),
     (651,124,1137),(651,47,1141),(651,-52,1141),
     HEADER+SPREAD*56+[0,0,18],HEADER+SPREAD*56]]

def bend(p,r=26):
    p=np.asarray(p,float)
    q=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        d=min(r,.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b))
        u=b+d*unit(a-b)
        v=b+d*unit(c-b)
        q.extend(u*(1-k)**2+2*k*(1-k)*b+k*k*v for k in np.linspace(0,1,7))
    q.append(p[-1])
    return np.array(q)

def seated(name,guide):
    p=bend(guide)
    if name not in (PI,PO):
        # The rubber butts up against the stop. A fine seam keeps its
        # annular end face distinct from the metal at both ends.
        for a in (p,p[::-1]):a[0]+=.30*unit(a[1]-a[0])
    return p

PATHS={n:seated(n,p) for n,p in GUIDES.items()}

def direction(axis):
    n=unit(axis)
    up=np.array([-1.,0.,.2]) if abs(n[2])>.86 else np.array([0.,0.,1.])
    along=unit(up-n*(up@n))
    return n,along,np.cross(n,along)

def clip(a,d,r,hand=1):
    """Spring-band clip. Its tabs point out of the engine valley."""
    axis,f,g=direction(d)
    f*=hand
    a=a+axis*10.2
    turn('band',a,axis,[(-4.2,r-.12),(-4.2,r+1.14),(4.2,r+1.14),
         (4.2,r-.12),(-4.2,r-.12)],CLIP,24)
    for k in (-1,1):
        loops=[]
        for height,offset,w in ((r+.4,2.1,4.15),(r+4,2.6,4.1),(r+6.8,4,3.8)):
            loops.append([a+f*height+g*(k*offset+j)+axis*l
                       for j,l in ((.52,-w),(.52,w),(-.52,w),(-.52,-w))])
        loft('tang',loops,CLIP,G)


def tee(n,c,d,h,access):
    with part(n,G,'estimated',45,out=(-.2,0,1),move=access):
        for axis,r,e in ((d,7.65,35),(-d,7.65,35),(h,7.1,32)):
            turn('barb',c,axis,[(0,r-1.9),(0,10.5),(12,10.5),(12,11),
                 (14,11),(14,r),(e-6,r),(e-5,r+.8),(e-3,r+.8),(e,r),
                 (e,r-1.9),(0,r-1.9)],RESIN,26)
        # Molded gussets on the upper run.
        for k in (-1,1):
            v=c+k*9*d
            tube('gusset',[v,v+6*h],2.2,RESIN,G,8)
        tube('mould seam',[c-13*d-10*h,c+13*d-10*h],.65,RESIN,G,8)

def stub(a,d,r):
    turn('rolled end',a,unit(d),[(-2,r-.8),(-2,r),(11,r),(13,r+.65),
         (14,r+.65),(16,r),(16,r-.9),(-2,r-.8)],STEEL,18)

def paired_clip(x):
    tabs=[]
    for n in (PI,PO):
        p=PATHS[n]
        if n==PO:p=p[::-1]
        c=np.array([x]+[np.interp(x,p[:,0],a) for a in p.T[1:]])
        axis=unit([2]+[np.interp(x+1,p[:,0],a)-np.interp(x-1,p[:,0],a) for a in p.T[1:]])
        turn('retainer',c,axis,[(-5,8.48),(-5,10.65),(5,10.65),(5,8.48)],DARK,26)
        tabs.append(c)
    c,b=tabs
    h=591
    z=max(c[2],b[2])+10.72
    y=(c[1]+b[1])/2
    box('saddle',(x-5,c[1]-4,z-2),(x+5,b[1]+4,z+2),DARK,G,1)
    for a in tabs:
        box('bridge',(x-4,a[1]-3,a[2]+9.32),(x+4,a[1]+3,z+.25),DARK,G,.7)
    box('hanger',(x-4,y-3,z),(x+4,y+3,h-2),STEEL,G,1)
    box('foot',(x-6,y-7,h-2),(x+16,y+7,h),STEEL,G,1)
    bolt((x+9,y,h-2),6,'z',-1,G,BOLT)

def rubber(p,r):
    # A spring band seats behind each raised bead. Keep a straight bore
    # under the band, then open up the inside of the rubber locally over
    # the bead. Use the same path as the coolant animation.
    along=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    length=along[-1]
    ends=np.array([4,9,11,14,17,20,22,25])
    s=np.unique(np.r_[along,ends,length-ends])
    v=np.column_stack([np.interp(s,along,u) for u in p.T])
    t=np.minimum(s,length-s)
    width=np.interp(t,[0,9,11,20,22,25],
                    [7.96,7.96,8.76,8.76,7.96,r-3.35] if r>11 else
                    [7.5,7.5,8.24,8.24,7.5,r-3.35])
    hollow('formed hose',v,width[:,None,None],r,HOSE,G,24)

def heating():
    tee(I,T0,X0,D0,'; '.join([FEED,FRONT,DOWN]))
    tee(O,T1,X1,D1,'; '.join([BACK,RETURN,UP]))
    for n,p in PATHS.items():
        pipe=n in (PI,PO)
        r=8.1 if pipe else 10.1 if n in (REAR,RETOUR,DOWN,UP) else 11.1
        group=G if n in (FRONT,FEED,BACK,RETURN) else AIR
        move='; '.join((CL,DOWN,REAR)) if n==PI else '; '.join((CL,UP,RETOUR)) if n==PO else ''
        with part(n,group,'estimated',48,'supports' if pipe else 'two clips',
                  out=(0,0,-1 if pipe or n in (REAR,RETOUR) else 1),move=move):
            if pipe:hollow('formed line',p,r-1.2,r,STEEL,G,18)
            else:rubber(p,r)
            for end in (p,p[::-1]):
                a,b=end[:2]
                d=unit(b-a)
                if pipe:stub(a,-d,7.1)
                elif not any(np.linalg.norm(a-c)<.5 for c in CORE):
                    clip(a,d,r,-1 if n in (REAR,RETOUR) else 1)
    # Support stations and bracket forms are illustrative, see EPC
    # 875687F and 872871C. Both pipes share an accessible mounting.
    with part(CL,AIR,'estimated',75,out=(0,0,-1)):
        for x in (866,1002,1374):paired_clip(x)
    # Spring clips and rubber sleeves at the firewall. Front core metal tubing continues on the cabin side.
    with part('Heater hoses at the firewall',AIR,'estimated',48,out=(-1,0,0),
              move='; '.join((FRONT,BACK))):
        for p in CORE:
            clip(np.array(p),(-1,0,0),11.45)
    # A single two-hole packing is a separate service part on the
    # heater radiator. It remains on the unit when the hoses come off.
    # The core itself has two rigid extension pipes and packing. Both
    # rubber couplings are under the floor. See RM0000018PZ000X step 2.
    with part('Rear heater pipe grommet',AIR,'estimated',45,out=(0,0,-1),
              move='; '.join((REAR,RETOUR))):
        for x in (1660,1690):
            turn('floor sleeve',(x,456,592),(0,0,1),[(-5,7.7),(-4,15.5),(-2,15.5),
                 (-1,11),(2,11),(3,15.5),(5,15.5),(6,7.7),(-5,7.7)],RUBBER,22)
        box('sleeve bridge',(1672,447,588),(1678,465,590.5),RUBBER,G,1.25)
    with part('Rear heater radiator pipes',AIR,'estimated',45,out=(0,1,0),
              move='; '.join((REAR,RETOUR,'Rear heater unit case'))):
        for p in OUTLETS:
            hollow('formed extension',bend(p,19),6.5,7.65,STEEL,G,18)
            # Second ridge is the hose stop. The clamp sits between ridges.
            turn('hose nipple',p[-1],(-1,0,0),[(-6,7.4),(-5,8.8),(-3,8.8),
                (-1,7.6),(0,7.6),(0,7),(15,7),(16,8),(18,8),(19,7),
                (21,7),(21,6.35),(-6,6.35),(-6,7.4)],STEEL,24)
            x,y,z=p[0]
            turn('clamp',p[0],(0,1,0),[(-2,7.6),(-2,11.5),(6,11.5),
                (6,7.6),(-2,7.6)],CLIP,20)
            box('latch',(1615,y-1,z-5),(1628,y+4,z+5),STEEL,G,1.3)
            bolt((1620,y+4,z),4,'y',1,G,BOLT)
    with part('Rear heater pipe O-rings',AIR,'estimated',38,out=(0,1,0),
              move='Rear heater radiator pipes'):
        for p in OUTLETS:
            turn('seal',p[0],(0,1,0),[(-4+1.36*np.sin(a),8.6+1.36*np.cos(a))
                for a in np.linspace(0,np.pi*2,16)],RUBBER,24)

def rear_stubs(metal):
    for p in OUTLETS:
        turn('neck',p[0],(0,1,0),[(-12,7),(-12,9),(-6,9),(-5,8),(-3,8),
              (-2,9),(0,9),(0,7),(-12,7)],metal,18)

def front_tubes(metal):
    for p in FRONT_TUBES:
        hollow('heater pipe',bend(p,16),6.35,8,metal,G,18)
        # Both hose ridges are visible with the rubber elbow removed.
        turn('hose seat',p[0],(-1,0,0),[(-3,6.4),(-3,8),(-1.8,9),
             (-.65,9),(0,7.52),(15,7.52),(17,8.28),(18.7,8.28),
             (20,7.55),(20,6.4)],metal,20)
