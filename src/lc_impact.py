"""U.S. 2006 front bumper hardware. RM0000018QZ000X and RM0000018QY000X.

The end plates follow the traced frame. Hole offsets and reinforcement
sections are estimates from Toyota plate 520905-A and part photographs.
Do not transfer the illustrated pattern to replacement sheet metal.
"""
import math
import numpy as np
from lc_lib import part,mesh,loft,box,tube,lathe_x,lathe_v,triangulate,fillet,bolt,smooth,cut
from lc_mat import BLACK,STEEL,DARK,SATIN,ALLOY,RUBBER,mat
from lc_shields import circle,outline
import lc_points as M

G='Bumpers'
FOAM=mat('Energy absorber foam',(205,202,188),.02,.94)
COAT=mat('Phosphate painted bar',(41,41,42),.51,.56)
END_X=-770.665
MID_Y=425.5
BOLT_Z=(486.5,548.5)
EYE_Y=(365.5,MID_Y)

def web(name,rim,holes,plane,thick,m,step=11,mirror=False):
    q,tri=triangulate([rim]+holes,step)
    n=len(q)
    boundary=set()
    for t in tri:
        for i,j in zip(t,t[1:]+t[:1]):
            if (j,i) in boundary:boundary.remove((j,i))
            else:boundary.add((i,j))
    a=plane(q,0)
    b=plane(q,thick)
    faces=[tuple(t[::-1]) for t in tri]
    faces.extend(tuple(i+n for i in t) for t in tri)
    faces.extend((i,j,j+n,i+n) for i,j in boundary)
    mesh(name,np.vstack([a,b]),faces,m,G,35,mirror=mirror,recalc=True)


def front_ends():
    """Front side rail end returns, e.g. 51143-60070 RH.
    The two welded threaded bosses and two larger, unthreaded apertures
    are distinct. Pitch is estimated, and the whole frame is lowered later.
    """
    x,y=END_X,MID_Y
    zlo,zhi=464.4,599.
    def plane(q,t):
        a=np.full(len(q),x+t)
        return np.c_[a,q[:,0],q[:,1]+M.drop(a)]
    holes=[circle(y,z,5.65,n=20) for z in BOLT_Z]+[circle(y-17,518,10),circle(y+20,518,6)]
    rim=outline([(380,zlo),(471,zlo),(471,zhi),(380,zhi)],5)
    # The side returns straddle the original side rail. Keep the opening
    # in the top and bottom of the extension visible from the wheel well.
    for z,r in [*[(a,10.3) for a in BOLT_Z],(518,12.4)]:
        cy=y if z!=518 else y-17
        for tool in tube('thread space',[(a,cy,z+M.drop(a)) for a in (x+7,x+30)],
                         r,BLACK,G,24,True):cut(tool)
    for tool in tube('service opening',[(a,y+20,518+M.drop(a)) for a in (x+7,x+24)],
                     6,BLACK,G,18,True):cut(tool)
    web('rail end face',rim,holes,plane,3.6,COAT,8,True)
    for z in BOLT_Z:
        web('weld boss',circle(y,z,9.8,n=6),[circle(y,z,5.25,n=20)],
            lambda q,t:plane(q,3.6+t),10.2,COAT,4,True)
    for y1,y2 in ((380,393.15),(462.2,471)):
        # Reinforcement folds rearward on the outside of each flange.
        a=y1 if y1>400 else y2
        d=1 if y1>400 else -1
        q=[(x+1,a+d),(x+1,(y2-1 if d>0 else y1+1)),(x+3.6,(y2-1 if d>0 else y1+1)),
           (x+7,a+d*3),(x+42,a+d*3),(x+42,a),(x+6,a),(x+3.6,a+d)]
        loft('side rail cheek',[[(u,v,z+M.drop(u)) for u,v in q]
             for z in (zlo+7,zlo+13,zhi-8)],COAT,G,mirror=True)


# Coordinates after the frame is lowered. The central pressing is boxed.
# Its shallower ends turn back underneath the fog lamp pockets.
def face(y):
    return -831+32*(y/MID_Y)**2

def back(y):
    return END_X-5*(1-smooth(0,353,np.abs(y)))

