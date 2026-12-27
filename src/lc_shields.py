"""Factory splash covers and guards in the frame coordinate system.

RM0010U PXT002X / VF2002X shows two separate service doors, PXQ002X
plate 1 the main covers (5 + 8), 8CV000X plate 2 the transfer shield,
8YA000X and 8Y9000X the fuel tank bands. The DI-16 B mount is a frame
reference. Other bends, small holes and fastener positions are estimates.
"""
import math
import numpy as np
from lc_lib import part,mesh,fillet,triangulate,lathe_v,bolt,box,loft,tube,resample
from lc_mat import DARK,BLACK,STEEL,RUBBER,mat
from lc_frame import turn
from lc_points import drop
G='Frame'
A='Underbody'
Z=(0,0,1)
DOWN=(0,0,-1)
COAT=mat('Phosphate undercoat',(62,62,60),.56,.47)
STEELP=mat('Underbody e-coat',(57,55,53),.46,.51)
RESIN=mat('Moulded splash guard',(66,64,61),.02,.66)
CLIP=mat('Zinc plated flange',(143,138,125),.63,.44)
def circle(x,y,r,b=None,n=18):
    if b is None:b=r
    a=np.linspace(0,2*math.pi,n,endpoint=False)
    return np.c_[x+r*np.cos(a),y+b*np.sin(a)]
def both(side):
    return side+[(x,-y) for x,y in side[::-1]]
def outline(p,r,s=9):
    return resample(fillet(p,r,5),s)
def smooth(x,w):
    a=np.clip(x/w,0,1)
    return a*a*(3-2*a)
def stamp(name,rim,holes,z,t,c,step=11,group=G):
    # Both faces share the same triangulation. Boundary edges are also
    # used for the wall around each real hole in the pressing.
    xy,f=triangulate([rim]+holes,step)
    height=np.broadcast_to(z(*xy.T),len(xy))
    assert np.isfinite(height).all()
    n=len(xy)
    v=np.vstack([np.c_[xy,height],np.c_[xy,height+t]])
    walls=set()
    for face in f:
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in walls:walls.remove((j,i))
            else:walls.add((i,j))
    faces=[a[::-1] for a in f]+[tuple(q+n for q in a) for a in f]
    faces.extend((i,j,j+n,i+n) for i,j in sorted(walls))
    mesh(name,v,faces,c,group,44,recalc=True)
def bead(name,profile,z,material=COAT,r=3.5):
    p=np.array(profile)
    tube(name,np.c_[p,z(p[:,0],p[:,1])],r,material,G,9,transport=True)
def rib(x0,x1,y,r,z,c=COAT,depth=4):
    rings=[]
    for x,e in [(x0,.08),(x0+4,.78),(x0+10,1),(x1-10,1),(x1-4,.78),(x1,.08)]:
        rings.append([(x,y+dy*r,z(x,y+dy*r)+w*depth*e)
             for dy,w in ((-1,.16),(-.77,-.73),(-.52,-1),(.52,-1),(.77,-.73),(1,.16))])
    loft('rib',rings,c,G,sharp=40)
def head(x,y,z,r=8,washer=12):
    lathe_v('flange',(x,y,z),[(2.5,0),(washer,0),(washer,-1.5),(washer-2,-2),(2.5,-2)],CLIP,G,18)
    bolt((x,y,z-2),r,'z',-1,G,CLIP,'bolt')
def dimple(x,y,z,r,c):
    lathe_v('pressing',(x,y,z),[(3,0),(r,0),(r-3,-2.5),(r-8,-2.5),(r-10,-1),(3,-1)],c,G,20)

