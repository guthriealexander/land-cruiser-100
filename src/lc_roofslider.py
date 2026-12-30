"""U.S. 2006 Land Cruiser moonroof in the closed and indexed position.

RM000001BG5001X through BG9001X, Toyota U.S. EPC 6153 plates 2/4.
The glass thickness and component counts follow the catalog and service
drawings. Rail sections, guides, cable pitch, drain bends, clip locations
and the opening arcs are illustrative. The viewer uses one full slide cycle,
without tilt or the intermediate stop described in OM60B63U pp. 31-32.
Check actual body openings and use the service drawings for adjustment.
"""
import math
import numpy as np
from lc_lib import (part,loft,tube,lathe_v,lathe_x,bolt,mesh,box,
                    triangulate,resample)
from lc_mat import mat,BLACK,STEEL,DARK,RUBBER
from lc_roofrack import rect,level,circle

G='Cabin'
A='Roof trim'
GL='Sliding roof glass'
SEAL='Sliding roof weatherstrip'
DRIVE='Sliding roof drive gear'
CASSETTE='Sliding roof housing'
TRIM='Sliding roof side garnish'
STOP='Sliding roof panel stopper'
RAILSTOP='Sliding roof guide rail stopper'
BRACKET='Sliding roof housing bracket, '
DRAIN='Sliding roof drain hose, '
TROUGH='Sliding roof rear drip channel'
CABLE='Sliding roof drive cable'
GUIDE='Sliding roof guide block'
RACE='Sliding roof cable guide casing'
WIND='Sliding roof wind deflector'
SHADE='Sliding roof sunshade'
COAT=mat('Moonroof coated frame',(34,36,38),.42,.45,.21)
RAIL=mat('Roof track lining',(54,57,63),.47,.36)
NYLON=mat('Acetal guide',(205,200,175),.08,.44)
COVER=mat('Rail cover',(24,25,28),.09,.49)
SLEEVE=mat('Moonroof drain',(99,111,101),.06,.41)
# These two materials separate the vertical cam followers and cable
# cores from the rail shoes in the viewer. Each remains a single part.
LIFT=mat('Moonroof lift tab',(104,109,114),.81,.39)
CORE=mat('Moonroof drive strand',(60,63,68),.52,.4)
PIVOT=(2049,0,-6082)
SWEEP=2.54

def track(x,y,d=25.2):
    """Cylindrical guides crown across the vehicle, one shared slide axis."""
    r=7931-.000080*np.asarray(y)**2-d
    return PIVOT[2]+np.sqrt(r*r-(np.asarray(x)-PIVOT[0])**2)

def slide_height(x,y):
    return track(x,y,0)

def shade(pill,cloth):
    with part(SHADE,A,'estimated',25,'Slides between the guide rails',out=(1,0,0),
              move=TROUGH+'; '+STOP):
        edge=resample(rect(1567.5,0,236.8,435.8,55,12),10)
        grip=rect(1394,0,22,63,8,8)
        p,f=triangulate([edge,grip],24)
        def panel_height(q,d):
            # The front of the board is slightly higher, riding over
            # the rolled headliner and clearing the front shade shoes.
            rise=np.clip((1650-q[:,0])/105,0,1)
            return track(*q.T,d-(1.58 if d>27 else .48)*rise)
        mesh('shade',np.c_[p,panel_height(p,28.15)],[q[::-1] for q in f],cloth,G,45)
        mesh('shade back',np.c_[p,panel_height(p,26.35)],f,cloth,G,45)
        loft('edge',[np.c_[edge,panel_height(edge,d)] for d in (28.15,26.35)],
             pill,G,caps=False)
        layers=[]
        for w,b,r,t in [(26,67,11,26.8),(25,66,10,27.6),(21,62,8,28.2),
                        (19,60,7,27.2),(18,59,6,21.5),(15,56,5,18.1)]:
            a=rect(1394,0,w,b,r,8)
            layers.append(np.c_[a,track(*a.T,t+.14)])
        loft('pull',layers,pill,G,caps=False,sharp=35)
        loft('pocket',[layers[-1],layers[-1]+[0,0,1.3]],DARK,G)
        for sign in (-1,1):
            for x in (1422,1715):
                y=sign*436
                bx('shade shoe',(x,y,track(x,y,26.7 if x>1600 else 25.3)),(26,6,1.55),NYLON,.6)

def bx(n,c,d,m,r=.5,lr=False):
    a=np.asarray(c); b=np.array(d)*.5
    return box(n,a-b,a+b,m,G,r,lr)

def form(n,p,x,m,lr=False,across=False,h=level,sharp=35):
    """Loft a drain tray or rail along the roof crown."""
    v,d=np.asarray(p).T
    u,v=np.broadcast_arrays(np.asarray(x)[:,None],v)
    if across:u,v=v,u
    loft(n,np.stack([u,v,h(u,v)-d],2),m,G,sharp=sharp,mirror=lr)

def slab(n,edge,holes,m,d1,d2,lr=False,s=14,g=G):
    """Form a solid plate between two offsets from the local roof skin."""
    p,f=triangulate([edge,*holes],s)
    k=len(p); z=level(*p.T)
    side=set()
    for r in f:
        for a,b in zip(r,r[1:]+r[:1]):
            if (b,a) in side:side.remove((b,a))
            else:side.add((a,b))
    faces=list(f)+[tuple(i+k for i in r[::-1])for r in f]
    faces.extend((a,b,b+k,a+k)for a,b in sorted(side))
    mesh(n,np.vstack([np.c_[p,z-(d(p,z)if callable(d)else d)] for d in (d1,d2)]),faces,m,g,44,lr,True)