def center():
    end=468
    lo,hi=471,565
    r=outline([(-end,lo),(end,lo),(end,hi),(-end,hi)],4,7)
    holes=[circle(s*y,z,14.8,n=24) for s in (-1,1) for y in EYE_Y for z in BOLT_Z]
    holes+=[circle(s*y,z,k) for s in (-1,1) for y,z,k in [(303,488,3.5),(276,543,3.1),(335,528,2.8)]]
    holes+=[circle(0,507,3.1),circle(0,544,3.1)]
    web('front pressing',r,holes,lambda q,t:np.c_[face(q[:,0])+t,q],2.3,COAT)
    # Two threaded bosses in each end plate, behind the outer pair of
    # access ports. Toyota RM0010U shows all eight as bolts. The U.S.
    # catalog and photographed frame ends show only the outer four used.
    holes=[circle(s*MID_Y,z,5.65,n=20) for s in (-1,1) for z in BOLT_Z]
    holes+=[circle(s*y,z,k) for s in (-1,1) for y,z,k in [(365,489,7.8),(365,546,8.),(297,510,4)]]
    holes+=[circle(0,510,3.3)]
    web('rear pressing',r,holes,lambda q,t:np.c_[back(q[:,0])-t,q],3.7,COAT)
    ys=np.linspace(-end+2,end-2,85)
    for z0,z1 in [(lo,lo+2.4),(hi-2.4,hi)]:
        loft('folded edge',[[(face(y)+1,y,z0),(back(y)-1,y,z0),
              (back(y)-1,y,z1),(face(y)+1,y,z1)] for y in ys],COAT,G)
    # Pressed horizontal bead and the small rolled edges of the mouths.
    loft('rear swage',[[(back(y)-.25,y,515),(back(y)+5,y,519),
           (back(y)+5,y,525),(back(y)-.25,y,529)] for y in np.linspace(-339,339,33)],COAT,G)
    for s in (-1,1):
        for z in BOLT_Z:
            p=(END_X-3.7,s*MID_Y,z)
            bolt(p,10,'x',-1,G,SATIN,'beam bolt')
            lathe_x('shank',p,[(0,0),(4.82,0),(4.82,24),(4.,25),(0,25)],SATIN,G,16)
        x=face(end)
        box('return cap',(x+1,s*end-(2.4 if s>0 else 0),lo+2),
            (END_X-2,s*end+(2.4 if s<0 else 0),hi-2),COAT,G,.6)

def sweep_back(y):
    return np.interp(y,[464,508,580,644,700,750],[-792.8,-785,-766,-745,-720,-693])

def wing(s):
    edge=[(464,474),(519,476),(587,481),(657,491),(741,500),
          (750,501),(750,551),(712,550),(614,544),(554,542),
          (517,545),(494,552),(471,563),(464,563)]
    rim=outline(edge,4,5)
    o=[circle(509,516,16),outline([(552,500),(602,500),(602,527),(552,527)],13,4),
       outline([(621,507),(666,507),(666,524),(621,524)],8,4),circle(724,523,5)]
    web('slotted wing',rim,o,lambda q,t:np.c_[sweep_back(q[:,0])+t,s*q[:,0],q[:,1]],2.8,COAT)
    for seq,d in [(edge[:6],1),(edge[5:][::-1],-1)]:
        w=np.array(seq)
        ys=np.unique(np.r_[np.linspace(466,748,37),w[:,0]])
        zs=np.interp(ys,w[:,0],w[:,1])
        xs=sweep_back(ys)
        depth=np.interp(ys,[464,512,630,730,750],[18,35,36,27,16])
        loft('wing flange',[[(x+1,s*y,z),(x+k,s*y,z),(x+k,s*y,z+2.7*d),
              (x+1,s*y,z+2.7*d)] for x,y,z,k in zip(xs,ys,zs,depth)],COAT,G)
    x=sweep_back(750)
    y=750*s
    lo,hi=sorted((y,y-2.65*s))
    box('tip return',(x+1,lo,502),(x+16,hi,550),COAT,G,1.)


