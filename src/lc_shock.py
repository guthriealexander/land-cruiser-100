"""Early U.S. 2006 UZJ100 AHC shock attachment details.

RM000001ADW000X, RM000001DT1000X (front) and RM000001AEH000X,
RM000001AEI000X, RM000001AEF000X (rear). The wheel stations and eye
centers follow lc_rig.HP. Bush sections, bolt profiles, axes, keeper
details and dimensions are illustrative, not machining specifications.
"""
import math
import numpy as np
from lc_lib import part,loft,tube,prism
from lc_mat import BLACK,DARK,STEEL,RUBBER,mat
from lc_frame import turn
from lc_mounts import trim
from lc_rig import HP,shock_axis

G='Suspension'
ZINC=mat('Shock fastener zinc',(148,150,140),.69,.43)
PLATE=mat('Shock mount coating',(53,55,51),.43,.47)
OXIDE=mat('Shock eye steel',(87,86,81),.63,.46)
BOND=mat('Shock bolt thread patch',(121,60,53),.15,.61)
Y=np.array([0.,1.,0.])
X=np.array([1.,0.,0.])

def fastener(origin,d,front):
    """The front bolt has its own nut. Rear bolt threads into the pin."""
    # d points out from the washer toward the hex face.
    p=origin+d*(36.15 if front else 21.95)
    def rev(name,profile,col=ZINC,n=26):
        turn(name,p,d,profile,col,n,True)
    side='Front' if front else 'Rear'
    with part(side+' shock lower bolt',side+' suspension','estimated',20,
              'Bolt with washer','135' if front else '98',out=d):
        r=6.95 if front else 5.96
        cap=10.97 if front else 9.8
        lip=14 if front else 12.3
        w=13.6 if front else 18.6
        h=2.5 if front else 3.3
        start=-90.9 if front else -21.6
        end=-66.6 if front else -1.75
        rev('shank',[(start,.1),(start,r-1.1),(start+1,r-.6),
             (end,r-.6),(end+.68,r),(h+.1,r),(h+.1,.1)])
        rev('captive washer',[(0,r+.25),(0,w-.55),(.35,w),(h-.48,w),
             (h,w-.5),(h,r+.25)])
        rev('flange',[(h+.08,.1),(h+.08,lip-.5),(h+.4,lip),
             (h+.98,lip),(h+1.44,lip-.5),(h+2.76,.1)])
        # Tag only the hex. Its center gives a useful wrench marker.
        rev('bolt',[(h+1.14,.1),(h+1.14,cap),(h+8.2,cap),(h+8.9,cap-.8),
             (h+8.9,.1)],ZINC,6)
        pitch=1.42 if front else 1.24
        turns=(end-start-1.4)/pitch
        t=np.linspace(0,turns*math.tau,int(turns*13)+2)
        u=np.cross(Y,d)
        q=[p+d*(start+1.3+pitch*a/math.tau)+(r-.33)*
           (u*math.cos(a)+Y*math.sin(a)) for a in t]
        tube('thread',q,.31,ZINC,G,6,True,transport=True)
        if not front:
            rev('factory coating',[(start+6.2,r-.33),(start+6.2,r+.015),
                 (start+9.3,r+.015),(start+9.3,r-.33)],BOND)
    if not front:return
    p=origin-d*36.15
    d=-d
    with part('Front shock lower nut','Front suspension','estimated',20,
              'Front shock lower bolt and nut','135',out=d):
        # Preserve six flats and a circular threaded bore. Revolving the
        # entire annular profile at six samples cuts into the shank.
        rings=[]
        for t,r,flat in ((2.45,7.18,False),(2.45,10.97,True),
                         (12.4,10.97,True),(13.3,9.6,True),
                         (13.3,7.18,False),(2.45,7.18,False)):
            q=[]
            for a in np.linspace(0,math.tau,36,endpoint=False):
                R=r if not flat else r*math.cos(math.pi/6)/math.cos((a%(math.pi/3))-math.pi/6)
                q.append(p+d*t+R*(Y*math.cos(a)+np.cross(d,Y)*math.sin(a)))
            rings.append(q)
        loft('nut',rings,ZINC,G,caps=False,mirror=True)
        rev('flange',[(0,7.18),(0,13.85),(.5,14.35),(1.26,14.35),
             (2.9,10.25),(2.9,7.18)])