def rim(n,pr,m,g='Glass'):
    rings=[]
    for shrink,d in pr:
        a=rect(1567.5,0,232.5-shrink,440-shrink,60-shrink,21)
        # Subdivide the straight edges to follow the compound roof camber.
        q=[]
        for u,v in zip(a,np.roll(a,-1,axis=0)):
            q.extend(np.linspace(u,v,38 if np.linalg.norm(v-u)>60 else 1,endpoint=False))
        t=np.array(q)
        if n=='seal':
            t[:,0]+=np.clip((1397-t[:,0])/48,0,1)*np.clip((4-shrink)*.46,0,1.13)
        rings.append(np.c_[t,level(*t.T)-d])
    loft(n,rings,m,g,caps=False,sharp=33)

def glazing(tint):
    with part(GL,'Glass','estimated',24,'Four nuts, 4 mm tempered glass',
              out=(0,0,1),move=TRIM):
        edge=resample(rect(1567.5,0,227.5,435,55,21),8)
        slab('glass',edge,[],tint,1,5,s=24,g='Glass')
        rim('black border',[(30,5.1),(6,5.1),(6,7.35),(11,8.4),
                            (27,7.6),(30,6.7),(30,5.1)],COVER)
        rim('formed channel',[(10.8,8.1),(13.75,10),(20,9.8),(21,8.0),
                              (20.1,7.9),(19,9),(13,9.15),(11.15,7.9)],COAT)
        for sign in (-1,1):
            for x in (1432,1706):
                y=sign*414
                z=float(level(x,y))
                # Nuts below the slider tabs. The stud stays in the glass carrier.
                lathe_v('post',(x,y,z),[(.15,-7.4),(4.7,-7.4),(4.7,-9.66),
                    (2.84,-9.66),(2.84,-16.95),(2.1,-17.35),(.15,-17.35)],COAT,G,14)
                slab('flange',circle(x,y,6,24),[circle(x,y,3.1,24)],
                     STEEL,11.61,lambda p,h:h-z+12.25,s=1.8)
                bolt((x,y,z-12.25),6,'z',-1,G,STEEL,name='Nut')
    with part(SEAL,'Glass','estimated',24,'Profiled seal around the bonded glass frame',
              out=(0,0,1),move=GL):
        rim('seal',[(10,8.55),(6.6,8.15),(4.8,6.9),(4.7,2.4),(4.1,1.1),
                    (3.15,.62),(1.8,.66),(1.15,1.8),(1.12,3.8),(1.49,6.1),
                    (1.72,7.9),(4,9.55),(9.4,9.55),(10,8.55)],RUBBER)


def screw(x,y,z,sign=1,lr=True):
    lathe_v('screw',(x,y,z),[(.1,0),(3.9,0),(3.9,sign*2),
             (3.1,sign*2.7),(.1,sign*2.7)],STEEL,G,12,lr)
    for a,b in ((4.8,.9),(.9,4.8)):
        bx('cross',(x,y,z+sign*2.68),(a,b,.16),BLACK,.04,lr)

def rail():
    # Guide slots ride parallel to the shade, independently of the
    # approach angle of the windshield and outer roof pressing.
    def top(x,y):return track(x,y,0)
    x=np.linspace(1338,2207,41)
    form('shade race',[(430,21.2),(440.3,21.2),(440.3,29.8),(430,29.8),
         (430,28.65),(439.75,28.65),(439.75,22.23),(430,22.23)],
         x,RAIL,True,h=top)
    # Water channel to the outside, lift carrier in the middle.
    profile=[(440.9,22.6),(447,22.6),(447,27.5),(469,27.5),(469,7.1),
             (471,7.1),(471,25.2),(487.4,25.2),(487.4,5.8),(491,5.8),
             (491,7),(489,7),(489,27.2),(471,27.2),(471,29.3),
             (445.4,29.3),(445.4,24.1),(440.9,24.1)]
    form('guide',profile,x,COAT,True,
         h=lambda u,v:np.where(v<=469,top(u,v),level(u,v)))
    form('carrier track',[(446.9,26.8),(446.9,21.2),(450,21.2),
         (450,22.5),(448.5,22.5),(448.5,26.2),(467.4,26.2),
         (467.4,16.3),(465.5,16.3),(465.5,14.9),(469,14.9),
         (469,27.5),(447,27.5)],x,RAIL,True,h=top)
    # The channel end plates include nipples for the four hoses.
    for x,sign in ((1338,-1),(2207,1)):
        z=float(level(x,479))-17
        bx('end wall',(x+sign*.8,479.2,z+1),(1.65,19.5,22),COAT,.28,True)
        lathe_x('outlet',(x,479,z),[(5,sign*1.6),(6.3,sign*1.6),
                (6.3,sign*15),(6.6,sign*16.5),(6,sign*18),(5.2,sign*18),
                (5,sign*1.6)],RAIL,G,18,True)
    # Underslung cross brace seen behind the drip channel.
    form('cassette brace',[(1850,36.7),(1850,32.35),(1853,31.1),(1860,31.1),
         (1862,33.6),(1880,33.6),(1882,31.1),(1889,31.1),(1892,32.3),
         (1892,36.7),(1890.6,36.7),(1890.6,32.9),(1888.5,32.4),
         (1882.8,32.4),(1880.8,35.1),(1861.2,35.1),(1859.2,32.4),
         (1853.8,32.4),(1851.4,33),(1851.4,36.7)],
         np.linspace(-467,467,42),COAT,across=True)
    for x in (1856,1886):
        h=float(level(x,458))
        lathe_v('spacer',(x,458,h),[(2,-29.2),(6,-29.2),(6,-31.2),
                (2,-31.2),(2,-29.2)],RAIL,G,16,True)
        bx('rivet',(x,458,h-33.1),(7,7,1.5),STEEL,.55,True)