def foam():
    # Separate unpainted absorber with shallow upper steps and a relief
    # at the lower edge. Match the measured inner sweep of the cover.
    ribs=[]
    for y in np.linspace(-462,462,101):
        k=abs(y)
        x=face(y)-.055
        shift=np.interp(k,[0,70,140,210,280,350,420,455,462],
                          [0,.96,3.75,8.18,14.34,22.62,33.15,39.09,40.33])
        front=shift+.18+3.*smooth(444,462,k)
        dz=5*smooth(440,462,k)
        profile=[(x,476+dz),(x-8,476+dz),(-852+front,474+dz),(-858+front,474+dz),
                 (-862+front,476+dz),(-865.5+front,480+dz),(-873.25+front,496+dz),
                 (-879.26+front,517),(-882.28+front,535),(-884.01+front,551-dz*.2),
                 (-883.7+front,555-dz),(-880.4+front,559-dz),(-872+front,560-dz),
                 (x-6,560-dz),(x,557-dz),(x,542),(x-6,540),
                 (x-6,503),(x,501)]
        ribs.append([(a,y,b) for a,b in profile])
    loft('absorber',ribs,FOAM,G,sharp=29)
    for s in (-1,1):
        for cy,width in [(131,66),(406,36)]:
            rows=[]
            for y in np.linspace(cy-width/2,cy+width/2,8):
                x=face(y)
                t=smooth(0,6,width/2-abs(y-cy))
                rows.append([(x+a,y*s,b) for a,b in [(-20,559),(-7,559),(-3,556),(-1,565.15),
                             (12,565.15),(12,566+2*t),(-1,566+2*t),(-16,566+2*t),(-20,564+2*t)]])
            loft('absorber pad',rows,FOAM,G)


# Lower cover bolts reach the four pressed tabs under the beam. The
# vertical relationship is derived from the cover, not a drilling pattern.
LOWER=[(-707,178,-734,-788,472),(-616,681,-646,-708,496)]
UPPER=[(-772,0),(-746,-350),(-746,350)]

def pad(name,x,y,z,a,b,w,r,t,m,mirror=False):
    rim=outline([(a,-w),(b,-w),(b,w),(a,w)],3,4)
    web(name,rim,[circle(0,0,r,n=18)],
        lambda q,d:np.c_[q[:,0]+x,q[:,1]+y,np.full(len(q),z+d)],t,m,6,mirror)

def stay(s):
    for x,y,_,top,h in LOWER:
        y*=s
        pad('lower flange',x,y,418,-17,15,13,3.5,2.6,COAT)
        lathe_v('thread seat',(x,y,420.6),
            [(3.3,0),(6,0),(6,5),(5,6),(3.3,6),(3.3,0)],COAT,G,12)
        path=[(top,h),(top+7,h-4),(top+18,h-22),(x-21,424),(x-15,419)]
        rows=[]
        for u,z in path:
            rows.append([(u+a,y+b,z) for a,b in
                          [(0,-13),(2.5,-13),(2.5,13),(0,13),(-4,10),(-4,8),
                           (-1,8),(-1,-8),(-4,-8),(-4,-10)]])
        loft('lower apron attachment',rows,COAT,G,sharp=35)
        box('heel',(top-5,y-13,h-1),(top+7,y+13,h+1),COAT,G,.9)

def receivers():
    """Moulded retainer brackets below the center panel."""
    for x,y in UPPER:
        pad('receiver',x,y,789.7,-10,16,13,4.25,2.,COAT)
        anchor=-758+28*(abs(y)/433)**2+9
        loft('receiver flange',[[(a,t,z) for a,z in
             [(x+10,789.7),(anchor,789.7),(anchor,801),(anchor-2,801),
              (anchor-2,792),(x+10,791.7)]] for t in (y-10,y+10)],COAT,G)

