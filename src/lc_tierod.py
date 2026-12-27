"""Rack-end and tie-rod detail for the independent-front U.S. 100.

See RM0010U 8O2 step 2, 8RX step 2 and ADP step 6. Layout and
finishes follow 45047-69115 / 45046-69205. Approximate length,
taper and threads use corresponding JIKIU ET26813 and CTR CET-141
fitment data. Clearances and wrench flats are illustrative.
"""
import math
import numpy as np
from lc_lib import box, curve, loft, tube
from lc_frame import turn
from lc_mat import RUBBER, BLACK, STEEL, SATIN, mat
from lc_mounts import trim

G='Steering'
ZINC=mat('Tie rod plated casting',(140,143,135),.64,.57)
BEARING=mat('Tie rod stud finish',(76,75,75),.59,.46)
X,Y,Z=np.eye(3)
TAU=math.tau

def wrench(name,p,d,a,b,inside,outside):
    """Hex exterior with a round threaded passage, including face bevels."""
    u=Y if abs(d[2])>.96 else np.cross(Z,d)
    u=u/np.linalg.norm(u)
    v=np.cross(d,u)
    rings=[]
    for t,r,flat in ((a,inside,False),(a,outside-1.42,True),(a+.85,outside,True),
                     (b-.85,outside,True),(b,outside-1.42,True),(b,inside,False),(a,inside,False)):
        ring=[]
        for h in np.linspace(0,TAU,36,endpoint=False):
            R=r if not flat else r*math.cos(TAU/12)/math.cos((h%(TAU/6))-TAU/12)
            ring.append(p+t*d+R*(math.cos(h)*u+math.sin(h)*v))
        rings.append(ring)
    loft(name,rings,SATIN,G,caps=False,mirror=True)

def thread(p,d,lo,hi,r,color):
    # Only exposed thread crests. The female thread is shown as a bore.
    u=Y if abs(d[2])>.96 else np.cross(Z,d)
    u=u/np.linalg.norm(u)
    v=np.cross(d,u)
    turns=(hi-lo)/1.5
    angles=np.linspace(0,TAU*turns,int(turns*18)+2)
    # Both ends use a right-hand thread. Reverse the angular parameter
    # before mirroring to preserve the handedness on the other side.
    for side,sign in (('L',1),('R',-1)):
        path=[p+d*(lo+1.5*h/TAU)+(r-.34)*(math.cos(h)*u+sign*math.sin(h)*v) for h in angles]
        tube('thread',path,.34,color,G,6,side,transport=True)

def rack_grooves(item,inner):
    # The small paired tangs face the rack. Leave room to stake the rim
    # over the flats of the inner socket. See RM0000018O7000X step 12.
    for sign in (-1,1):
        p=inner*[1,sign,1]
        for side in (-1,1):
            a,b=sorted((11.72*side,15.1*side))
            y0,y1=sorted((-17.1*sign,-13.4*sign))
            trim([item],[box('groove',p+[a,y0,-2.43],p+[b,y1,2.43],STEEL,G)])

def socket(p):
    # The pressure equalization passage runs along the threaded end.
    turn('inner shank',p,Y,[(-24.6,1.42),(-24.6,10.2),(-23.4,11.03),
         (-11.1,11.03),(-11.1,1.42)],STEEL,28,True)
    thread(p,Y,-23.2,-14.3,11.35,STEEL)
    wrench('socket flats',p,Y,-12.16,-4.28,9.5,19.42)
    case=turn('inner joint',p,Y,[(-7.3,1.42),(-7.3,15.3),(-4.3,18.2),
         (-2,19.65),(6,19.65),(12.5,17.1),(15.5,14.9),(15.5,9.4),
         (12.4,9.4),(10.3,11.94),(5.6,12.75),(1.5,12.85),(-3.8,10.4),
         (-4.4,1.42)],ZINC,32,True)
    trim(case,tube('vent',[p+X*22+Y*1.3,p+X*11+Y*1.3],1.48,BLACK,G,12,True))
    turn('ball seat',p,Y,[(-4.22,.1),(-2.68,8.7),(1.5,12.3),
         (6,12.2),(10,10.5),(12,8.9),(12,.1)],BEARING,24,True)
    # Washer is staked at two locations. It belongs to the inner joint
    # here and is replaced if the rack end is unscrewed.
    turn('claw washer',p,Y,[(-13.87,11.59),(-13.87,19.6),(-12.32,19.6),
         (-12.32,11.59)],SATIN,32,True)
    for s in (-1,1):
        a,b=sorted((11.92*s,13.19*s))
        box('claw',p+[a,-16.85,-2.15],p+[b,-13.6,2.15],SATIN,G,.16,True)
        loft('staking lip',[[p+X*i+Y*y+Z*z*s for z,y in
              ((17.4,-12.7),(17.4,-8.3),(18.5,-8.3),(19.2,-12.7))]
              for i in (-3.5,3.5)],SATIN,G,mirror=True)

