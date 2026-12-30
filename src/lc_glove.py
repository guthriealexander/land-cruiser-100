"""Passenger glove compartment, instrument-panel finish and service ports.

2006 U.S. RM0010U ATW / ATU / instrument panel components. EM0011U
InpaneL-P1, SRS-BE, ILL, TPWS. Trim and placement from LHD photos.
The door angle, clearances, wall thickness and damper path are estimates.
"""
import math
import numpy as np
from lc_lib import part,box,tube,loft,cut,pipe
from lc_mat import mat,BLACK,DARK,RUBBER,STEEL,SATIN,BRASS
from lc_frame import turn,rrect
from lc_engine import BOLT
from lc_engine_plugs import connector
from lc_connectors import SHELL
from lc_seat_heater_unit import screw
import lc_controls as ctl
import lc_srs as srs
from lc_heating import bend
X,Y,Z=np.eye(3)
P=lambda *v:np.array(v,float)
G='Cabin'
A='Instrument panel'
M='Glove box'
D='Glove compartment door'
L='Lower No.2 panel'
C='Instrument panel under cover No.1'
B='Glove compartment door damper'
S='Glove compartment damper cord'
F='Glove box lamp'
SW='Tire pressure warning select switch'
W='Lamp wire'
LINING=mat('Glove box lining',(49,46,42),0,.93)
VEL=mat('Glove compartment flock',(56,52,47),0,.99)
CORD=mat('Damper cord',(185,151,89),.05,.68)
KBL=mat('Lock inset',(73,64,51),.05,.51)
LENS=mat('Glove box diffuser',(238,220,177),.1,.51,.24,.82)
BLUE=mat('Glove lamp plug',(51,101,152),0,.59)
PIVOT=(1027,0,875)
HINGE=(-530,-277)
STOP=(989,-243,1018)
END=(1030,-243,946)
ANGLE=52
N={'G3':(972,-512,1012),'T28':(972,-441,991),'A27':(1002,-361,996),
   **srs.CENTER_ENDS}
def wiring(nodes,segments):
    nodes.update(N)
    segments.extend([(W,2.5,'IQ2',[],'T28'),(W,2.45,'IQ2',[],'G3'),
                     ('Dash wire',3.2,'DC',[],'A27'),('Dash wire',3.4,'DC',[],'C26'),
                     ('Floor No.1 wire',3.4,'STM',[],'C25'),
                     ('Floor No.2 wire',3.4,'STO',[],'C27')])

def front_x(z):
    return float(np.interp(z,[867,878,904,956,995,1025,1036],[1047,1050,1056,1070,1076,1078,1077]))
def liner(dash):
    # The opening in the lower pad is real. The tapered side liners
    # sit outside both the moving tray and the damper clip.
    import lc_footwell
    lc_footwell.passenger_finish(dash)
    for y,sg in ((-584,-1),(-231,1)):
        def surf(t,z):
            xx=float(np.interp(z,[872,899,954,999,1035],[1004,929,1005,1051,1070]))
            return ((1-t)*xx+t*(front_x(z)-3),y-sg*max(0,z-976)*.08,z)
        loft('cheek',[[surf(t,z) for t in (0.,1.)] for z in (872,899,954,999,1035)],
             dash,G,closed=False,caps=False,sharp=45)
        loft('seam',[[surf(1,z),np.array(surf(1,z))-sg*Y*2.2-X*1.5]
            for z in (872,888,904,956,995,1025,1035)],LINING,G,closed=False,caps=False)
    # Fixed bar behind the bottom return. It carries the damper but
    # remains on the pad when the box is taken off for service.
    loft('support',[[(x,y,z)for x,z in ((951,855),(963,852),(1014,854),(1018,860),
                  (1011,867),(955,867),(951,864))]for y in (-585,-231)],dash,G)
    box('support lining',(962,-573,866.5),(1003,-239,868.1),LINING,G,.75)
    for y in HINGE:
        box('lug',(992,y-19,862),(1019,y+19,878),BLACK,G,3)
        turn('pin',(1027,y,875),Y,[(-21,.1),(-21,2.9),(21,2.9),(21,.1)],STEEL,18)
        for sg in (-1,1):
            turn('lug',(1027,y+sg*17,875),sg*Y,[(-3,3.1),(-3,7.5),(4,7.5),(4,3.1)],DARK,20)
            box('side',(1013,y+sg*17-2,871),(1026,y+sg*17+2,879),DARK,G,1.7)
    # A black reveal right across the gap keeps carpet out of view
    # with the door in place without closing the service aperture.
    box('upper return',(1022,-572,1032),(1069,-231,1037),LINING,G,1)
    for y,sg in ((-584,-1),(-231,1)):
        loft('reveal',[[(front_x(z)-dx,y+sg*u-sg*max(0,z-974)*.08,z)
                 for dx,u in ((5,1),(5,-2),(11,-2),(17,1))]
               for z in (879,904,956,995,1025,1034)],LINING,G,sharp=42)
    for y in (-577,-235):
        box('bumper',(1033,y-2,965),(1041,y+2,973),RUBBER,G,1.6)

