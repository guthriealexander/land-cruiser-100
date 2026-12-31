"""2006 U.S. radiator, body attachments and recovery bottle.

RM000000V2J003X / V2H003X, U.S. EPC 16-03, DI-3 F/G and photos.
The stamped profiles, port positions, rubber compression and section
through the cap are illustrative. The core is shown as a fin pack.
Neither its tube count nor the oil cooler internals are specified here.
"""
import math
import numpy as np
from lc_engine import WHITE, BOLT, YEL
from lc_lib import part, box, loft, lathe_v, bolt, tube, cut
from lc_frame import turn, rrect
from lc_mat import mat, BLACK, STEEL, RUBBER
from lc_points import RAD
import lc_bay_detail as detail
import lc_front_coolers as coolers

G='Cooling'
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
BLACKOX=mat('Tank supports',(46,47,46),.49,.44)
FIN=mat('Corrugated fins',(126,127,126),.77,.59)
PACK=mat('Packed fins',(79,80,78),.61,.68)
SEAL=mat('Drain plug packing',(42,37,33),0,.81)
NYLON=mat('Coolant plug nylon',(210,202,183),.06,.47)

def cut_pair(solid):
    for tool in solid:cut(tool)

def body():
    # F is a through bolt location. The lower G is one of the
    # horizontal holes for the No.1 stay, below the removable No.3.
    x,y,z=RAD['F']
    cut_pair(box('access',(-630,y-19,z-23),(x-2,y+23,z+23),STEEL,G,4,True))
    cut_pair(box('relief',(x,y-21,z-23),(-554,y+22,z+23),STEEL,G,4,True))
    cut_pair(tube('F',[(x-14,y,z),(x+14,y,z)],6,STEEL,G,24,True))
    x,y,z=RAD['G']
    cut_pair(tube('G',[(x-8,y,z),(x+16,y,z)],4.5,STEEL,G,18,True))

def tank():
    with part('Radiator',G,'estimated',30,out=Z,
              move='Fan shroud; Radiator hose, upper; Radiator hose, lower; Transmission oil cooler hose, to radiator; Transmission oil cooler hose, from radiator'):
        box('fin pack',(-588,-362,600),(-556,362,1000),PACK,G)
        for y in np.arange(-357,358,9.4):
            # Flat tubes stand vertically between the two headers.
            for x in (-588,-556):
                box('tube face',(x-.72,y-.85,600),(x+.72,y+.85,1000),FIN,G)
        for z in np.arange(604,997,4.3):
            for x in (-588,-556):
                box('edge',(x-.4,-362,z),(x+.4,362,z+.63),FIN,G)
        for z in (600,998):
            box('lock plate',(-600,-376.2,z-2.5),(-546,376.2,z+2.5),coolers.PL,G,1)
        box('upper tank',(-598,-373.83,998),(-548,373.83,1030),BLACK,G,10)
        box('lower tank',(-598,-373.83,556.12),(-548,373.83,602),BLACK,G,9)
        cut(tube('neck bore',[(-573,-85,1009),(-573,-85,1075)],13,BLACK,G,32))
        for y,z,r in ((300,1020,17.6),(-290,579,18.5)):
            # The upper inlet is raised slightly above the crown.
            turn('reinforcement',(-548,y,z),X,[(-32,.1),(-32,r),(-27,r+3),
                 (-7,r+3),(2,r+2),(4,r), (4,.1)],BLACK,32)
            cut(tube('port',[(-568,y,z),(-540,y,z)],r-2,BLACK,G,32))
        for y,z,r in ((300,1020,17.6),(-290,579,18.5)):
            turn('neck',(-548,y,z),X,[(-1,r-2),(-1,r),(22,r),(24,r+.65),
                 (27,r+.8),(30,r),(30,r-2)],BLACK,32)
        neck=(-573,-85,1030)
        turn('filler neck',neck,Z,[(0,13),(0,18),(5,18),(11,20),(25,20),
             (25,24),(29,24),(29,17),(10,17),(7,16.5),(7,13)],BLACK,32)
        cut(tube('vent',[(-573,-98,1051),(-573,-110,1051)],3,BLACK,G,16))
        turn('vent tube',(-573,-104,1051),(0,-1,0),[(0,3),(0,4.1),
             (17,4.1),(18,4.7),(21,4.2),(21,3)],BLACK,18)
        # Drain spigot and screw boss are part of the tank.
        turn('plug seat',(-548,-93,573),X,[(-4,6.7),(-4,12),(7,12),
             (10,10.8),(10,7.1),(1,7.1),(0,6.7)],BLACK,24)
        turn('outlet',(-545,-93,566),(0,0,-1),[(0,3.1),(0,6),(8,6),
             (11,5.25),(20,5.25),(21,5.8),(23,5.35),(23,3.1)],BLACK,18)
        coolers.tank()
        detail.radiator_ears()

    with part('Radiator drain cock',G,'estimated',40,out=X):
        p=(-548,-93,573)
        turn('tap',p,X,[(-16,.1),(-16,4.6),(-15,5.1),(-13,5.1),(-13,3.9),
             (-10,3.9),(-10,5.1),(-5,5.1),(-4,6.35),(10,6.35),
             (10,9.5),(13,9.5),(15,6.7),(15,.1)],NYLON,22)
        for i in range(6):
            j=i*2.05
            turn('thread',p,X,[(j-3,6.3),(j-2.25,7.1),(j-1.8,6.3)],NYLON,20)
        loft('wing', [[(x,y-93,z+573) for y,z in rrect(-w,w,-t,t,1.5)]
              for x,w,t in ((-535,15,2.8),(-531,15.5,2.4),(-525,11,1.9))],NYLON,G)
    with part('Radiator drain cock packing',G,'estimated',40,out=X,move='Radiator drain cock'):
        theta=np.linspace(0,math.tau,11)
        turn('packing',(-559.5,-93,573),X,[(1.24*math.cos(t),5.15+1.25*math.sin(t)) for t in theta],SEAL,24)