def rod(inner,outer,d):
    n=np.linalg.norm(outer-inner)
    socket(inner)
    shaft=turn('rod',inner,d,[(5,.1),(12,8.4),(20,6.05),(29,6.43),(39,8.15),
         (46,11.3),(83.4,11.3),(86,9.85),(94,9.85),(96,11.3),
         (110,11.3),(140,10.9),(143.4,9.1),(n-220,9.1),(n-215,9.45),
         (n-187,9.45),(n-185,9.88),(n-121,9.88),(n-119,8.6),(n-119,.1)],STEEL,28,True)
    u=np.cross(d,Z)
    u=u/np.linalg.norm(u)
    v=np.cross(u,d)
    for sign in (-1,1):
        profile=((106,12.4),(110,9.48),(133,9.48),(137,12.4))
        tool=loft('wrench flat',[[inner+t*d+i*u+v*sign*j for t,j in profile]
                    for i in (-15,15)],STEEL,G,mirror=True)
        trim(shaft,tool)
    thread(outer,d,-214.8,-187.5,9.95,STEEL)

def boot(p,d):
    # The inboard land clamps to the gear. The far clip and tapered lip
    # move with the rod, while the thirteen convolutions take the stroke.
    origin=p-Y*p[1]
    e=np.cross(d,Z)
    e=e/np.linalg.norm(e)
    f=np.cross(e,d)
    angles=np.linspace(0,TAU,32,endpoint=False)
    outer=[]
    def section(y,r,inside,tilt=0.):
        k=np.clip((y-351)/48,0,1)
        a=origin+Y*y
        a=a+k*(p+d*((y-p[1])/d[1])-a)
        u=X+tilt*(e-X)
        v=Z+tilt*(f-Z)
        outer.append((a,u,v,r,inside))
    section(238.7,35.5,33.36)
    section(240,36.5,33.36)
    section(244,36.5,33.36)
    section(245.4,35.6,33.36)
    section(253.8,35.6,33.36)
    section(254.6,36.6,33.36)
    section(259,36.6,33.36)
    section(262,33.1,31.6)
    for i in range(1,27):
        y=262+i*5.4
        base=np.interp(y,[262,353,385,402.4],[32.5,30.5,28.4,21.4])
        r=base+(4.9 if i%2 else -1.3)
        section(y,r,r-1.35,np.clip((y-368)/42,0,1))
    section(408.3,15,13.2,1)
    for t,r,b in ((82.5,14.4,11.64),(84.3,14.4,11.64),(86.4,13.7,10.12),
                  (88.1,12.68,10.12),(92.1,12.68,10.12),(93.7,13.64,10.12),
                  (96.2,13.64,11.64),(97.3,13.1,11.64)):
        section(p[1]+d[1]*t,r,b,1)
    rings=[]
    for seq,index in ((outer,3),(outer[::-1],4)):
        for row in seq:
            a,u,v=row[:3]
            rings.append([a+row[index]*(u*math.cos(h)+v*math.sin(h))
                          for h in angles])
    loft('bellows',rings+rings[:1],RUBBER,G,caps=False,mirror=True)
    turn('clamp',origin,Y,[(246,35.68),(246,36.74),(253,36.74),(253,35.68)],STEEL,36,True)
    loft('crimp',[[origin+Y*y+X*x+Z*z for x,z in
            ((-6,36),(-5.6,41),(-4.5,42),(4.5,42),(5.6,41),(6,36),
             (4.9,36),(4.6,40.5),(4,41),(-4,41),(-4.6,40.5),(-4.9,36))]
          for y in (246.1,252.9)],STEEL,G,mirror=True)
    center=p+d*90.1
    q=[center+13.69*(e*math.sin(h)+f*math.cos(h))
          for h in np.linspace(.18,TAU-.18,36)]
    tube('clip',[center+e*4.9+f*19.4,center+e*1.1+f*15.7,
          *q,center-e*1.1+f*15.7,center-e*4.9+f*19.4],.92,SATIN,G,8,True,transport=True)