def door(dash):
    with part(D,A,'traced',32,'Two screws, then release the damper clip',out=(1,0,-.3)):
        # Softly crowned pad over a molded bin. The upper edge follows
        # the taper of the dark dashboard above it.
        buf=[]
        for z in (868,871,878,889,904,927,956,979,995,1011,1025,1029,1030.5):
            x=front_x(z)
            y0=-578+max(0,z-978)*.111
            y1=-237-max(0,z-976)*.062
            k=2.8 if z in (868,1030.5) else .6 if z in (871,1029) else 0
            buf.append([(x+dd,y,z)for dd,y in (
                  (-10,y0+k),(-5-k,y0+k),(-2.8-k,y0+4),(-.6-k,y0+61),
                  (.2-k,-445),(.2-k,-372),(-.8-k,y1-51),(-3-k,y1-4),
                  (-5-k,y1-k),(-9,y1-k),(-11,y1-6),(-11,y0+6))])
        loft('pad',buf,dash,G,sharp=42)
        cut(box('handle recess',(1052,-453,972),(1090,-365,1011),BLACK,G,4))
        # The cover, paddle and key cylinder are distinct service parts.
        box('handle pocket',(1058,-453.6,971.8),(1065.7,-364.4,1011.2),KBL,G,3)
        box('finger well',(1064,-450,975),(1068,-369,997),BLACK,G,3)
        box('seat',(1064,-450,997),(1068,-368,1008),KBL,G,2)
        p=P(1077,-436,994)
        with part('Glove compartment lock cover',A,'estimated',32,out=X,move=D):
            bezel=box('key bezel',(1068.15,-450,977),(1077,-422,1008),dash,G,2.55)
            cut(tube('cylinder seat',[p-11*X,p+4*X],10.4,BLACK,G,36),[bezel])
            for y in (-448,-424):
                box('catch',(1066.1,y-.7,979),(1070,y+.7,986),KBL,G,.57)
        with part('Glove compartment lock handle',A,'estimated',32,out=X,move=D):
            box('lever',(1068.15,-420.7,985),(1078,-369,1008),dash,G,3)
            for i in range(3):
                box('grip',(1070,-414,984.8-i*.92),(1075,-375,985.13-i*.92),KBL,G,.38)
            turn('pivot',(1071,-420,1003),Y,[(-.8,.1),(-.8,1.9),(51.8,1.9),(51.8,.1)],KBL,12)
        with part('Glove compartment lock cylinder',A,'estimated',32,out=X,
                  move=D+'; Glove compartment lock cover'):
            turn('barrel',p,X,[(-21,.1),(-21,8.5),(-2,8.5),(-1,10),(1,10),(2,8.6),
                 (2,7.8),(2.6,7.6),(2.6,.1)],SATIN,36)
            turn('lock face',p,X,[(2.62,.1),(2.62,5.6),(3,5.6),(3,.1)],BOLT,24)
            box('keyway',p+[2.92,-.92,-4.85],p+[3.25,.92,4.85],BLACK,G,.25)
        # Bore the inside lining once its walls have been created.
        # Black backing and bin. Leave the opening above the rim clear.
        rim=[(1032,886),(1037,888),(1058,944),(1055,959),(1046,958),
             (1033,955),(1003,950),(981,942),(973,933),(969,898),(979,887)]
        for y0 in (-562,-259):
            loft('side', [[(x,y,z) for x,z in rim] for y in (y0,y0+3.8)],LINING,G,sharp=46)
            loft('rim', [[(x,y,z) for x,z in ((1055,957),(1046,958),(1033,955),
                     (1003,950),(981,942),(973,933),(970,913),(974,913),(978,931),(984,939),
                     (1006,946),(1035,951),(1046,954),(1055,954))]
                     for y in (y0-1.4,y0+5.2)],DARK,G,sharp=46)
        loft('bin', [[(x,y,z) for x,z in ((973,933),(969,898),(979,887),(1032,886),
             (1058,944),(1055,948),(1028,891),(981,892),(974,901),(978,933))]
             for y in (-562,-255)],LINING,G,sharp=42)
        # Return at the top of the back wall clears the selector as
        # the box swings up to the lower edge of the finish panel.
        loft('bin lip',[[(xx,yy,zz) for xx,zz in ((973,930),(973,941),
              (978,948),(989,952),(991,949),(982,945),(978,938),(978,930))]
              for yy in (-559,-258)],LINING,G)
        loft('mat',[[(x,y,z) for x,z in ((981,892),(1029,891),(1029,892.6),(981,893.6))]
             for y in (-557,-260)],VEL,G)
        loft('inside face',[[(front_x(z)-k,y,z) for z,k in ((887,14),(942,14),(972,14),
             (1026,14),(1027,19),(966,19),(941,20),(887,17))] for y in (-569,-246)],LINING,G)
        box('latch shell',(1044,-423,989),(1064,-389,1024),BLACK,G,3)
        for y in (-420,-393):
            box('rib',(1040,y,999),(1047,y+2,1022),STEEL,G,1)
        for y in HINGE:
            turn('hinge sleeve',(1027,y,875),Y,[(-13,3.25),(-13,7.25),(13,7.25),(13,3.25)],BLACK,22)
            loft('rib',[[(x,t,z) for x,z in ((1031,882),(1031,873),(1033,867.8),(1040,867.8),(1041,877),
                 (1043,891),(1034,889))] for t in (y-9,y+9)],DARK,G)
            screw(P(1037,y,867.8),-Z)
        # The cord hooks to a post on the left side of the box.
        turn('post',END,Y,[(-16,.1),(-16,5),(-2,5),(-1,3),(4,3),(4,5),(6,5),(6,.1)],BLACK,16)
        box('pad',(1024,-261,937),(1036,-255,951),BLACK,G,1.6)
        turn('clip',END,Y,[(-1,3),(-1,5),(2,6),(3,6),(3,3)],BRASS,12)

        cut(tube('cylinder bore',[p-29*X,p-X],8.92,BLACK,G,36))