def header():
    form('header',[(1283,2.95),(1283,5.9),(1284.35,5.9),(1284.35,4.6),
             (1319,4.6),(1320,3.35)],
         np.linspace(-400,400,36),RAIL,across=True)
    # Fixed lower trough under the front edge of the opening.
    form('front drain',[(1328.8,10.8),(1328.8,16.1),(1334,16.1),
             (1334,13.6),(1338,13.6),(1338,12.4),(1332.9,12.4),
             (1332.9,15.2),(1329.7,15.2),(1329.7,10.8)],
         np.linspace(-404,404,43),COAT,across=True)
    # At each front corner a folded bracket joins the header and the two
    # rails under the curved cable passages. The channels turn into the
    # front sumps without crossing either drive strand.
    form('header fold',[(1317,3.5),(1328,3.5),(1330,5.6),(1330,11.7),
             (1328.7,11.7),(1328.7,6.1),(1327.6,4.7),(1317,4.7)],
             np.linspace(368,404,6),STEEL,True,across=True)
    form('spillway',[(1329,12.5),(1330,12.5),(1330,15.1),
             (1335,15.1),(1335,12.5),(1336,12.5),(1336,16.4),
             (1329,16.4)],np.linspace(403,441,8),COAT,True,across=True,
             h=lambda x,y:level(x,y)-np.clip((y-403)/31,0,1)*6.5)
    form('front gusset',[(1329,21.3),(1334,21.3),(1339,21.7),
             (1346,21.7),(1346,22.9),(1338.5,22.9),(1333.5,22.6),
             (1329,22.6)],np.linspace(433,449,4),STEEL,True,across=True)
    for x,y in ((1287,-19),(1322.72,57)):
        p=float(level(x,y))-4.4
        lathe_v('drive seat',(x,y,1788.8),[(3,0),(5.5,0),(5.5,p-1788.8),
                (3,p-1788.8),(3,0)],STEEL,G,18)
    for x in (1348,1367,1398):
        h=float(level(x,474))
        screw(x,474,h-25.1,1)
    # The housing is hung with two nuts and eight bolts. The outer
    # roof brackets remain on the body when the cassette is lowered.
    for x,y,d in ((1281,281,8.4),(1408,499,14.2),(1558,499,14.2),
                  (1849,499,14.2),(2135,499,14.2)):
        h=float(level(x,y))
        plate=rect(x,281,15,14,5,6)if y<300 else rect(x,499,14,11,4,6)
        slab('tab',plate,[circle(x,y,3.6,16)],COAT,d-1.8,d,True,7)
        if y<300:
            slab('header flange',rect(x-4,y,12,10,3),[circle(x,y,3.6,16)],
                 STEEL,1.4,d-1.85,True,6)
        bolt((x,y,h-d),6,'z',-1,G,STEEL,'Nut'if x==1849 else'Bolt',True)

def brackets():
    for name,f,b,sites in (('front',1378,1869,[1408,1558,1849]),('rear',2112,2160,[2135])):
        with part(BRACKET+name,A,'estimated',42,'Body reinforcement',
                  out=(0,0,-1),move=CASSETTE):
            # Pressed pads near the roof side. No cut through the gutter.
            form('pressing',[(511,12),(516,12),(521,4),(541,3.35),(542,.84),
                 (520,.84),(515,10.2),(511,10.2)],
                 np.linspace(f,b,14),STEEL,True)
            for x in sites:
                y=499
                slab('pad',rect(x,507,15,14,4),[circle(x,y,3.35,16)],
                     STEEL,10.2,12.2,True,6)
                z=float(level(x,y))
                lathe_v('thread',(x,y,z),[(2.6,-10),(5.9,-10),
                     (5.9,-4.25),(2.6,-4.25),(2.6,-10)],RAIL,G,14,True)
                if x==1849:
                    lathe_v('pin',(x,y,z),[(.2,-6),(2.5,-6),(2.5,-14.1),
                       (.2,-14.1)],STEEL,G,12,True)