def cover():
    with part('Front bumper cover','Front body','traced',30,
              out=(-1,0,0),move='Radiator grille'):
        light_stays()
        for x,y in UPPER:
            pad('moulded flange',x,y,792,-20,12,12.5,4.5,2.5,BLACK)
            lathe_v('cover clip',(x,y,794.5),[(.1,-11),(3,-9),(4.1,-6),
                    (3.8,-4.3),(3.8,0),(8.1,0),(8.1,1.5),(6,2.2),(5.8,2.7),
                    (4.7,3.3),(.1,3.3)],BLACK,G,20)
        for s in (-1,1):
            for x,y,edge,_,_ in LOWER:
                y*=s
                pad('lower flange',x,y,415.2,edge-x-4,18,15,3.6,2.55,BLACK)
                bolt((x,y,415.2),6,'z',-1,G,SATIN,'cover bolt')
                lathe_v('shank',(x,y,415.2),[(0,0),(2.82,0),(2.82,13),(2.3,14),(0,14)],SATIN,G,12)
            # Phillips head screws on the upper corners, accessed from below.
            x,y=-383,s*937
            lathe_v('tapping screw',(x,y,796.8),[(2.3,-4.2),(4.3,-4.2),(6,-1.4),
                  (6.7,-1.2),(6.7,0),(2.75,0),(2.75,1.7),(.1,1.9)],SATIN,G,20)
            for a,b in [(2.6,.55),(.55,2.6)]:
                box('recess',(x-a,y-b,792.43),(x+a,y+b,793.25),BLACK,G,.1)
            pad('spring retainer',x,y,797.4,-8,10,7,3.1,1.05,COAT)


def impact():
    with part('Front bumper reinforcement','Front body','estimated',26,
              out=(-1,0,0),move='Front bumper cover; Front bumper energy absorber'):
        center()
        for s in (-1,1):
            wing(s)
            stay(s)
    with part('Front bumper energy absorber','Front body','estimated',24,
              out=(-1,0,0),move='Front bumper cover'):
        foam()


class Recess:
    """Pull the fog lamp pockets straight back through the moulding.
    At this crease the bumper normal changes faster than the return depth.
    Projecting the returns along that normal would fold them over the lens.
    """
    def __init__(self,p): self.p=p
    def __call__(self,v): return self.p(v)
    def normal(self,v,flip=1):
        p=self.p(v)
        n=self.p.normal(v,flip)
        mask=(np.abs(p[:,1])>545)&(np.abs(p[:,1])<840)&(p[:,2]>548)&(p[:,2]<738)
        n[mask,2]=0
        return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-9)
    def __getattr__(self,key):return getattr(self.p,key)


BODY=mat('Fog light housing',(183,181,172),.01,.62)

def light_stays():
    # On the back of the cover. The mounting stud faces aft.
    for s in (-1,1):
        rim=outline([(576,628),(609,628),(615,634),(615,656),(609,662),(576,662)],3,5)
        web('fog light cradle',rim,[circle(604,645,3.5)],lambda q,t:
            np.c_[np.full(len(q),-770+t),s*q[:,0],q[:,1]],3,BLACK,6)
        a,b=sorted((s*576,s*581))
        box('spine',(-834,a,628),(-768,b,662),BLACK,G,1.1)
        for z in (630,658):
            loft('gusset',[[(-831,s*579,z+t),(-770,s*579,z+t),(-770,s*599,z+t),
                            (-787,s*584,z+t)] for t in (-1.3,1.3)],BLACK,G)
        # The outer tongue is trapped behind a small moulded fork.
        a,b=sorted((s*822,s*840))
        box('locator',(-716,a,636),(-710,b,654),BLACK,G,1.5)
        a,b=sorted((s*836,s*840))
        box('leg',(-742,a,636),(-714,b,654),BLACK,G,1.)
        for z in (636,651):
            a,b=sorted((s*814,s*836))
            box('finger',(-719,a,z),(-701,b,z+3),BLACK,G,.7)

