"""Interior distribution, US 2006 UZJ100.

EM0011U F pp 20, 28–32, 40–45, 52, 56, 60 and 64. Slot positions
cross-checked with OM60B63U pp 345–347. The wiring package is stored
under EM0010U. Layouts are from the US diagrams. Dimensions, molded
contours, lead grouping, colors, mounting angles and distances are estimates.
"""
from pathlib import Path
import json
import numpy as np
from lc_lib import box,loft,fillet,prism,part,tube,lathe,bolt,mesh,triangulate,curve
from lc_mat import STEEL,BLACK,BRASS,RUBBER,DASH,RESERV,SATIN,mat
from lc_controls import label
from lc_bay_fuses import COLOR,MARK,SLOT,TAB
import lc_connectors as plugs

FUSES=json.loads((Path(__file__).parent/'page'/'fuses.json').read_text(encoding='utf8'))
BODY=mat('Junction block nylon',(188,183,165),0,.55)
TANG=mat('Loom lock',(118,117,110),0,.45)
BASE=mat('Fuse surround',(79,76,71),0,.50)
EDGE=mat('Kick panel lip',(127,109,89),0,.66)
NUT=mat('Kick panel retainer',(140,125,107),0,.63)
J='Wiring'
ASSEMBLY='Body electrical'
# Local coordinate frame of the two blocks. Looking outwards, the front
# of the vehicle is to the right on the driver side, left on passenger.
S=.414
Y=739
def at(s,u,v,depth=0):
    return (796-s*(u-(396 if s>0 else 350))*S,s*(Y-depth),818+(551-v)*S)
def blk(n,p,w,d,h,m,b=0,g=J):
    q=np.array(p);r=.5*np.array((w,d,h))
    return box(n,q-r,q+r,m,g,b,seg=2)
def fuse_name(item):
    return 'Fuse '+item['name']+' '+str(item['amps'])+' A'

def kickpanel(lining):
    """Raised kick trim turns into the sill. Access lid is its own part."""
    panel='Cowl side trim'
    with part(panel,'Trim','estimated',36,'nut and retaining clips','',(0,-1,0),'Front door scuff plate'):
        outline=fillet(np.array([(705,864),(710,803),(754,754),(864,625),(922,625),(927,731),
                          (893,819),(842,870),(785,872),(717,869)],float),17,5)
        aperture=fillet(np.array([(749,785),(843,785),(843,851),(749,851)],float),5.8,5)
        def y(x,z):
            return 660+max(0,760-z)*.114+max(0,x-903)*.66
        p,f=triangulate([outline,aperture],15)
        mesh('kick lower',[(x,y(x,z),z) for x,z in p],f,lining,'Cabin',47,True)
        for edge,d in ((outline,22),(aperture,5)):
            loft('turned lip',[[(x,y(x,z)+dep,z) for x,z in edge] for dep in (0,d)],
                 lining,'Cabin',caps=False,mirror=True,sharp=50)
        # Trailing tongue seats beneath the threshold.
        loft('step return',[[(x,y0,z+rise*float(np.clip((y0-675)/45,0,1))) for y0,z in
            ((675,632),(687,624),(725,624),(772,619),(779,615),(722,619),(674,621))]
            for x,rise in ((861,6),(870,3),(886,0),(912,0),(941,0))],lining,'Cabin',mirror=True,sharp=42)
        for x,z in ((732,828),(894,737)):
            lathe('rosette',[(.1,-3),(8,-3),(10,-1.8),(10,0)],NUT,(x,y(x,z),z),'Cabin',16,True)
            lathe('cap',[(0,-5),(4,-5),(6,-4),(6,-3)],lining,(x,y(x,z),z),'Cabin',8,True)
    with part('Cowl fuse access cover','Trim','estimated',36,'molded tabs','',(0,-1,0)):
        def loop(a,b,d):
            return [(x,660+d,z) for x,z in fillet(np.array(
                [(796-a,818-b),(796+a,818-b),(796+a,818+b),(796-a,818+b)],float),6,6)]
        loft('access lid',[loop(46,32,5),loop(46,32,0),loop(45.5,31.5,-2.6),
            loop(44,30,-3.7)],lining,'Cabin',mirror=True,sharp=39)
        # Touch points and split line around the fuse access.
        lip=loop(46.5,32.6,-.3)
        tube('shadow gap',lip+[lip[0]],.65,EDGE,'Cabin',6,True,transport=True)
        prism('finger recess',fillet(np.array([(781,788),(811,788),(811,795),(781,795)]),2,3),
              655.7,656.3,EDGE,'Cabin',0,True)
        for x in (768,824):
            box('latch',(x-5,664,843),(x+5,672,852),lining,'Cabin',1,True)