def sliders():
    with part(TRIM,A,'estimated',27,'Two claws',out=(0,-.4,-1),move='Roof headlining'):
        # Recessed covers over the four glass retaining nuts.
        form('garnish',[(403,10),(405,10),(405,17.7),(421,17.7),
                 (421,16.8),(423,16.8),(423,18.5),(403,18.5)],
             np.linspace(1406,1732,24),COVER,True)
        for x in (1432,1706):
            z=float(level(x,422))
            bx('claw',(x,422,z-16.3),(7,1.6,3),COVER,.22,True)
            bx('hook',(x,422.6,z-15),(7,3,1.3),COVER,.25,True)
    with part(TROUGH,A,'estimated',28,'Two end hooks behind the sliding glass',
              out=(0,0,1),move=CASSETTE):
        form('rear trough',[(1786,16.8),(1786,19.5),(1818,19.5),
             (1818,7.4),(1816.4,7.4),(1816.4,18.1),(1787.5,18.1),
             (1787.5,16.8)],np.linspace(-444.9,444.9,48),COAT,across=True)
        for x in (1789,1813):
            z=float(level(x,457))
            bx('shoe',(x,457,z-20),(9,12,4.2),NYLON,.72)
            bx('shoe',(x,-457,z-20),(9,12,4.2),NYLON,.72)
        for s in (-1,1):
            form('channel arm',[(442*s,18.3),(442*s,19.5),(445*s,19.5),
                    (445*s,14.3),(454*s,14.3),(454*s,18.4),(455.4*s,18.4),
                    (455.4*s,13),(443.8*s,13),(443.8*s,18.3)],
                    np.linspace(1733,1817,9),RAIL,h=slide_height)
    with part(STOP,A,'estimated',25,'One retaining screw on each side',
              out=(0,0,1),move=TROUGH):
        h=float(level(2172,457))
        bx('shade stop',(2172,443,h-10.6),(15,38,3.3),COVER,.8,True)
        bx('socket',(2172,457,h-17.3),(9,9,11.8),COVER,.7,True)
        z=track(2172,427,27.1)
        bx('arm',(2172,426,(z+h-10.6)*.5),(8,3.5,h-10.6-z),COVER,.65,True)
        bx('bumper',(2172,431,z),(8,10,3.3),RUBBER,.69,True)
        screw(2172,457,h-8.95)
    with part(RAILSTOP,A,'estimated',22,'Guide rail stop and screw',
              out=(0,0,1),move=SHADE):
        x=2195
        z=float(level(x,457))
        bx('guide rail stop',(x,457,z-19.5),(12,10.5,10.4),NYLON,.9,True)
        # Seat the moulded stop on the curved bottom of the carrier
        # track. The tapped shoulder above follows the outer roof.
        sole=rect(x,457,5.15,4.38,.83)
        pad=rect(x,457,4.82,4.05,.55)
        loft('rail stop foot',[np.c_[pad,track(*pad.T,26.16)],
             np.c_[sole,track(*sole.T,25.77)],
             np.c_[sole,np.full(len(sole),z-24.46)]],NYLON,G,mirror=True)
        bx('latch shoulder',(x,457,z-13.1),(14,12,2.5),RAIL,.5,True)
        screw(x,457,z-11.85)
    with part(GUIDE,A,'estimated',27,'Two screws',out=(0,0,1),move=WIND):
        x,y=1379,458
        form('guide block',[(451,17.15),(465,17.15),(465,23.3),
                 (463.8,24.35),(452.2,24.35),(451,23.3)],
                 np.linspace(x-16,x+16,5),NYLON,True)
        for i in (-9,9):
            screw(x+i,y,float(level(x+i,y))-17.2)
        # The casing finishes on opposite sides of the curved header.
        # The exposed strand runs in a shallow cradle after the casing.
        for side,x0 in (('L',1386),('R',1404)):
            form('cradle',[(453.4,17.5),(453.4,10.4),(454.5,10.4),
                 (455.5,12),(457.25,12.5),(459,12),(460,10.4),
                 (461.1,10.4),(461.1,17.5)],np.linspace(x0-3,x0+4,4),NYLON,side)
            if side=='R':
                bx('bridge',(x0-6,457.25,float(level(x0-6,457.25))-18),
                   (19,7,2.4),NYLON,.3,side)
        bx('heel',(x+18,y,float(level(x+18,y))-21),(7,5.8,7),NYLON,.85,True)
    with part(WIND,A,'estimated',26,'Two pivot screws',out=(0,0,1),move=CABLE):
        # Deflector lies under the glass in the closed reference pose.
        form('folded deflector',[(1343,14.5),(1346,14.1),(1355,14.3),
             (1358,15.8),(1357,16.8),(1354,15.5),(1347,15.5),
             (1343.5,16.0)],np.linspace(-396,396,46),COAT,across=True)
        for side in (-1,1):
            arm=np.array([[1353,393],[1365,409],[1377,418],[1389,426],
                          [1398,434],[1400,438],[1401.25,440]],float)
            arm[:,1]*=side
            profile=np.array([(-3.7,-.7),(3.7,-.7),(3.7,.7),(-3.7,.7)])
            offset=np.array([0,.8,1.25,1.2,.55,.02,0])
            p=np.concatenate([np.c_[arm+u,level(*(arm+u).T)-15.6+t-offset][None]
                     for u,t in zip(profile[:,0,None]*[0,1],profile[:,1])],axis=0)
            loft('folded link',np.swapaxes(p,0,1),COAT,G)
            # Bushes rotate about the transverse pin. The vertical
            # screws and hinge brackets stay on the stationary rails.
            center=np.array([1403,442*side,1794.1])
            ring('deflector bearing',center,np.array([0,side,0]),
                 [(1.3,-2.35),(2.7,-2.35),(2.7,2.9),(1.3,2.9),(1.3,-2.35)],
                 RAIL,False)

def deflector_mounts():
    for side in (-1,1):
        x,y,z=1403,442*side,1794.1
        center=np.array([x,y,z])
        ring('pivot pin',center,np.array([0,side,0]),
             [(.1,-2.6),(1.1,-2.6),(1.1,4.8),(.1,4.8),(.1,-2.6)],
             STEEL,False)
        bx('deflector hinge',(1405,445.95*side,z-2.6),(9.5,1.4,9.0),RAIL,.46)
        bx('mounting foot',(1408,444.1*side,z-7.6),(12,5.2,2.0),RAIL,.45)
        bx('boss',(1410,444.1*side,z-3.4),(5,5.2,7),COAT,.8)
        screw(1410,444.1*side,z,1,False)

