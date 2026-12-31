"""2006 2UZ-FE intake connector, ETCS-i throttle, T16 and PCV service parts.

Follow RM0000017G1001X plates 1 and 2, RM0000017FZ001X, 18C5000X,
17SB001X and EM0011U 2UZFEL-P2 and engine control. Shape references
17875-50330, 22030-50200, 22271-50050, 12204-50030 and a 2006 US
engine bay. Bore size, clearances, hose paths and pin spacing are estimates.
The butterfly and the motor are integral to the throttle assembly.
"""
from math import sin,cos,pi,tau
import numpy as np
from lc_lib import bolt,box,cut,loft,tube,part,lathe_x,lathe_v,curve,pipe
from lc_engine import BOLT,PLASTIC,ALU,COVER,HOSE,COPPER
from lc_mat import STEEL,BRASS,BLACK,DARK,SATIN,RUBBER,mat
from lc_frame import turn
from lc_lube import hollow
from lc_bay_detail import plate,TIN,intake_band

G='Intake'
PLATE=mat('Throttle plate',(172,147,95),.78,.47)
JACKET=mat('Vacuum line',(44,44,47),.04,.63)
Z=1054.
T16=(-334,86,1041)
PIVOT=(-280,0,Z)
BODY='Throttle body'
D='Intake air connector'

def ring(n,c,d,l,r,m=STEEL,b=1.4,facets=22):
    return turn(n,c,d,[(0,r-b),(0,r),(l,r),(l,r-b)],m,facets)

def throttle():
    h=Z
    with part(BODY,G,'estimated',35,out=(-1,0,0),move=D+'; Throttle body water hose, joint; Throttle body water hose, pipe'):
        c=(0,0,h)
        lathe_x('machined bore',c,[(40.6,-322),(46.2,-322),(47.4,-320),(47.4,-317),
            (46,-316),(46,-297),(48,-297),(49,-261),(50,-258),(50,-244.5),
            (39.8,-244.5),(39.8,-318),(40.6,-322)],ALU,G,64)
        # Through flange with one nut/stud position and three bolt positions.
        box('flange',(-250,-52,h-55),(-244,52,h+55),ALU,G,5)
        cut(lathe_x('throat',c,[(.1,-254),(40,-254),(40,-238),(.1,-238)],ALU,G,56))
        for i,(u,v) in enumerate([(-41,43),(40,43),(-41,-43),(40,-43)]):
            yy,zz=u,h+v
            ring('flange ear',(-257,yy,zz),(1,0,0),13,10.3,ALU,6.0,18)
            tube('web',[(-253,.77*yy,h+.77*v),(-253,yy,zz)],8,ALU,G,14)
            if i==0:
                ring('nut',(-264,yy,zz),(1,0,0),7,7.7,BOLT,4,6)
                tube('stud',[(-267,yy,zz),(-245,yy,zz)],3.9,STEEL,G,12)
            else:bolt((-257,yy,zz),8,'x',-1,G,BOLT)
        for s in (-1,1):
            turn('shaft boss',PIVOT,(0,s,0),[(40,4.4),(40,16),(52,14.5),
                    (58,13),(58,4.4)],ALU,28)
        turn('shaft cap',PIVOT,(0,-1,0),[(57,.1),(57,10),(61,9),(61,.1)],SATIN,24)
        # Coolant ports to the right. Retain both visible hose ends.
        for p,q in [((-286,-52,1018),(-286,-34,1021)),
                    ((-262,-62,1010),(-262,-35,1020))]:
            tube('casting',[q,np.multiply(.45,p)+np.multiply(.55,q)],9,ALU,G,14)
            ring('coolant barb',p,np.subtract(q,p),np.linalg.norm(np.subtract(q,p))*.7,5.45,TIN,1.3,14)
        turn('motor',(-271,0,1014),(0,1,0),[(26,.2),(26,19),(57,19),
             (60,18),(64,18),(64,.2)],ALU,28)
        box('gear seat',(-303,54,994),(-243,68,1090),ALU,G,7)
        box('motor cover',(-300,68,996),(-246,80,1089),DARK,G,8)
        for zz,r in ((1017,18),(1055,23)):
            lathe_x('casting boss',(-296,62,zz),[(.2,-6),(8,-6),(9,1),(.2,1)],ALU,G,18)
            ring('drive',(-276,78,zz),(0,1,0),7,r,BLACK,6)
        for x,zz in ((-294,1082),(-250,1080),(-294,1004),(-251,1004)):
            bolt((x,80,zz),4,'y',1,G,BOLT)
        plate('socket mount',(-284,84,1041),(27,14,45),BLACK,3)
        plate('T16 shroud',(-299,86,1041),(14,21,39),DARK,2.8)
        for k in range(6):
            plate('T16',(-306.3,86,1041+5*(k-2.5)),(2.9,1,1.3),BRASS,.08)
    with part('Throttle body gasket',G,'estimated',35,out=(-1,0,0),move=BODY):
        lathe_x('seal',(0,0,h),[(41.4,-243.8),(42,-244.3),(45,-244.3),(45.6,-243.2),
                  (45,-242.15),(42,-242.15),(41.4,-243.8)],RUBBER,G,48)
        plate('locator',(-243.2,-45,h+14),(2,7,4),RUBBER,.7)
    with part('Throttle valve',G,'estimated',35,out=(-1,0,0),move=BODY):
        lathe_x('butterfly',PIVOT,[(.1,-.92),(39.55,-.92),(39.55,.92),(.1,.92)],PLATE,G,62)
        tube('shaft',[(-280,-50,h),(-280,57,h)],4.18,STEEL,G,24)
        for y in (-18,18):
            lathe_x('screw',(0,y,h),[(.1,-286),(3,-286),(4,-284),(4,-282),
                    (.1,-282)],TIN,G,14)
            plate('drive',(-286.2,y,h),(.3,1,4),DARK,.12)
            plate('drive',(-286.2,y,h),(.3,4,1),DARK,.12)