def rear_socket(p):
    # 90075-65010 socket plate. Three small retaining screws, separate
    # from the service nut and the 9006 bulb. IH8MUD 898327.
    x,y,z=p
    slots=[math.radians(k) for k in (96,223,347)]
    # Three unequal entry angles for the twist-lock keys.
    bore=[]
    for t,h in [(25,13),(151,10),(274,10)]:
        for a in np.linspace(t-h,t+h,7):
            bore.append((a,18.1))
        for a in np.linspace(t+h+1,{25:140,151:263,274:371}[t],21):
            bore.append((a,14.3))
    holes=[[(y+r*math.cos(math.radians(a)),z+r*math.sin(math.radians(a))) for a,r in bore]]
    holes.extend(circle(y+21*math.cos(t),z+21*math.sin(t),1.8,n=14) for t in slots)
    web('lock ring',circle(y,z,25.1,n=48),holes,
        lambda q,t:np.c_[np.full(len(q),x-5.0+t),q],6.6,BLACK,5,True)
    lathe_x('stamped seat',p,[(14.2,-9.3),(27.4,-9.3),(28.4,-7),(27.4,-5),
            (14.2,-5),(14.2,-9.3)],SATIN,G,40,True)
    lathe_x('back flange',p,[(27.,-12),(34.,-11),(34,3.4),(33.5,4.1),
            (31.8,4.1),(31,-8),(27.,-8),(27.,-12)],BODY,G,48,True)
    for t in slots:
        yy=y+21*math.cos(t)
        zz=z+21*math.sin(t)
        lathe_x('socket retainer',(x,yy,zz),[(0,1.65),(3.2,1.65),(3.15,2.4),
                 (2.45,3.3),(.1,3.3)],STEEL,G,16,True)
        for b,c in [(1.82,.4),(.4,1.82)]:
            box('cross recess',(x+3.25,yy-b,zz-c),(x+3.38,yy+b,zz+c),BLACK,G,.05,True)

def fog_housing(p,rings):
    # Opaque backing to the bright reflector and the mounting features.
    # All spans are estimates. The single bulb centerline is the socket
    # used by the wiring index. Check vertical aim after installation.
    x,y,z=p
    shell=[]
    for i,row in enumerate(rings[:7]):
        d=row[:,1:]-np.array([y,z])
        u=d/np.linalg.norm(d,axis=1)[:,None]
        rad=np.linalg.norm(d,axis=1)
        q=np.c_[row[:,0]+2.15,row[:,1:]]
        # Leave room for the retaining collar at the neck.
        q[:,0]=np.minimum(x-10.5,q[:,0])
        if i==0:
            q=np.c_[np.full(len(row),x-11),u*29+[y,z]]
        else:
            q[:,1:]=u*np.maximum(32,rad+1.6)[:,None]+[y,z]
        shell.append(q)
    with part('Fog light','Front body','traced',25,
              out=(-1,0,0),move='Front bumper cover'):
        loft('back shell',shell,BODY,G,caps=False,mirror=True,sharp=20)
        rear_socket(p)
        # Retaining stud and a nut on the inside of each bumper return.
        q=(-770.16,604,645)
        box('moulded foot',(-797,598,634),(-770.17,611,656),BODY,G,2,True)
        loft('inner ear',[[(-795,604,w),(-773,604,w),(-773,621,w),
             (-778,631,w),(-789,627,w)] for w in (640,650)],BODY,G,mirror=True)
        lathe_x('shank',q,[(0,0),(2.83,0),(2.83,13.8),(2.2,14.5),(0,14.5)],STEEL,G,18,True)
        lathe_x('nut',q,[(3.0,3.4),(6.1,3.4),(6.1,7.8),(5.35,8.5),
                  (3.0,8.5),(3.0,3.4)],SATIN,G,6,True)
        lathe_x('flange',q,[(3.05,3.3),(7.05,3.3),(7.05,4.25),
                  (3.05,4.25),(3.05,3.3)],SATIN,G,24,True)
        box('outer root',(-728.,788.,639.),(-705.,799.,651.),BODY,G,1.,True)
        box('outer ear',(-707.,796.,640.),(-702.,828.,650.),BODY,G,1.,True)
        loft('return',[[(-715,793,w),(-705,800,w),(-705,809,w),
              (-713,801,w),(-721,796,w)] for w in (640,650)],BODY,G,mirror=True)



def plate_trim(X):
    # U.S. 520905-A shows two captive nuts on the cover. The local
    # adapter and its separate four plate slots are not Toyota hardware.
    from lc_mat import BRASS
    def corners(y,r):
        return np.array([(y-r,652),(y,652-r),(y+r,652),(y,652+r)])
    rim=outline([(-177,634),(177,634),(177,670),(-177,670)],3)
    web('Intake plinth',rim,[corners(y,11.1) for y in (-111,111)],
        lambda q,t:np.c_[X(q[:,0])+8+t,q],30,BLACK)
    for y in (-111,111):
        web('Intake threaded insert',corners(y,11),[circle(y,652,3.35)],
            lambda q,t:np.c_[np.full(len(q),-885.15+t),q],7,BRASS,4)