def damper():
    # The cylinder stays on the panel. Only the exposed string changes
    # length. The spring and piston reside inside the damper.
    with part(B,A,'estimated',32,'Two screws on the instrument panel',out=X,move=D):
        d=P(.06,0,.998)
        d/=np.linalg.norm(d)
        p=P(*STOP)
        turn('body',p,d,[(-100,.1),(-100,7.8),(-98,9),(-5,9),(-5,10.2),
             (-1,10.2),(0,8),(0,2.1),(-3,2),(-3,.1)],BLACK,26)
        for dd in (-94,-22):
            c=p+dd*d
            turn('boss',c,Y,[(-3,2),(-3,6),(8,6),(10,5),(10,2)],DARK,14)
            box('foot',c+[-4,6,-4],c+[6,11.85,5],BLACK,G,1.3)
            screw(c-4*Y,-Y)
    with part(S,A,'estimated',34,'Clip onto the post on the left wall of the glove box',out=X,
              strut=[STOP,END]):
        tube('cord',[STOP,END],1.3,CORD,G,10)

def fixed_panel():
    with part(L,A,'estimated',32,'Three screws. Free the lamp and switch connectors.',out=X,
              move=D+'; '+C):
        # Access panel opening, selector and lamp. The service plug
        # remains immediately behind the small left removable cover.
        box('finish',(1013,-571,966),(1022,-251,1032),LINING,G,3.5)
        for y0,y1,z0,z1 in ((-364,-273,971,1027),(-455,-427,973,1009),
                          (-531,-493,1003,1021),(-397,-356,965,982)):
            cut(box('opening',(1005,y0,z0),(1025,y1,z1),BLACK,G,2.8))
        for y in (-568,-478,-370,-255):
            box('reinforcement',(1006,y-1,974),(1015,y+1,1029),LINING,G,.7)
        for y in (-552,-409,-263):
            turn('escutcheon',(1022,y,1019),X,[(-1,2),(-1,6.8),(1.5,6),(2,5),(2,2)],LINING,20)
            screw(P(1024,y,1019),X)
        # U-shaped striker with fixing plate above the latch.
        for y in (-420,-398):
            box('pad',(1021.5,y-5,998),(1024,y+5,1008),DARK,G,1)
        pipe('striker',[(1023,-420,1004),(1034,-420,1004),(1034,-398,1004),
                         (1023,-398,1004)],2.85,SATIN,G,14,False,4)
        for y in (-549,-469,-379,-264):
            box('cover support',(1001,y-3,1027),(1021,y+3,1031.8),BLACK,G,1)
    with part(C,A,'estimated',32,'A27 is retained in this cover. Observe the SRS precautions.',
              out=X,move=D):
        box('retainer',(1012.8,-363,972),(1021.4,-274,1026),DARK,G,3)
        box('panel',(1021,-362,973),(1022,-275,1025),LINING,G,.5)
        for z in (984,1009):
            box('guide',(1007.5,-350,z),(1013,-296,z+1.5),BLACK,G,.6)
        box('tab',(1022,-329,973),(1022.5,-310,975),DARK,G,.25)
    # Primary identification is at the device. Harness sides remain
    # attached to the lamp wire, including their individual conductors.
    with part(SW,A,'estimated',32,'Clips and connector T28',out=X,move=D):
        y,z=-441,991
        box('switch',(1005,y-12,z-16),(1023,y+12,z+16),BLACK,G,2)
        box('selector bezel',(1022.1,y-15,z-19),(1025.2,y+15,z+19),ctl.PRINT,G,2)
        for dz,word in ((14,'MAIN'),(8.8,'2nd')):
            ctl.label(word,(1025.5,y-2,z+dz),3.55,15.2)
            box('index',(1025.2,y+8,z+dz-1),(1025.6,y+11,z+dz+1),ctl.INK,G,.15)
        p=P(1025,y,z-2.6)
        turn('boss',p,X,[(0,5.8),(0,7),(1.4,7),(1.4,5.8)],DARK,26)
        turn('select button',p,X,[(0,.1),(0,5.7),(5,5.7),(6,5.1),(6,.1)],BLACK,26)
        ctl.label('TP',(1025.5,y,z-13),3.25,13)
        connector('T28',W,(998,y,z),-Y,Z,N['T28'],16,12,{1:'W-B',2:'G'},10,.95,insert_color=SHELL)
    with part(F,A,'estimated',32,'Retaining tabs and G3',out=X,move=D):
        y,z=-512,1012
        box('housing',(1005,y-17,z-8),(1023,y+17,z+8),BLACK,G,2)
        box('rim',(1022,y-20,z-10),(1025,y+20,z+10),DARK,G,1.2)
        box('lens',(1024,y-18,z-8),(1026,y+17,z+7),LENS,G,.94)
        for j in range(6):
            box('prism',(1026,y+2+j*2,z-6),(1026.7,y+2.7+j*2,z+5),LENS,G,.27)
        turn('plunger',(1026,y-6,z),X,[(-1,.1),(-1,4),(3,4),(3,2.6),(18,2.6),
             (19,1.9),(19,.1)],BLACK,17)
        connector('G3',W,(998,y,z),-Y,Z,N['G3'],17,10,{1:'W-B',2:'G'},11,.88,insert_color=BLUE)

def airbag_tail():
    # EM0011U SRS-BE p.2. Two separate squibs and a secondary latch.
    # Illustrative closed connectors only. Do not probe the airbag.
    path=[(875,-254,1127),(884,-258,1125),(899,-263,1110),(899,-270,1061),
          (900,-288,1037),(941,-291,1031),(979,-290,1028),
          (1002,-288,1021),(1002,-288,996),(1002,-319,996)]
    tube('yellow jacket',bend(path,12),3.6,srs.LOCK,G,12,transport=True)
    box('coupler',(993,-327,988),(1010,-312,1005),srs.LOCK,G,2)
    box('secondary latch',(996,-323,1004),(1006,-316,1006),srs.CLIP,G,.75)
    connector('A27','Dash wire',(1002,-333,996),X,Z,N['A27'],16.5,12.5,
              {1:'Y-R',2:'Y-G',3:'Y-GR',4:'Y-P'},10,.98,insert_color=srs.LOCK,wells=True)

def assembly(dash):
    door(dash)
    fixed_panel()
    damper()