def trolley(which):
    for x in (1432,1706):
        # Retaining tab and vertical adjustment screw. The
        # nuts are on the glass, the tabs on the cable lift mechanism.
        # The formed lip leaves clearance below the roof opening fold.
        slab('retainer',rect(x,420,18,12,3),[circle(x,414,3.4,16)],
             LIFT,10.35,11.38,which,5)
        form('link',[(426,11.2),(426,12.8),(452,12.8),(452,11.7),
             (427.5,11.7),(427.5,11.2)],np.linspace(x-14,x+14,5),LIFT,which)
        form('vertical tab',[(444,12.3),(444,14.1),(445,14.1),(445,12.3),
             (451,12.3),(451,17.95),(452.4,17.95),(452.4,12.1),(444,12.1)],
             np.linspace(x-15,x+15,5),LIFT,which)
        z=float(track(x,441,0))
        # The outboard shoe runs on the track. The inboard tab follows
        # the short settling stroke of the glass.
        bolt((x,445,z-16.0),3.0,'y',-1,G,STEEL,'Screw',which)
        form('carrier base',[(451,17),(464,17),(464,24.4),(451,24.4)],
             np.linspace(x-17,x+17,4),NYLON,which,h=slide_height)
    form('lift bar',[(451,20),(462,20),(462,17),(463.5,17),(463.5,21.8),
             (451,21.8)],np.linspace(1430,1744,20),RAIL,which,h=slide_height)
    for x in (1482,1671):
        z=float(track(x,457.5,21.5))
        bx('slider',(x,457.5,z),(20,14.4,6),NYLON,.82,which)
    for x in (1460,1491,1659,1730):
        y=457
        z=float(track(x,y,19.8))
        lathe_v('rivet',(x,y,z),[(.15,0),(3,0),(3,1),(2,1.5),
                (.15,1.5)],STEEL,G,12,which)


def feed(s):
    # The opposed cables pass the drive pinion on opposite sides.
    # The free ends return across the header inside protective sleeves.
    x=1307-6.7*s
    y0=406 if s>0 else 402
    y1=457.25
    a=np.linspace(0,math.pi/2,16)
    r=y1-y0
    guides=[(x,-s*394),(x,-s*362),(x,-s*318),(x,-s*240),
            (x,-s*152),(x,-s*80),(x,-26),(x,-7),(x,13),(x,20),(x,27),
            (x,s*52),(x,s*122),(x,s*217),(x,s*320),(x,s*361)]
    # Keep uniform arc direction even though the two ends travel oppositely.
    guides=sorted(set(guides),key=lambda p:p[1]*s)
    guides.extend([(x+r*(1-np.cos(t)),s*(y0+r*np.sin(t))) for t in a])
    guides.extend([(x+r+k,y1*s) for k in (10,18,27,35,46,56,66,77,91,106)])
    xy=np.array(guides)
    z=level(*xy.T)
    # At the center the pinion axis is plumb. The rest of each guide
    # follows the camber rather than running through the outer roof.
    dz=np.clip((xy[:,0]-x)/r,0,1)
    z-=np.interp(s,[-1,1],[13.9,10.9])*(1-dz)+9.7*dz
    z+=2*np.sin(np.pi*dz)
    w=np.maximum(0,1-np.abs(xy[:,1]-20)/55)
    z=z*(1-w)+1791.5*w
    return np.c_[xy,z]

def shells(q,s):
    # A separate casing envelops the moving strand. Two openings expose
    # the strands where they meet the drive gear.
    w=np.gradient(q,axis=0)
    u=np.stack([-w[:,1],w[:,0],np.zeros(len(w))],axis=1)
    u/=np.linalg.norm(u,axis=1)[:,None]
    v=np.cross(w,u);v/=np.linalg.norm(v,axis=1)[:,None]
    def sheath(n,r1,r2,start,stop,m):
        a=np.linspace(0,2*np.pi,14,endpoint=False)
        dr=u[:,None,:]*np.cos(a)[None,:,None]+v[:,None,:]*np.sin(a)[None,:,None]
        outer=(q[:,None,:]+dr*r2)[start:stop]
        inner=(q[:,None,:]+dr*r1)[start:stop]
        loft(n,np.concatenate([outer,inner[::-1],outer[:1]]),m,G,caps=False)
    # The slot length is keyed to the central guide, independent of side.
    middle=np.argmin(np.abs(q[:,1]-20))
    sheath('outer casing',2.07,3.02,0,middle,STEEL)
    stop=len(q)-8
    sheath('inner casing',2.07,3.02,middle+1,stop,STEEL)
    sheath('tube cuff',2.08,3.52,1,3,NYLON)
    sheath('guide ring',2.07,3.83,stop-1,stop+1,NYLON)

def cables():
    with part(RACE,A,'estimated',32,'Paired guides at the drive gear',
              out=(0,0,-1),move=GUIDE):
        for s in (-1,1):shells(feed(s),s)
        bx('pinion cover',(1307,20,1795.6),(23,47,1.05),STEEL,.6)
        for y in (6,34):
            bx('strap',(1307,y,1794.4),(22,4,1.8),RAIL,.4)
    with part(CABLE,A,'estimated',24,'Traveling lift and drive strand',
              out=(1,0,0),move=RAILSTOP):
        for s,side in ((1,'L'),(-1,'R')):
            q=feed(s)
            if s<0:q[:,1]*=-1
            trolley(side)
            tube('cable core',q,1.66,CORE,G,12,side,transport=True)
            # Exposed turns next to each carrier ferrule. The modeled
            # core pays out as the carriage travels along its rail.
            tail=q[-8:]
            t=np.linspace(1409.5,tail[-1,0],200)
            a=(t-tail[0,0])*2*np.pi/3.9
            u=np.c_[t,tail[0,1]+1.85*np.sin(a),
                    np.interp(t,*tail[:,[0,2]].T)+1.85*np.cos(a)]
            tube('drive winding',u,.43,STEEL,G,6,side,transport=True)
            x,y,z=q[-1]
            lathe_x('swage',(x,y,z),[(1.58,-5),(3,-5),(3,2),(2.4,4),
                     (1.58,4),(1.58,-5)],STEEL,G,14,side)
            bx('carrier spur',(x,y,z-6),(12,7,12),RAIL,.65,side)