def front_ears():
    # Form the pair of pivot holes before joining to the lower arm.
    p=HP['sb']
    for s in (-1,1):
        poly=np.array([(-24,-61),(24,-61),(24,2),(22,9),(15,18),
             (9,22),(-9,22),(-18,16),(-24,4)])
        tabs=prism('shock ear',poly,*sorted((30*s,36*s)),BLACK,G,1.3,True,
                   lambda y,z,x:p+np.stack([x,y,z],-1))
        trim(tabs,tube('opening',[p+X*s*28,p+X*s*38],7.45,BLACK,G,28,True))

def rear_mount(side):
    # Fixed spigot on the axle, projecting forward from the two gussets.
    o=HP['rsb']*[1,side,1]
    d=shock_axis(False)
    v=np.cross(Y,d)
    # Local coordinates along the mount, across the vehicle, and up.
    def point(t,h,b):
        return o+t*d+h*v+b*Y
    plan=np.array([(-23,23),(-23,3),(-19,-13),(-12,-20),
         (12,-20),(19,-13),(23,3),(23,23),(14,32),(-14,32)])
    plate=prism('axle stay',plan,-30,-25,PLATE,G,1.55,False,
                lambda b,h,t:o+np.outer(b,Y)+np.outer(h,v)+np.outer(t,d))
    trim([plate],[tube('opening',[o-32*d,o-23*d],12.2,PLATE,G,32)])
    for s in (-1,1):
        poly=np.array([(-26,-13),(-79,3),(-87,23),(-63,33),(-29,32),(-26,18)])
        web=prism('gusset',poly,*sorted((s*18.5,s*23)),PLATE,G,1.15,False,
                  lambda t,h,b:o+np.outer(t,d)+np.outer(h,v)+np.outer(b,Y))
        trim([web],[tube('piercing',[point(-47,13,s*16),point(-47,13,s*26)],
             8.1,BLACK,G,22)])
    turn('mount pin',o,d,[(-33,6.25),(-33,12),(-24.9,12),(-24.9,18),
         (-22,18),(-21.96,9.48),(20.3,9.48),(21.7,8.6),(21.7,6.25)],OXIDE,32)

def eye(front):
    """Bush outer shell remains in the eye, inner sleeve on the bolt or pin."""
    name='Front' if front else 'Rear'
    o=HP['sb' if front else 'rsb']
    d=shock_axis(front)
    h=24 if front else 17.6
    t=29.85 if front else 21.82
    R=21.7 if front else 19.1
    lo=7.26 if front else 9.72
    hi=10.42 if front else 11.85
    def rev(tag,profile,col):
        turn(tag,o,d,profile,col,32,True)
    rev('eye', [(-h,R+.14),(-h,R+3),(-h+1.1,R+4.3),
         (h-1.1,R+4.3),(h,R+3),(h,R+.14)],DARK)
    with part(name+' shock lower bush',name+' suspension','estimated',20,
              'Press fit in lower eye','',out=d):
        rev('outer sleeve',[(-h,R-1.2),(-h,R-.51),(-h+.5,R),
             (h-.5,R),(h,R-.51),(h,R-1.2)],OXIDE)
        rev('bonded bush',[(-t+1,hi+.02),(-t+1,hi+2.2),(-t+2.3,hi+3.4),
             (-h+1,R-1.25),(h-1,R-1.25),(t-2.3,hi+3.4),
             (t-1,hi+2.2),(t-1,hi+.02)],RUBBER)
        rev('inner sleeve',[(-t,lo),(-t,hi-.4),(-t+.5,hi),
             (t-.5,hi),(t,hi-.4),(t,lo)],STEEL)
    fastener(o,d,front)