def tie(outer,d):
    # The adjuster and its lock nut are coaxial with the rack end.
    p=outer
    wrench('lock nut',p,d,-187.3,-175.08,10.17,16.8)
    u=np.cross(Z,d)
    u=u/np.linalg.norm(u)
    v=np.cross(d,u)
    rings=[]
    for t,r,f in ((-175,10.2,20),(-175,14.9,20),(-174.2,15.8,20),
            (-170,15.8,20),(-168,15.8,13.7),(-148,15.8,13.7),
            (-146,15.8,20),(-120,15.8,20),(-115,15,20),(-115,10.2,20),
            (-175,10.2,20)):
        rings.append([p+t*d+u*r*math.cos(h)+v*np.clip(r*math.sin(h),-f,f)
                for h in np.linspace(0,TAU,32,endpoint=False)])
    loft('adjuster',rings,ZINC,G,caps=False,mirror=True)
    body=curve([p-d*116.5,p-d*97,p-d*67-X*5-Z*1.8,p-d*39-X*4-Z*2,p-d*15-Z*2],5.4)
    tube('forged neck',body,np.interp(np.linspace(0,1,len(body)),
         [0,.16,.53,.8,1],[14.9,15.4,14,12,14.3]),ZINC,G,20,True,squash=(1,.91))
    turn('ball housing',p,Z,[(-16,.1),(-16,15.8),(-15,17.3),(-12,18.3),
         (-4,19.4),(7,19.4),(9,18.4),(9,13.3),(5,13.8),(1,14.6),(-4,14.2),(-9,11.5),
         (-13,5.2),(-13,.1)],ZINC,32,True)
    turn('ball cap',p,Z,[(-17.1,.1),(-17.1,13.5),(-16.2,15.35),(-16,15.35),(-16,.1)],STEEL,24,True)
    turn('dust cover',p,Z,[(8.8,13.6),(8.8,18.7),(9.6,19.28),(10.9,19.28),
         (11.3,18.7),(12.3,18.7),(12.9,19.45),(14,19.4),(16.7,18.5),
         (19.7,15.1),(20.6,13.5),(21.4,13.5),(21.65,14.7),(23.2,14.7),
         (23.2,10.42),(21,10.42),(16,15.7),(12,17.65),(11,13.6)],RUBBER,30,True)
    turn('spring band',p,Z,[(11.25,18.71),(11.4,19.42),(12.35,19.42),(12.54,18.71)],STEEL,30,True)
    turn('seal lip',p,Z,[(20.55,13.45),(20.7,14.15),(21.28,14.15),(21.45,13.45)],BLACK,28,True)
    # Match the sleeve taper on the knuckle eye. Drill the transverse
    # hole before fitting the slotted nut and the split pin.
    shape=[(14*math.sin(h),14*math.cos(h)) for h in np.linspace(-1.569,.79,12)]
    shape.extend(((11,10.02),(17,10.18),(23.4,10.18),(46,9.05),(46.1,7.82),
                  (58.15,7.82),(58.5,7.53),(67.9,7.53),(69,6.8),(69,.1)))
    stud=turn('stud',p,Z,shape,BEARING,32,True)
    trim(stud,tube('cross hole',[p-X*12+Z*60.9,p+X*12+Z*60.9],2.04,BEARING,G,20,True))
    thread(p,Z,63.36,67.85,7.99,BEARING)
    wrench('castle nut',p,Z,46.14,57.14,8.19,13.83)
    for h in np.linspace(TAU/12,TAU+TAU/12,6,endpoint=False):
        u=math.cos(h)*X+math.sin(h)*Y
        v=np.cross(Z,u)
        profile=[(8.3,-2.75),(11.85,-4.11),(11.85,4.11),(8.3,2.75)]
        loft('castellation',[[p+Z*t+x*u+s*y*v for x,y in profile]
                 for t,s in ((56.3,.97),(63.8,.97),(64.4,.85))],SATIN,G,mirror=True)
    # A doubled pin through the drilled bore, with a rolled eye and
    # two independently turned legs, clears the flats of the castle.
    profile=[(2,70.4),(11.1,70.4),(14.3,68.4),(14.4,64.3),(12.7,61.8),
             (9,61.74),(-11.9,61.74),(-13.5,62.45),(-14.7,63.55),(-17.2,63.4),
             (-18.55,62.4),(-18.9,60.9),(-18.55,59.4),(-17.2,58.4),(-14.7,58.25),
             (-13.5,59.35),(-11.9,60.06),(12.2,60.06),(14.8,58.4),(15.2,52.2)]
    tube('cotter pin',[p+X*x+Z*z for x,z in profile],.78,STEEL,G,8,True,transport=True)