def cap():
    with part('Radiator cap',G,'estimated',40,'turn only when cold','',Z):
        detail.pressure_cap()
        p=(-573,-85,1030)
        turn('shell',p,Z,[(32,.1),(32,24.6),(25,24.6),(25,26.4),
             (35,26.4),(40,20),(40,.1)],STEEL,32)
        for s in (-1,1):
            y=-85+30*s
            box('ear',(-581,y-9,1060),(-565,y+9,1065),STEEL,G,2.1)
            box('keeper',(-579,y-2*s-4.5,1053.5),(-567,y-2*s+4.5,1056),STEEL,G,1)
            box('fold',(-579,y+3*s-2,1054.5),(-567,y+3*s+2,1061),STEEL,G,1)
        lathe_v('label',p,[(.1,40.8),(19,40.8),(19,40),(.1,40)],YEL,G,30)
        turn('rim seal',p,Z,[(29,15.6),(29,23.3),(31.9,23.3),(31.9,15.6)],RUBBER,32)
        turn('pressure valve',p,Z,[(9.4,4),(9.4,15.6),(12.6,15.6),(13.2,11),(13.2,4)],BOLT,28)
        turn('seal',p,Z,[(7,3.6),(7,16),(9.4,16),(9.4,3.6)],RUBBER,32)
        turn('vacuum valve',p,Z,[(4,.1),(4,9),(6,11),(7,11),(7,3),(26,3),(26,.1)],STEEL,24)
        t=np.linspace(0,math.tau*4.3,91)
        tube('spring',[(p[0]+9*math.cos(a),p[1]+9*math.sin(a),1043+a*.68)
             for a in t],1.24,STEEL,G,9,transport=True)