def hardware():
    import bpy
    with part(CASSETTE,A,'estimated',35,'8 bolts and 2 nuts for complete housing',
              out=(0,0,-1),move='Roof headlining; '+GL+'; '+DRIVE+'; Rear cooler air duct'):
        rail()
        header()
        deflector_mounts()
    # Mirrored geometry still belongs to one removable cassette.
    for o in bpy.data.objects:
        if o.get('pid')in (CASSETTE+' L',CASSETTE+' R'):o['pid']=CASSETTE
    brackets()
    sliders()
    cables()
    drains()

# Hose center lines are shown behind the trim. RH paths use positive
# ordinates here and are mirrored during mesh generation.
DRAINS={
    "FL": [
        (1336.2,479,1777.58),(1324.2,479,1777.6),(1314.2,479,1777.6),
        (1305,481.2,1776.4),(1296.6,485.4,1774.3),(1289.1,491.1,1771.5),
        (1282.5,498.2,1768.2),(1276.7,506.2,1764.5),(1266.9,523.9,1756.7),
        (1249.9,560.8,1740.4),(1241.5,578.6,1731.2),(1237.3,587,1726),
        (1229.1,602.8,1714.3),(1221.1,616.5,1700.5),(1216.9,622.5,1693),
        (1212.3,627.9,1685.3),(1207.2,632.4,1677.5),(1201.4,636,1669.9),
        (1187.6,641.7,1655),(1172,646.6,1641.1),(1147.2,653.2,1621.3),
        (1121.8,659.1,1601.8),(1087.8,666,1575.6),(1054.2,672.3,1548.8),
        (938.6,692.9,1452.2),(889.9,702.6,1410),(817.5,719,1346.4),
        (785.8,725.9,1317.6),(762.4,730.2,1295.4),(739.3,733.7,1272.7),
        (716.6,736.7,1249.7),(695,740.4,1226.1),(682.1,744.5,1209.8),
        (676.5,747.4,1201.5),(671.5,750.8,1192.9),(663.5,758.8,1175.3),
        (657.7,766.9,1156.9),(655.4,770.6,1147.3),(652,776.5,1127.4),
        (650.1,780.5,1106.7),(648.8,783.6,1074.7),(647.9,784.6,1042.4),
        (647.4,784.7,1031.6),(647,784.7,1020.9),(646,784.3,999.4),
        (645.6,783.3,978),(647,781.8,957),(648.7,780.9,946.9),
        (651.5,780.1,937),(655.3,779.5,927.4),(659.8,779.1,918.1),
        (669.7,779.4,899.9),(678.8,781.7,881.6),(682.4,783.2,872.3),
        (685.3,784.5,862.7),(687.3,785.6,852.9),(688.4,786.2,843),
        (688.6,786.3,833.1),(688,785.7,823.3),(686.5,784.6,813.6),
        (681.4,781.5,795.2),(674.7,778.5,778),(671.5,777.5,769.4),
        (669,776.7,760.5),(667.5,776.3,751.4),(667.3,776.1,742.3),
        (668.4,776.1,733.1),(670.8,776.4,724.1),(674.1,777,715.2),
        (682.3,779.3,697.8),(690.4,783.1,679.9),(696.6,787.3,661.1),
        (700.4,791.2,641.3),(701.5,792.8,631.1),(702.2,794.3,620.8),
        (702.7,795.7,610.4),(703,797,600)],
    "FR": [
        (1336.2,479,1777.58),(1324.2,479,1777.6),(1314.2,479,1777.6),
        (1305,481.3,1776.4),(1296.8,485.6,1774.2),(1289.6,491.5,1771.3),
        (1283.3,498.8,1767.8),(1278,507,1763.9),(1269.4,525.1,1755.8),
        (1258.5,553.8,1743.2),(1250.9,572.5,1734.3),(1242.4,590.2,1724.5),
        (1237.8,598.5,1719.2),(1233,606.2,1713.3),(1228,613.2,1706.8),
        (1222.7,619.5,1699.8),(1217.2,625.1,1692.5),(1211.3,630.1,1684.9),
        (1204.9,634.5,1677.3),(1198,638.3,1669.8),(1190.8,641.5,1662.5),
        (1175.2,646.6,1648.1),(1150.7,652.7,1627.3),(1050.7,675.7,1546.2),
        (950.8,695,1464.8),(910,703.8,1430.1),(886.3,709.4,1408.5),
        (847.6,719,1371.5),(808.7,727.5,1334.7),(777,733,1305.6),
        (729.1,740,1262),(706.4,744.3,1239.3),(692.7,748.3,1223.4),
        (681,753.5,1206.5),(676.1,756.6,1197.6),(672,759.9,1188.5),
        (668.5,763.3,1179),(663.7,769.9,1159.5),(661.1,775.3,1139.1),
        (660.1,779,1118),(660,781.2,1096.6),(660.1,781.9,1085.8),
        (660.2,782.2,1075),(660.5,782.2,1009.9),(659.6,782.9,977.3),
        (658.2,785.2,944.9),(657.6,791,891),(656.2,791.1,869.5),
        (652.5,789.4,826.7),(651.5,788.4,805.3),(651.8,787.2,784),
        (652.5,786.5,773.4),(653.8,785.8,763),(655.7,784.9,752.7),
        (661.5,782.7,732.7),(665.4,781.6,723.1),(674.4,779.8,704.2),
        (683.5,779.8,685.4),(687.5,780.8,675.9),(693.8,783.9,656),
        (698,787.3,635.5),(700.8,790.5,614.5),(702,792,604)],
    "RL": [
        (2208.75,479,1813.73),(2220.8,479,1813.7),(2230.8,479,1813.7),
        (2240.6,480.6,1813.6),(2250.3,483.6,1813.5),(2259.8,487.7,1813.4),
        (2278.2,498.6,1813.2),(2304.3,518.1,1812.8),(2321,532.2,1812.5),
        (2337,546.8,1811.9),(2359.8,569.7,1809.7),(2374.1,585.1,1806.7),
        (2381.2,592.7,1804.5),(2388.5,599.8,1801.7),(2395.9,606.3,1798.2),
        (2403.7,612,1794.1),(2411.7,617,1789.5),(2420,621.4,1784.7),
        (2428.6,625.3,1779.7),(2446.4,632.1,1769.9),(2465,638.9,1761.3),
        (2474.6,642.3,1757.5),(2494.2,649,1751),(2514.4,655.3,1745.8),
        (2545.2,664.1,1738.8),(2565.1,670,1733),(2574.3,673.2,1729),
        (2582.6,676.6,1724),(2589.7,680.4,1717.6),(2595.8,684.5,1710.2),
        (2601.1,688.7,1702),(2605.7,693.1,1693.3),(2613.2,701.7,1674.9),
        (2616.2,705.8,1665.3),(2621,713.4,1645.4),(2622.9,716.9,1635.3),
        (2625.6,723.2,1614.6),(2627,728.9,1593.7),(2627.7,736.8,1561.9),
        (2627.2,751.2,1498.2),(2627.2,764.7,1434.4),(2628.1,771.6,1402.5),
        (2630.2,778.9,1370.9),(2631.2,781.4,1360.4),(2632.4,783.9,1349.9),
        (2640.4,796.7,1297.9),(2650.8,808.6,1246.3),(2660.2,818.9,1205.7),
        (2673,833.7,1156.7),(2677.5,838.5,1137.2),(2679,840,1127.3),
        (2680,840.9,1117.2),(2680.1,841.3,1106.9),(2678.3,840.8,1086),
        (2675.3,839,1065),(2673.7,837.9,1054.5),(2672.4,836.5,1044),
        (2671,833.6,1023),(2671.3,832,1012.7),(2672.6,830.3,1002.6),
        (2675,828.5,992.9),(2678.7,826.7,983.9),(2683.7,824.9,975.6),
        (2690.1,823.1,968),(2697.5,821.4,961.4),(2705.9,819.8,955.8),
        (2715.1,818.3,951),(2724.8,816.8,947.1),(2734.8,815.2,944),
        (2755.5,811.7,939.4),(2766,809.7,937.8),(2787,804.9,935.4),
        (2807.6,798.9,933.6),(2827.8,791.9,931.8),(2847.2,784.2,928.9),
        (2856.4,780.3,926.5),(2865.1,776.4,923.4),(2873,772.6,919.4),
        (2880.1,769.2,914.5),(2886.1,766.3,908.6),(2890.8,763.9,901.5),
        (2894.3,762.3,893),(2896.4,761.4,883.1),(2897.6,761.3,871.1),
        (2898,762,858.05)],
    "RR": [
        (2208.75,479,1813.73),(2220.8,479,1813.7),(2230.8,479,1813.7),
        (2240.6,480.6,1813.6),(2250.2,483.6,1813.5),(2259.7,487.8,1813.4),
        (2278.1,498.6,1813.2),(2304.1,518.2,1812.8),(2320.8,532.2,1812.5),
        (2336.8,546.8,1811.9),(2359.6,569.6,1809.8),(2374,585.1,1806.8),
        (2381.1,592.6,1804.6),(2388.4,599.7,1801.7),(2395.8,606.1,1798.3),
        (2403.5,611.8,1794.2),(2419.8,621.1,1784.9),(2446.2,631.9,1770.2),
        (2464.8,638.7,1761.6),(2484,645.6,1754.4),(2503.8,652.1,1748.4),
        (2544.7,664,1738.9),(2564.5,669.9,1733.1),(2573.7,673,1729.3),
        (2582.1,676.5,1724.3),(2589.2,680.2,1718),(2595.4,684.3,1710.5),
        (2600.7,688.5,1702.4),(2605.3,692.8,1693.7),(2612.8,701.4,1675.3),
        (2615.8,705.5,1665.8),(2620.7,713.1,1646),(2622.6,716.6,1635.9),
        (2625.4,722.9,1615.3),(2626.9,728.6,1594.4),(2627.6,736.5,1562.8),
        (2627.2,751,1499.2),(2627.3,764.5,1435.5),(2628.1,771.4,1403.7),
        (2630.2,778.6,1372.1),(2631.2,781.1,1361.6),(2632.4,783.6,1351.2),
        (2640.2,796.4,1299.2),(2650.6,808.4,1247.6),(2659.9,818.5,1207.1),
        (2672.7,833.1,1158.1),(2677.2,838,1138.7),(2678.8,839.6,1128.8),
        (2679.8,840.7,1118.7),(2680,841.2,1108.4),(2678.4,840.9,1087.7),
        (2675.4,839.4,1066.8),(2673.9,838.3,1056.4),(2672.6,837.1,1046),
        (2671.2,834.4,1025.2),(2671.6,832.9,1014.9),(2672.8,831.3,1004.9),
        (2675.2,829.6,995.4),(2678.8,827.7,986.4),(2683.8,825.7,978.2),
        (2690,823.6,970.8),(2697.2,821.4,964.3),(2705.3,819,958.7),
        (2714.1,816.5,953.8),(2732.4,810.5,945.9),(2750.7,803.1,938.7),
        (2759.2,798.9,934.7),(2766.9,794.6,930),(2773.7,790.3,924.5),
        (2778.8,786.4,917.8),(2782.1,783,909.9),(2783.2,780.3,901),
        (2782.6,778.2,891.3),(2781,776.8,881.3),(2778.7,775.8,871.1),
        (2776,775,858.4)],
}