def face(s,u,v,w,h,code,d=0,color=None):
    """Engaged connector. The separate face index shows mating orientation."""
    x,y,z=at(s,u,v,d)
    def f(a,b,t):return np.array((x-s*a,y-s*t,z+b))
    plugs.collar(f,'socket '+code,-1,3,w,h,1.5,BASE)
    plugs.collar(f,'plug '+code,2.8,10,w-1.7,h-1.5,1.4,color or BODY)
    plugs.collar(f,'retainer '+code,9.9,12,w-3.4,h-3,1,SATIN if color else plugs.SHELL)
    plugs.blank(f,code,w-4.5,h-4,12)
    blk('release',f(0,h*.5,7),min(9,w*.48),11,2,TANG,.35)
    return f

def junction(s):
    side='left' if s==1 else 'right'
    lh=s>0
    code='2' if lh else '3'
    b='Cowl side junction block, '+side
    a='Cowl fuse access cover '+('L' if lh else 'R')
    with part(b,ASSEMBLY,'estimated',50,'upper nuts and lower bolt','',(0,-s,0),
              'Cowl side trim '+('L' if lh else 'R')+('; Lower No.1 panel' if lh else '; Glove compartment door')):
        xy=[(258,272),(530,272),(530,593),(422,703),(258,703)] if lh else [
            (213,272),(486,272),(486,703),(321,703),(213,593)]
        outline=fillet(np.array([at(s,u,v)[::2] for u,v in xy]),4,4)
        y0,y1=sorted([s*Y,s*(Y+12)])
        prism('front distribution panel',outline,y0,y1,BODY,J,.72)
        for r in (-1,1):
            x=796+r*39
            h0=960 if lh else 955
            blk('anchor',(x,746*s,h0-15),18,9,31,BODY,1.7)
            lathe('ring',[(4,-3),(9,-3),(9,3),(4,3),(4,-3)],BODY,(x,746*s,h0),J,18)
        rear_x=839
        blk('lower stay',(rear_x,745*s,732),31,10,55,BODY,2.7)
        lathe('ring',[(4,-4),(11,-4),(11,4),(4,4),(4,-4)],BODY,(rear_x,746*s,710),J,18)
        bolt((rear_x,742*s,710),6,'y',-s,J,STEEL)
        # EM0011U 28/40. Double rows and central divider are modeled
        # separately on the three large multi-plugs.
        left=[('A',352,307,32,12),('B',432,300,30,14),('C',486,309,16,17),
              ('D',447,376,52,31),('E',447,461,52,31),('G',308,411,13,22),
              ('I',357,588,21,15),('J',283,659,14,20),('K',361,649,52,32),('L',286,314,15,29)]
        right=[('A',263,300,32,12),('B',345,302,30,14),('C',459,301,16,17),
               ('D',410,377,52,31),('E',386,462,52,31),('F',252,454,16,25),
               ('G',252,375,13,23),('H',295,392,12,15),('I',386,588,21,15),
               ('J',461,658,14,20),('K',382,651,52,32)]
        for k,u,v,w,h in left if lh else right:
            f=face(s,u,v,w,h,code+k,0,TAB if k in ('D','E','I','J') else None)
            if k in ('D','E','K'):
                blk('release carrier',f(0,0,13.3),3.2,2.5,h-3,BODY,.34)
        for row,slots in enumerate(FUSES['slots'][side]):
            for col,num in enumerate(slots):
                if num<=0:continue
                item=FUSES['fuses'][str(num)]
                u=(346 if lh else 242)+col*18.45
                v=(522.5,552,581.5)[row]
                x,y,z=at(s,u,v)
                w=14.4 if num==56 else 7.12
                if num==56:x+=3.8
                blk('carrier',(x,y-s*2,z),w,4,11.84,BASE,.38)
                if item.get('blank'):
                    blk('unused',(x,y-s*4,z),w-2,.45,8.7,BLACK,.1)
                    continue
                rating=item['amps']
                with part(fuse_name(item),ASSEMBLY,'estimated',42,'mini blade fuse','',(0,-s,0),a):
                    blk('body',(x,y-s*7.6,z),4.82,7.5,10.1,COLOR[rating],.45)
                    blk('face',(x,y-s*12.3,z),5.7,2,10.95,COLOR[rating],.40)
                    for sign in (-1,1):
                        blk('test window',(x,y-s*13.4,z+4.2*sign),1.68,.31,1.22,STEEL,.07)
                    label(str(rating),(x,y-s*13.61,z),2.36,6.4,
                          BLACK if rating in (20,25) else MARK,(0,0,-1),(-s,0,0),J)
        # The integration plug faces backwards along the sill. Compare
        # the edge views on pp 30 and 42 with the front projection.
        f=plugs.frame((850,s*744,844),(0,1,0),(0,0,1))
        plugs.collar(f,'side carrier',-6,10,46,78,3,BODY)
        plugs.collar(f,'socket '+code+'Q',9,15,39,72,2,plugs.SHELL)
        plugs.blank(f,code+'Q',36,69,15)
        if not lh:
            # Third projection, from the top (p. 43).
            plugs.bank((793,-747,936),(1,0,0),(0,1,0),[('3M',21),('3N',23),('3P',19)],13,None)
        for px,pz in ((783,766),(825,882),(809,931)):
            blk('key',(px,736*s,pz),5,6,5,TAB,.6)
    if lh:
        with part('Body ECU',ASSEMBLY,'estimated',60,'back of junction block','',(0,s,0),b):
            blk('module',(795,759*s,848),84,16,69,plugs.LOCK,2.3)
            blk('retaining edge',(795,768*s,848),81,3,66,BASE,.8)
            for n in range(6):blk('rib',(770+10*n,770*s,848),3,3,48,TANG,.32)
    # Rear face, looking in from outside. Ground paths and relay names are
    # tied to this block, not to the trim panel over it.
    relays=(('Defogger relay',758,16),('Ignition relay No.2',785,23),
            ('ACC relay',814,23),('Dome relay',840,16)) if lh else (
            ('Ignition relay No.3',787,23),('ACC cut relay',761,16))
    for name,x,w in relays:
        with part(name,ASSEMBLY,'estimated',50,'back of junction block','',(0,s,0),b):
            blk('relay foot',(x,753*s,902),w+1,4,23,BASE,.6)
            blk('relay cap',(x,766*s,902),w,22,22,TAB if w==23 else BLACK,1.1)
            blk('key',(x,777*s,902),w-4,1.3,18,BASE,.5)