def front():
    # 51410-60020. Left oblong access hole below the filter, pierced
    # longitudinal ribs, and a folded leading edge below the radiator.
    def bottom(x,y):
        a=np.abs(y)
        return np.interp(x,[-679,-641,-593,-516,-405,-366,-222,-102],
                        [499,443,401,383,378,378,374,344])+smooth(a-300,85)*14
    rim=outline(both([(-676,219),(-638,301),(-576,373),(-295,376),
            (-275,238),(-216,221),(-115,213),(-105,184),(-104,102),(-125,79),(-125,2)]),21)
    # Keep the flange at the rear under the centre of the crossmember.
    door=outline([(-495,254),(-477,189),(-425,170),(-324,148),(-298,154),
                 (-287,196),(-292,258),(-319,284),(-461,283)],28,6)
    stops=[(-399,134),(-270,222)]
    mount=[(-626,0),(-601,305),(-601,-305),(-160,167),(-160,-167)]
    holes=[door,circle(-477,-89,46,n=26),circle(-166,0,19)]
    for y in (0,176,-176):
        for x in [-588,-553,-518,-483,-448,-412,-369]:
            if y>0 and x>=-518:continue
            holes.append(circle(x,y,7.3,n=12))
    with part('Engine under cover',A,'estimated',47,out=DOWN):
        stamp('front pressing',rim,holes,bottom,2.7,COAT,10)
        for y in (0,176,-176):
            for b in (-19,19):rib(-615,(-534 if y>0 else -337),y+b,6,bottom,COAT)
        for x in (-372,-351,-330,-309):
            bead('louver',[(x,-51),(x,-62),(x,-119),(x,-128)],bottom,COAT,4)
        for s in (1,-1):
            # Turned ends that key against the front frame horns.
            side=[(-601,s*305),(-512,s*341),(-349,s*341),(-307,s*328)]
            bead('stiffener',side,bottom,COAT,6)
            sections=[(-583,333,443),(-557,345,510),(-510,350,518),
                      (-475,350,475),(-339,345,421),(-303,331,410)]
            loft('riser',[[(x,s*b,w) for b,w in
                ((u,bottom(x,u)+1),(u+6,bottom(x,u)+1),(u+14,t-8),(u+24,t-4),(u+24,t),(u+10,t))]
                   for x,u,t in sections],COAT,G,sharp=30)
        for x,y in mount:
            h=bottom(x,y)
            dimple(x,y,h,22,COAT)
            head(x,y,h-1.6)
        for x,y in stops:dimple(x,y,bottom(x,y),16,COAT)
        lathe_v('recess',(-166,0,bottom(-166,0)),[(19,2),(19,-4),(29,-4),(37,0),(37,1.6)],COAT,G,24)
    # A two-bolt service panel. This is not the drain access panel.
    with part('Oil filter service cover',A,'estimated',42,out=DOWN):
        rim=outline([(-510,248),(-492,185),(-458,166),(-422,157),(-418,128),(-395,117),
            (-379,141),(-309,137),(-277,161),(-273,195),(-251,212),(-255,238),
            (-278,246),(-285,278),(-319,299),(-469,296)],16,6)
        def skin(x,y):return bottom(x,y)-7
        stamp('seal',rim,[],skin,3.6,RESIN)
        bead('edge',np.vstack([door,door[0]]),skin,RESIN,3.2)
        for x,y in stops:head(x,y,skin(x,y),6,10)