# Two intermediate retainers on each line, with estimated anchor vectors.
MOUNTS={
    'FL': ((42,-0.84,25.26,0.24),(73,-0.85,24.49,3.69)),
    'FR': ((41,-0.84,29,0.18),(51,-4.82,23.55,-2.05)),
    'RL': ((43,-14.7,0.4,-1.4),(55,-2,10.9,0.6)),
    'RR': ((40,-14.8,0.5,-1.5),(52,-2.2,10.6,-0.1)),
}

def ring(n,p,normal,profile,m,lr,seg=18):
    """Revolve a hollow fitting about a hose tangent."""
    d=normal/np.linalg.norm(normal)
    v=np.cross(d,[0,0,1] if abs(d[2])<.9 else [0,1,0])
    v/=np.linalg.norm(v)
    a=np.linspace(0,2*np.pi,seg,endpoint=False)[:,None]
    rim=v*np.cos(a)+np.cross(d,v)*np.sin(a)
    loft(n,[p+h*d+r*rim for r,h in profile],m,G,caps=False,mirror=lr)

def hoseclip(p,u,w,lr):
    # Moulded loop with a short tongue to the body flange.
    ring('guide clip',p,u,[(6.03,-3),(7.1,-3),(7.75,-2.5),(7.75,2.5),
         (7.1,3),(6.03,3),(6.03,-3)],NYLON,lr)
    v=np.asarray(w,float)
    r=np.linalg.norm(v)
    d=v/r
    p1=p+d*7.25;p2=p+(r-1.65)*d
    tube('mount stem',[p1,p2],1.65,NYLON,G,10,lr)
    ring('mount pad',p2,d,[(.12,-.8),(3.2,-.8),(3.2,.55),(.12,.55)],
         NYLON,lr,12)