def dashboard():
    """4 is a six-way dash block. 5, 6 and 7 have an opposing 40P face."""
    for n,x,y,z,s in [(5,978,462,1124,-1),(6,930,-600,978,-1),(7,950,-602,1080,1)]:
        key=str(n)
        main={5:'Engine room No.2 wire, left',6:'Engine wire',7:'Engine room No.2 wire, right'}[n]
        with part('Junction block No.'+key,ASSEMBLY,'estimated',55,'bracket tabs','',(0,0,s)):
            blk('block',(x,y,z),51,99,23,plugs.SHELL,2.5)
            blk('spine',(x,y,z),57,90,9,TANG,1.5)
            for yy in (y-42,y+42):
                blk('ear',(x-28,yy,z),15,11,16,plugs.LOCK,1)
            plugs.bank((x,y,z+11*s),(0,1,0),(-s,0,0),
                  [(key+'B',25),(key+'C',32),(key+'A',21)],18,(x,y,z+46*s))
            plugs.bank((x,y,z-11*s),(0,-1,0),(-s,0,0),[(key+'D',59)],19,(x,y,z-44*s),main)
    with part('Junction block No.4',ASSEMBLY,'estimated',70,'behind center dash','',(0,0,1)):
        x,y,z=862,0,1175
        blk('carrier',(x,y,z),28,177,28,TAB,2)
        for q in (y-91,y+91):
            blk('end latch',(x,q,z),40,7,33,plugs.LOCK,.8)
        plugs.bank((x+13,y,z),(0,1,0),(0,0,1),
                   [(code,w) for code,w in zip(['4A','4B','4C','4D','4E','4F'],[26,18,22,26,32,18])],
                   16,(916,0,1175))