def middle():
    # The No.2 panel reaches the two M8 points at DI-16 B via its aft
    # ears. No.3 is held by two smaller fasteners in this panel.
    def base(x,y):
        return (np.interp(x,[-151,-70,15,247,333,415,585,695,755,815],
             [335,325,317,319,322,336,343,367,396,399])
             +smooth(np.abs(y)-292,110)*32)
    edge=[(-146,181),(-104,245),(-34,271),(14,260),(14,249),(65,245),
          (185,257),(233,275),(265,345),(350,369),(508,408),
          (552,435),(611,421),(654,416),(759,430),(796,459),
          (791,544),(843,552),(846,467),(808,399),(634,340),
          (575,306),(564,263),(567,3)]
    # Upper surfaces of the outboard ears are at the lower frame flange.
    def skin(x,y):
        result=base(x,y)
        return result-smooth(x-678,107)*smooth(np.abs(y)-313,80)*35
    cutout=outline([(-6,-35),(28,-50),(72,-50),(74,-60),(172,-60),(190,-36),
                   (190,69),(166,87),(104,87),(93,79),(30,79),(7,74)],18,6)
    bolts=[(-84,174),(-84,-174),(145,209),(145,-209),(474,338),(474,-338),(815,532),(815,-532)]
    stops=[(49,101),(135,-79)]
    holes=[cutout,circle(20,-210,24),circle(20,200,18),
           circle(358,265,18),circle(358,-265,18),circle(-45,0,12)]
    with part('Engine under cover No.2',A,'estimated',52,out=DOWN):
        stamp('rear tray',outline(both(edge),21),holes,skin,4,RESIN)
        for x,y in bolts+stops:
            h=skin(x,y)
            dimple(x,y,h,16 if (x,y) in stops else 22,RESIN)
            if (x,y) not in stops:head(x,y,h-1.9)
        for s in (-1,1):
            for y in (59,171,301):rib(223 if y!=301 else 289,505,s*y,7,skin,RESIN,4)
            for y in (84,139):rib(-128,-12,s*y,7,skin,RESIN,3.5)
            rib(22,218,s*141,7,skin,RESIN)
            bead('rail',[(x,s*y) for x,y in ((248,284),(305,308),(457,350),(516,363),(556,360))],skin,RESIN,3)
        for x in (213,384,457):
            bead('press',[(x,t) for t in range(-234,239,24)],skin,RESIN,2.3)
    with part('Engine under cover No.3',A,'estimated',39,out=DOWN):
        rim=outline([(-20,-41),(13,-67),(109,-69),(120,-92),(148,-94),(158,-73),
                     (181,-73),(205,-47),(205,73),(171,104),(71,103),(59,118),
                     (38,118),(27,96),(-10,92),(-20,65)],15,5)
        cap=lambda x,y:skin(x,y)-6.2
        stamp('drain door',rim,[circle(91,12,20)],cap,3.2,COAT,8)
        for x in (21,162):dimple(x,13,cap(x,13),19,COAT)
        bead('edge',np.vstack([cutout,cutout[0]]),cap,COAT,3.1)
        for x,y in stops:head(x,y,cap(x,y),6,10)

def transfer():
    # 51447-60050. The three fasteners are on the crossmember end.
    # The broad free end shields the transfer underneath, aft of the flange.
    def skin(x,y):
        ramp=smooth(x-975,140)
        return (358-smooth(x-1006,64)*10+smooth(x-1312,83)*10
                +smooth(np.abs(y)-139,49)*ramp*32
                -np.exp(-((y-65)/13)**2)*ramp*6-np.exp(-((y+65)/13)**2)*ramp*6)
    edge=[(881,13),(915,71),(922,102),(973,105),(995,116),(1040,176),
          (1086,187),(1390,188),(1408,169)]
    with part('Transfer case protector',A,'estimated',45,out=DOWN):
        stamp('sump shield',outline(both(edge),17),
             [circle(x,0,26,n=26) for x in (1110,1202)],skin,2.7,STEELP,10)
        for x,y in ((909,0),(950,-80),(950,80)):
            dimple(x,y,skin(x,y),21,STEELP)
            head(x,y,skin(x,y)-2)
        for s in (-1,1):
            bead('swage',[(x,s*b) for x,b in ((950,58),(988,51),(1045,57),
                  (1096,63),(1190,64),(1258,64),(1367,64),(1395,64))],skin,STEELP,5)
def carrier():
    transfer()
    front()
    middle()