def supports():
    x,y,z=RAD['F']
    _,by,bz=RAD['G']
    ax=-550
    def sheet(n,lo,hi,m=BLACKOX,bevel=1.0):
        box(n,lo,hi,m,G,bevel,True)
    def b(p,d,a='+'):
        bolt(p,8,d,-1 if a=='-' else 1,G,BOLT,'nut' if d=='y' or a=='n' else 'bolt',True)
    with part('Radiator side plate',G,'traced',30,out=Y,move='Radiator lower bracket'):
        prof=((-594,365),(-594,378),(-591,382),(-553,382),(-550,378),(-550,365),
              (-552,365),(-552,377),(-554,380),(-590,380),(-592,377),(-592,365))
        # Relieve the return lips where the lock plates crimp onto
        # the tanks. Maintain the continuous back of the channel.
        loft('side channel',[[(a,b if b>365 else lip,h) for a,b in prof]
            for h,lip in ((599,376.6),(603,376.6),(608,365),(990,365),
                          (995.1,376.6),(1001.35,376.6))],BLACKOX,G,mirror=True)
        # The RH shroud tab registers on a cutout on the rear lip.
        cut(box('shroud tab relief',(-553,362,795.18),(-547,376.12,822.82),BLACKOX,G,0,'R')[0])
        for h in (639,788):
            sheet('rib',(-580,381,h),(-572,384,h+(69 if h<752 else 145)),BLACKOX,1.3)
        sheet('top flange',(-594,374,1000.74),(-550,382,1026))
        sheet('base flange',(-594,347,553),(-550,382,556))
        sheet('foot',(-594,378,554),(-550,382,601))
        for a in (-586,-558):
            b((a,360,553),'z','-')
        for a in (-588,-557):
            bolt((a,382,1012),8,'y',1,G,BOLT,'bolt',True)
        # The mounting eye is in the plate above the lower bracket.
        sheet('tab',(-575,379,968),(-572,411,1002))
        cut_pair(tube('rubber seat',[(-578,y,z),(-570,y,z)],13.4,BLACKOX,G,28,True))
        turn('upper eye',(-575,y,z),X,[(0,13.4),(0,20),(3,20),(3,13.4)],BLACKOX,28,True)

    with part('Radiator upper insulator',G,'estimated',26,out=X):
        p=(-575,y,z)
        turn('isolator',p,X,[(-10,6.8),(-10,16.8),(-7,18),(0,18),(0,13.4),
               (3,13.4),(3,18),(10,18),(12,17),(12,6.8)],RUBBER,28,True)
        for j in range(6):
            a=math.tau*j/6
            tube('web',[(-572,y+17*math.sin(a),z+17*math.cos(a)),
                 (-564,y+17*math.sin(a),z+17*math.cos(a))],2,RUBBER,G,10,True)
    with part('Radiator upper collar',G,'estimated',26,out=X):
        turn('collar',(-575,y,z),X,[(-24,.1),(-24,4),(-10,4),(-10,6.7),
              (12,6.7),(12,18.5),(14,18.5),(14,9),(16,9),(16,.1)],BOLT,28,True)
        bolt((x-2,y,z),8,'x',-1,G,BOLT,'nut',True)

    with part('Radiator lower body stay',G,'estimated',32,out=X):
        sheet('stay',(-575,394,688),(-571,427,756))
        sheet('shelf',(-572,394,687),(-529,427,691))
        sheet('captive boss',(ax-9,by-9,681),(ax+9,by+9,687))
        for j in (394,424):
            loft('rib', [[(a,k,h) for a,h in ((-573,689),(-534,689),(-573,714))]
                         for k in (j,j+3)],BLACKOX,G,mirror=True)
        for h in (bz,bz+23):
            b((-571,by,h),'x')

    with part('Radiator lower bracket',G,'traced',32,out=Y):
        sheet('plate',(-585,383,703),(-542,387,767))
        sheet('base',(-569,383,701),(-532,430,705))
        for j in (-570,-534):
            loft('rib', [[(k,a,h) for a,h in ((383,702),(423,702),(394,717),(383,754))]
                        for k in (j,j+2.6)],BLACKOX,G,mirror=True)
        cut_pair(tube('cushion bore',[(ax,by,695),(ax,by,711)],12,BLACKOX,G,24,True))
        for a,h in ((-571,730),(-557,754)):
            b((a,387,h),'y')
            tube('pin',[(a,382,h),(a,397,h)],3.9,BOLT,G,14,True)
    with part('Radiator lower insulator',G,'estimated',32,out=Z):
        turn('lower rubber',(ax,by,701),Z,[(-10,6),(-10,14.5),(-8,16),
             (0,16),(0,11.9),(4,11.9),(4,16),(12,16),(14,14.5),(14,6)],RUBBER,28,True)
    with part('Radiator lower collar',G,'estimated',32,out=Z):
        turn('collar',(ax,by,701),Z,[(-10,4.2),(-10,5.8),(14,5.8),(14,17),
              (16,17),(16,4.2)],BOLT,24,True)
        b((ax,by,717),'z')
        tube('shank',[(ax,by,683),(ax,by,717)],3.95,BOLT,G,14,True)

def bottle_support():
    for yy,z in ((-382,975),(-284,963)):
        box('boss',(-549,yy-10,z-10),(-534,yy+10,z+10),BLACK,G,3)
        box('upper stay',(-546,min(-340,yy),z-6),(-538,max(-340,yy),z+6),BLACK,G,2)
    turn('base socket',(-508,-349,867),Z,[(0,10.4),(0,15),(9,15),(9,10.4)],BLACK,24)
    box('seat',(-541,-356,867),(-520,-342,875),BLACK,G,2)

def bottle():
    p=(-508,-349,867)
    with part('Radiator reserve tank',G,'traced',40,out=Z):
        # Upper body is wider on the inboard side, with a lower peg.
        rows=((883,-318,7),(891,-311,0),(933,-311,0),(954,-295,0),
              (1019,-295,0),(1034,-295,10))
        loft('bottle',[[(a,b,z) for a,b in rrect(-532+k,-469-k,-374+k,y-k,10)]
               for z,y,k in rows],WHITE,G)
        for y,z,edge in ((-382,975,-358),(-284,963,-324)):
            turn('eye',(-534,y,z),X,[(0,4.8),(0,11),(7,11),(7,4.8)],WHITE,22)
            box('tab',(-534,min(y,edge),z-8),(-527,max(y,edge),z+8),WHITE,G,2.3)
            bolt((-527,y,z),8,'x',1,G,BOLT)
        detail.levels('coolant',(-501,-336,1052))
        lathe_v('neck',(-501,-336,1033),[(.1,0),(19,0),(19,11),(.1,11)],WHITE,G,26)
        lathe_v('cover',(-501,-336,1044),[(.1,0),(24,0),(24,7),(7,9),(7,14),(.1,14)],BLACK,G,26)
        box('lug',(-508,-368,1045),(-494,-304,1050),BLACK,G,2)
        turn('peg',p,Z,[(-4,.1),(-4,6),(-2,7.1),(17,7.1),(17,.1)],WHITE,18)
    with part('Radiator reserve tank grommet',G,'estimated',40,out=Z):
        turn('grommet',p,Z,[(-3,7.2),(-3,11),(0,12),(0,10.3),(9,10.3),
             (9,14),(16,14),(16,7.2)],RUBBER,24)