def plug():
    # Six-way 90980-11858 in a single row. The model shows a mated
    # connector. Read terminal numbers in the wiring diagram face view.
    plate('T16',(-313.5,86,1041),(14.5,18.7,35.5),BLACK,2.25)
    plate('retainer',(-308,86,1041),(4,20,36),COPPER,1.75)
    plate('lock',(-313,96,1041),(14,3.1,13),DARK,1)
    # EM0011U ECS. The latch faces +Y. Seen from the loom, cavity
    # positions mirror the mating-face locator, with T16-1 uppermost.
    from lc_engine_plugs import lead
    colors=('W','R','BR','Y-B','L-R','R-Y')
    for a in range(6):
        p=(-321,86,1041+5.1*(a-2.5))
        ring('wire seal',p,(-1,0,0),3.8,2.1,RUBBER,1.1,10)
        lead('T16 lead',[p,(-326,86,p[2]),(-334,86,1041+(a-2.5)*1.2)],
             colors[5-a],(0,1,0),1.13)

def duct():
    from lc_bay import rrect_
    with part(D,G,'estimated',45,out=(0,0,1),move='V-bank cover'):
        # Body-end centre is fixed on the air cleaner cap. Trace the
        # transition in engine space, keeping both clamp faces circular.
        from lc_bay_detail import OUTLET
        from lc_powertrain import ENGINE
        cuff=OUTLET-ENGINE
        # The owner's engine-bay scan shows seven close convolutions
        # followed by a broad molded shoulder and a single sweeping elbow.
        # Keep both walls continuous through the folds and eased end cuffs.
        from lc_front_coolers import sleeved_path
        from lc_lib import resample
        path=curve([(cuff,-391.55,1036),(cuff,-377,1036),(cuff,-362,1036.5),
             (cuff,-346,1038),(cuff+2,-330,1041),(cuff+10,-297,1051),
             (cuff+24,-257,1069),(-313,-217,1084),(-340,-156,1088),
             (-391,-98,1077),(-399,-54,1065),(-383,-22,1058),
             (-359,-5.6,1054.8),(-338.4,-.6,1054),(-322.45,0,1054)],1.15)
        # Retain fine sampling only on the seven folds at 50-120 mm.
        path=np.vstack((path[:28:4],path[28:112],resample(path[112:],4.4,False)))
        path=sleeved_path(path,13,((0,1,0),12),((-1,0,0),3))
        d=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]-46
        ribs=(.5-.5*np.cos(14*pi*np.clip((d-4)/70,0,1)))**.75
        shoulder=np.interp(d,[0,6,75,95,120,177,212,d[-1]-24,d[-1]-13,d[-1]],
                            [1,0,0,4,5,4,0,0,4.7,4.7])
        hollow('duct',path,(40.1+4.5*ribs)[:,None,None],
               (44+6*ribs+shoulder)[:,None,None],HOSE,G,32)
        lathe_x('band',(-326,0,Z),[(48.5,-6),(50.4,-6),(50.4,3.6),
                (48.5,3.6),(48.5,-6)],TIN,G,38)
        intake_band(cuff)
        # Distinct tapered front resonator, raised rolled lip and molded seam.
        # The breather branches on the long chamber stay on their existing pads.
        loft('chamber neck', [[(x,y,z) for x,y in rrect_(-403+k,-298-k,
             -275+k,-183-k,18)] for k,z in [(11,1054),(2,1061),(0,1084),
             (1,1100),(5,1111),(12,1119),(23,1123)]],BLACK,G)
        def shell(x,k):
            # Taper the outboard end, with the cap seam around the front.
            return [(x-.05*(y+225),y,z+.065*(y+225)) for y,z in
                    rrect_(-362+k,-157-k,1028+k,1118-k,13)]
        loft('resonator',[shell(x,k) for x,k in [(-449,11),(-447,4),
             (-443,1),(-437,1),(-436,-3),(-432,-3),(-430,0),(-379,1),
             (-373,3),(-369,6),(-367,11)]],BLACK,G)
        loft('cap seam',[shell(x,k) for x,k in [(-430,1),(-429,-1.5),
             (-425,-1.5),(-424,1)]],PLASTIC,G)
        box('molded rib',(-429,-245,1114),(-386,-235,1119.8),BLACK,G,1.8)
        plate('neck',(-266,-242,1083),(110,51,28),PLASTIC,10)
        plate('upper resonator',(-53,-244,1076),(354,59,47),BLACK,12)
        plate('resonator seam',(-53,-244,1081),(359,62,5),PLASTIC,2.15)
        for x in (-194,119):
            plate('mount',(x,-238,1070),(33,44,22),PLASTIC,7)
            lathe_v('boss',(x,-238,1083),[(4,0),(11.5,0),(11.5,20),(4,20)],DARK,G,18)
            bolt((x,-238,1103.2),6,'z',1,G,BOLT)
        import lc_vent
        lc_vent.duct()