def socket(q,lr,sign):
    # The collar covers the barbed end but retains a hollow bore.
    u=np.array([sign,0,0],float)
    ring('hose socket',q[0],u,[(6.85,0),(8.4,0),(8.4,16.4),(8,18.6),
         (6.15,22.25),(4.7,22.25),(4.7,18.7),(6.85,17.7),(6.85,0)],SLEEVE,lr)
    ring('spring clamp',q[0],u,[(8.35,4.5),(9,4.5),(9,11),
         (8.35,11),(8.35,4.5)],STEEL,lr)
    for i in (-1,1):
        bx('spring tang',q[0]+[7.6*sign,8.15+1.12*i,-4.1+i*1.0],
           (4.45,5.75,.68),STEEL,.14,lr)

def drains():
    # Plate 613162. The two rear lengths differ. Follow the actual vehicle
    # before working below the pillars. No outlet hole is inferred in sheet metal.
    for desc in ('front','rear'):
        with part(DRAIN+desc,A,'estimated',56,'One clamp at housing per hose',
                  out=(0,-.5,-1),move='Roof headlining'):
            for lr in ('L','R'):
                code=desc[0].upper()+lr
                q=np.array(DRAINS[code],float)
                rear=desc=='rear'
                socket(q,lr,1 if rear else -1)
                end=q[-1].copy()
                if rear:
                    axis=np.array([.076 if lr=='L' else -.083,-.099,1])
                    # Seat on the sloping inner wheel housing. The body outlet
                    # below this collar is omitted.
                    ring('drain grommet',end,axis,[(1,0),(12.25,0),(13,.8),
                         (12.85,2.3),(10,3.65),(9.5,8.8),(8,11),(5.8,11),
                         (5.8,1.3),(1,1.3),(1,0)],RUBBER,lr)
                    q[-1]+=axis*3.8
                # Support bands just clear the lining and curtain shield.
                for i,x,y,z in MOUNTS[code]:
                    hoseclip(q[i],q[i+1]-q[i-1],(x,y,z),lr)
                if rear:
                    a,b=q[MOUNTS[code][0][0]-6:MOUNTS[code][0][0]-4]
                    ring('foam band',a,b-a,[(6.1,-5),(9.5,-5),(9.5,5),
                         (6.1,5),(6.1,-5)],DARK,lr,16)
                p=q[2:].copy()
                if not rear:
                    d=p[-1]-p[-2];d/=np.linalg.norm(d)
                    p[-1]-=d*9
                    ring('rocker end',end,d,[(4.5,-9.15),(6.15,-9.15),
                         (6.12,0),(4.35,0),(4.35,-9.15)],SLEEVE,lr)
                    ring('outlet',end,d,[(.15,-8.8),(4.42,-8.8),
                         (4.42,-8.45),(.15,-8.45)],BLACK,lr)
                tube('hose',p,6.15,SLEEVE,G,12,lr,transport=True)