def fuel():
    # 77606-60120 wraps the underside of the steel tank, with a shallow
    # offset platform between the straps and eight drains in two rows.
    def skin(x,y):
        return (363-10*smooth(x-1880,21)*smooth(2180-x,24)
              +35*smooth(1618-x,104)+26*smooth(x-2326,114)
              +15*smooth(np.abs(y-270)-139,58))
    half=[(1515,107),(1533,89),(1596,69),(1813,67),(1836,50),(2215,50),
          (2248,50),(2250,66),(2342,65),(2428,104),(2455,181),(2455,267)]
    outer=outline(half+[(x,540-y) for x,y in half[::-1]],23)
    holes=[circle(x,y,13,n=16) for x in (1975,2084) for y in (104,185,276,362)]
    holes+=[circle(x,y,12) for x,y in ((1569,179),(1569,275),(1810,80),
               (1837,277),(2300,76),(2332,192),(2348,370))]
    with part('Fuel tank protector',A,'estimated',46,out=DOWN):
        stamp('fuel tank tray',outer,holes,skin,2.6,STEELP,13)
        for x0,x1 in ((1589,1699),(1746,1906),(2125,2198),(2248,2374)):
            for y in (132,225,334):rib(x0,x1,y,8,skin,STEELP,6)
        for y in (106,395):
            bead('groove',[(x,y) for x in range(1771,1913,15)],skin,STEELP,3.1)
        for x in (1720,2220):
            box('isolator',(x-27,98,365),(x+27,448,372),RUBBER,G,2)
        # Edges of the formed tray turn up into two different skirts.
        for s in (-1,1):
            def rim(x):
                return 270+s*np.interp(x,[1518,1543,1595,2313,2394,2442],[153,187,202,202,177,133])
            seq=[(1518,412),(1543,438),(1575,449),(1620,448),(1691,420),
                 (1747,424),(1811,442),(1833,475),(1906,479),(2102,479),(2189,469),
                 (2198,432),(2263,431),(2313,441),(2373,438),(2411,428),(2441,415)]
            loft('skirt',[[(x,y+dy*s,w) for dy,w in [
                (-6,skin(x,y-6*s)+2),(3,skin(x,y)),(8,t-10),(11,t-3),(9,t),(5,t-9),(-1,skin(x,y)+4)]]
                for x,t in seq for y in [rim(x)]],STEELP,G)
    for k,x in enumerate((1720,2220)):
        # The two assemblies are distinct parts (different front/rear
        # bends). Check the RH/LH code against the vehicle's EPC drawing.
        name=('Fuel tank band, forward','Fuel tank band, aft')[k]
        with part(name,A,'estimated',51,out=DOWN):
            seg=[(11,551),(44,551),(45,482),(48,420),(54,389),(65,375),
               (76,366),(103,359),(161,358),(376,358),(414,358),(451,364),(472,377),
               (486,395),(490,436),(490,552),(497,562),(511,564),(541,564)]
            # Cross section stays perpendicular around each turned corner.
            dirs=np.gradient(np.array(seg,dtype=float),axis=0)
            dirs/=np.linalg.norm(dirs,axis=1)[:,None]
            loft('band',[[(x+a,y-j*b,z+i*b) for a,b in
               ((-21,-1.7),(-20,1.7),(20,1.7),(21,-1.7),(12,-2.4),(-12,-2.4))]
                for (y,z),(i,j) in zip(seg,dirs)],COAT,G)
            for dy in (-14,14):
                tube('rolled edge',[(x+dy,y,z-1) for y,z in seg[1:]],2.8,STEELP,G,8,transport=True)
            turn('hinge',(x-28,23,551),(1,0,0),[(0,0),(0,10),(53,10),(53,0)],STEEL,16)
            head(x,524,561,10,14)
        if k:
            with part('Parking brake cable bracket at fuel tank',A,'estimated',51,out=DOWN):
                box('flange',(x-11,450,538),(x+12,493,542),CLIP,G,1.2)
                loft('carrier',[[(x-10,y,z),(x-10,y+3,z),(x+10,y+3,z),(x+10,y,z)]
                   for y,z in [(452,540),(449,549),(447,580),(440,591),(431,596)]],CLIP,G)
                z=559+drop(x)
                turn('clasp',(2209,428,z),(1,.51,-.16),[(0,6),(0,10),(14,10),(14,6)],STEEL,20)
                head(x,478,538)
