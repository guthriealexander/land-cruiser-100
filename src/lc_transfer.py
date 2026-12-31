"""HF2A. RM0010U transfer assembly, 8CX/8CZ, and 8CV/8CW unit plates.

Surface dimensions are for identification on the lc_drive shaft datums.
Use Toyota's service illustrations for fastener locations and sealant paths.
The motor has its own pigtail to the harness near the rear extension.
"""
import math
import numpy as np
from lc_drive import TI,CI,TO,TY,TQ,TZ,XO,TAU,P_,G,A,LE,Axis
from lc_lib import part,box,bolt,tube,loft,pipe,cut,fillet
from lc_frame import turn
from lc_a750 import hexhead,cylinder,RIB,CAST,PLATE,IRON,INS,TRUNK
from lc_mat import mat,STEEL,DARK,RUBBER,BLACK,SATIN,BRASS,ALLOY
from lc_engine import BOLT,HOSE
from lc_powertrain import TRANSFER, FRONT_OUT, REAR_OUT
X=P_(1,0,0)
Z=P_(0,0,1)
# V2. The angle is estimated from the shaft datums. Two crossed
# helicals mesh at a pitch-center separation of 25.8 + 10.2 mm.
# Toyota 33481-60100 drives 33403-19595 at 12:32.
V2_ANGLE=math.asin(36/math.hypot(62,14))-math.atan2(14,62)
V2_HELIX=math.degrees(math.atan(25.8*32/(10.2*12)))
V2_D=LE*math.cos(V2_ANGLE)-Z*math.sin(V2_ANGLE)
V2_UP=LE*math.sin(V2_ANGLE)+Z*math.cos(V2_ANGLE)
V2_SEAT=P_(1222,-128,556)+V2_D*3.2
V2_GEAR=TO.p(1222,36,V2_ANGLE)
V2_DEPTH=float(np.linalg.norm(V2_SEAT-V2_GEAR))
# Common boss and switch locations. Keep the L gland clear of the sloping
# tunnel return and the two switch bodies separate on the rear casting.
RANGE_SEATS=(P_(1147,-166,652),P_(1147,-133,640))
CAST2=mat('Transfer rear casting',(129,135,132),.72,.43)
DUST=mat('Output deflector',(85,87,84),.69,.52)
FIPG=mat('Transfer joint',(81,68,61),.12,.56)
def unit(v):
    return v/np.linalg.norm(v)
def rib(ax,levels,w,r=3.1,m=RIB):
    loft('web',[[ax.p(a,b+h,w+k*r/b)
          for k,h in [(-1,-3),(-.85,d-1),(-.52,d),(.52,d),(.85,d-1),(1,-3)]]
          for a,b,d in levels],m,G,sharp=28)
def band(ax,t,r,w,h=7,m=CAST2):
    prof=[(t,r-4),(t,r+h-1),(t+min(1,w/3),r+h),(t+w-min(1,w/3),r+h),
          (t+w,r+h-1),(t+w,r-4)]
    # At the joint only the exposed arcs of each lobe have a flange.
    # A complete ring here intersects the adjacent gear.
    if 1059 <= t <= 1071:
        ranges={CI:[(-1.18,-.19),(1.97,3.73)],TI:[(-1.12,3.32)],
                TO:[(1.98,6.48)]}[ax]
        for a,b in ranges:
            loft('joint flange',[[ax.p(x,q,u) for x,q in prof]
                 for u in np.linspace(a,b,int(14*(b-a))+2)],m,G,sharp=29)
    else:ax.ring(prof,m,52)
def perimeter(ax,t,r,angles,d,sz=12,n=16):
    for w in angles:
        p=ax.p(t,r,w)
        cylinder('ear',p-d*n,d,.77*sz,n,CAST,14)
        hexhead(p,d,sz,.54*sz)
def shell():
    # Keep a continuous bore through the front annulus. The previous
    # capped loft had two solid end discs in the output shaft.
    TI.ring([(XO,45),(XO,122),(XO+14,122),(XO+40,108),(1067,95),
             (1080,93),(1087,78),(1087,59),(1079,59),(1072,85),
             (XO+42,100),(XO+16,112),(XO+6,64),(XO+6,45)],CAST,56)
    CI.ring([(1026,16),(1026,72),(1034,80),(1126,78),
             (1136,66),(1136,16),(1129,16),(1129,54),
             (1120,72),(1040,74),(1032,66),(1032,16)],CAST,52)
    TO.ring([(1019,74),(1019,86),(1030,91),(1066,92),(1077,94),
             (1130,93),(1138,90),(1138,81),(1034,81),(1024,77)],CAST,56)
    # Clear all three actual cavities in each overlapping piece. Cutters
    # are closed solids. The disconnected side faces never cap a shaft.
    def bore(ax,pr):
        cut(ax.ring([(pr[0][0],.1)]+pr+[(pr[-1][0],.1)],CAST,52,False))
    bore(TI,[(XO+7,63),(XO+16,111),(XO+42,99),(1072,84),(1080,55)])
    bore(CI,[(1032.5,65),(1040,73.7),(1120,71.8),(1129.5,59)])
    bore(TO,[(1010,62),(1026,75.8),(1034,80.7),(1150,80.6)])
    # Six adapter fasteners, distinct from the eight on the gearbox.
    perimeter(TI,XO+18,117,[.25,1.28,2.28,3.28,4.33,5.43],X,15,18)
    band(TI,XO+1,121,10,6)
    for w in (.17,.63,1.13,1.58,2.02,2.5,3,4.65,5.26,5.69):
        rib(TI,[(XO+11,122,5),(XO+40,107,11),(1052,97,9),(1071,93,4)],w)
    for ax,t,r in ((TO,1060,92),(CI,1060,79),(TI,1060,96)):
        band(ax,t,r,8,7)
        band(ax,t+8, r,1.9,7,FIPG)
        band(ax,t+9.9,r,7,7)
    # The heavy casting tapers toward the extension housings. Keep
    # intermediate webs external to the gears.
    for s in (-1,1):
        for x in (1040,1064,1074):
            q=np.array([0,-.435,.9])*s
            a=TI.p(x)+q*95;b=CI.p(x)+q*74;c=TO.p(x)+q*87
            tube('casting',[a,b,c],6 if x==1040 else 9,CAST,G,9)
    for ax,r,ang in ((TO,95,[-.59,-1.43,-2.48,2.83]),(TI,99,[.12,1.11,2.21]),
                    (CI,82,[2.8])):
        perimeter(ax,1082,r,ang,X,12,26)
    for w in (2.16,2.55,3.01,-.65,-.92,-1.79,-2.15,-2.79):
        rib(TO,[(1020,86,5),(1041,91,8),(1061,92,4)],w,3.8)
        rib(TO,[(1076,93,5),(1102,93,6),(1138,90,9)],w,3.8)
    for a in (.52,1.68,2.8,4.32,5.48):
        p=CI.p(1133,58,a)
        cylinder('bearing seat',p-X*12,X,9,16,CAST2,12)
    band(CI,1129,67,8,4)
    CI.ring([(1134,16),(1134,44),(1138,42),(1140,36),(1140,16)],CAST2,36)
    # Rear oil strainer land, below the output bore (8CZ step 14).
    box('strainer seat',(1132,-212,457),(1138,-168,476),CAST,G,1.4)
    # Retained shaft, breather and shift bosses.
    p=TO.p(1097,90,.29)
    turn('pad',p-Z*5,Z,[(0,8.3),(0,14),(9,14),(9,8.3)],CAST,18)
    turn('shift seal',p+Z*4,Z,[(0,7.4),(0,12),(4,12),(4,7.4)],DARK,18)
    cut(cylinder('range shaft bore',p-Z*3,Z,7.4,18,CAST,24))
    p=P_(1065,-111,681)
    cylinder('detent seat',p-Z*26,Z,13,27,CAST)
    hexhead(p,Z,12,5)
    for n,c,d in PLUGS:
        cut(cylinder('port',c-d*24,d,9.4,32,CAST,22))
        turn('plug seat',c,d,[(-10,9.5),(-10,18),(-1,17),(0,16),(0,9.5)],CAST2,24)
    # Keep added ribs out of the idler sweep and the number one fork
    # shaft tunnel, as on the unfinished casting.
    bore(CI,[(1036,61),(1068,61),(1089,42),(1124,40)])
    cut(cylinder('fork cutter',P_(1034,TY+20,TQ+80),X,8.5,96,CAST,16))
    cut(box('actuator seat',(1018,-234,603.8),(1025,-144,662),CAST,G))
    cut(cylinder('fork clearance',P_(1064,TY+20,TQ+80),X,15.4,30,CAST,20))
    # Clear all added ribs and seat bosses from the carrier envelope.
    bore(TO,[(1118,64.7),(1132,64.7),(1146,64.7)])
    with part('Transfer case cover',A,'estimated',39,out=(1,0,0)):
        TI.ring([(1084,.1),(1084,57),(1087.1,57),(1087.1,65),(1090,65),(1092,54),(1103,48),
                 (1105,33),(1105,.1)],CAST2,40,False)
        for w in np.linspace(.32,.32+TAU,5,endpoint=False):
            p=TI.p(1087.1,62,w)
            cylinder('tab',p,X,10,5,CAST2,16)
            hexhead(p+X*5,X,12,6)
    with part('Transfer breather hose',A,'estimated',60,out=(0,0,1)):
        p=P_(1035,-44,716)
        cylinder('union',p-Z*10,Z,8,23,IRON,14)
        # Keep the vent high point at the firewall while the lower union
        # follows the transfer. Turn outboard around the rear adapter rib.
        cap=P_(534-TRANSFER,-34,850)
        pipe('vent',[p+Z*10,p+Z*27,(1012,-44,749),(967,-55,755),
                (947,-58,760),(927,-56,762),(910,-54,763),(850,-52,768),
                (792,-51,777),(738,-42,787),(685,-38,797),(604,-38,811),
                (550,-39,824),cap+Z],4.2,HOSE,G,10,False,20)
        cylinder('cap',cap,Z,8.5,13,STEEL)
def extensions():
    # The front and rear seals travel with their flanges. Extend the
    # casting necks only, retaining the fork, pump, bearing and V2 seats.
    f=FRONT_OUT-TRANSFER
    r=REAR_OUT-TRANSFER
    with part('Transfer front extension housing',A,'estimated',32,out=(-1,0,0),
           move='Center differential lock motor; Transfer front output shaft'):
        # Allow a narrow joint at the mating face of the two castings.
        # The actuator feet end on the same plane as the extension rim.
        face=1018.78
        TO.ring([(936+f,28),(936+f,46),(945+f,48),(973,61),(1010,66),(face,82),
                 (face,68),(1010,56),(973,54),(943+f,40),(943+f,28)],CAST2,48)
        band(TO,937+f,46,8,4)
        band(TO,1010,75,face-1010,8)
        for w in np.linspace(.55,5.73,9):
            rib(TO,[(943+f,47,4),(976,60,8),(997,63,8),(1012,69,8)],w,3.4)
        perimeter(TO,1008,78,[.83,1.91,2.86,3.85,4.89,5.52],-X,12,face-1008)
        TO.tube(935+f,943+f,26.7,39,RUBBER,40)
        # Reinforced mounting pad. Leave room for the locking fork.
        cut(box('actuator seat',(955,-234,609.9),(1026,-144,662),CAST,G))
        box('actuator pad',(971,-225,604),(face,-155,610),CAST,G,2.4)
        pads=[cylinder('pad lug',P_(x,y,588),Z,9,22,CAST) for x,y in ACT_BOLTS]
        cut(box('extension register',(face,-235,580),(1030,-145,611),CAST,G),pads)
        c=P_(950,-218,581)
        turn('switch seat',c,Z,[(0,6.85),(0,10),(16,12),(18.88,10),(18.88,6.85)],CAST,18)
        cut(loft('indicator bore',[[c+Z*d+6.68*(X*math.cos(w)+LE*math.sin(w))
            for w in np.linspace(0,TAU,20,endpoint=False)] for d in (5,24)],CAST,G))
        cut(cylinder('rail bore',P_(965,TY,TQ+54.5),X,7.4,61,CAST,16))
    with part('Transfer rear extension housing',A,'estimated',32,out=(1,0,0),
           move='Transfer ground cable; Transfer rear output flange; No.1 vehicle speed sensor'):
        TO.ring([(1138,82),(1138,93),(1149,94),(1156,85),(1187,76),
           (1193,69.5),(1199,61),(1212,60),(1243,53),(1259+r,45),(1261+r,43),(1261+r,31),
           (1251+r,28),(1251+r,40.5),(1213,52),(1199,55),(1193,65.5),(1184,72),
           (1150,76)],CAST2,56)
        band(TO,1138,94,10,7)
        band(TO,1210,60,6,3)
        band(TO,1250+r,46,7,4)
        TO.tube(1251+r,1259+r,26.6,40,RUBBER,42)
        for i,w in enumerate(np.linspace(.08,.08+TAU,12,endpoint=False)):
            # Interrupt the top web at the bearing shoulder to clear the
            # inboard rail. Keep the continuous oil gallery below the rib.
            a=[(1147,90,5),(1157,84,9),(1187,76,8)]
            b=[(1214,60,4),(1244,52,4),(1251+r,46,3)]
            if i==0:
                rib(TO,a+[(1193,69,2)],w,4.2)
                rib(TO,b,w,4.2)
            else:
                rib(TO,a+[(1199,61,3)]+b,w,4.2)
        perimeter(TO,1150,93,[.02,.8,1.53,2.31,3.07,3.8,4.41,5.12,5.73],X,12,12)
        for c in RANGE_SEATS:
            turn('cast switch boss',c,Z,[(-33,6.9),(-33,13),(-1,13),(-1,6.9)],CAST,18)
            turn('switch socket',c-Z*4,Z,[(0,7),(0,15),(3.4,14),(3.88,7)],RIB,18)
            cut(loft('switch bore',[[c+Z*d+6.7*(X*math.cos(w)+LE*math.sin(w))
                for w in np.linspace(0,TAU,20,endpoint=False)] for d in (-15,1)],CAST,G))
        p=V2_SEAT
        cut(cylinder('V2 bore',p-V2_D*45,V2_D,12.05,58,CAST,24))
        cut(cylinder('V2 spotface',p-V2_D*.3,V2_D,16.8,18.3,CAST,24))
        cut(cylinder('V2 ear seat',p-X*21.4-V2_D*.3,V2_D,11.15,22.3,CAST,20))
        turn('sender pad',p,V2_D,[(-19,12.1),(-19,16),(-3,17),(-.16,15),(-.16,12.1)],CAST,24)
        cylinder('sender tap',p-X*22-V2_D*11,V2_D,9,10.84,CAST,16)
        pump_boss()
        # RM0000018CV000X, rear extension. The body ground has
        # its own tap, separate from the perimeter fasteners.
        # Keep the ground lug on the large-diameter shoulder, ahead of
        # the inboard seat rail. The tunnel end stays with the body.
        lead=P_(1170,-204,635)
        turn('ground boss',lead,X,[(-18,4),(-18,13),(-10,12),
             (-1,11),(-.06,10.6),(-.06,4)],CAST2,24)
        for y in (-6,6):
            loft('ground boss web',[[lead+P_(x,y-j,z) for x,z in
                 ((-20,-14),(-.2,-14.5),(-.2,-4),(-20,6))]
                 for j in (-2.,2.)],RIB,G,sharp=32)
    with part('Transfer ground cable',A,'estimated',43,'bolt at the transfer',
              '',(1,0,0),'Transfer case protector'):
        turn('eye',lead,X,[(0,4.25),(0,10),(2.1,10),(2.1,4.25)],SATIN,24)
        box('tongue',lead+P_(0,-4,8),lead+P_(2.1,4,17),SATIN,G,.56)
        cylinder('lug barrel',lead+P_(3,0,15),Z,3.8,8.3,STEEL)
        for z in (16.4,20.6):
            cylinder('crimp',lead+P_(3,0,z),Z,4.06,1.05,SATIN)
        bolt(lead+X*2.1,8,'x',1,G,BOLT)
        # RM0000018ZD000X step 15 shows the transfer end. Show the
        # run back to the tunnel schematically. The concealed body
        # attachment, its hardware and its torque are not inferred.
        body=P_(1200-TRANSFER,-221,681)
        p=[lead+P_(3,0,22),lead+P_(3,0,27),lead+P_(0,-2,30),
           lead+P_(-7,-6,32),body+P_(6,5,-10),body+P_(-2,2,-8),body]
        pipe('ground',p,3.15,HOSE,G,12,False,4)
        tube('sleeve',p[-2:],4.4,TRUNK,G,14)
        turn('covered return',body+2.56*Z,unit(P_(-.455,0,-1)),
             [(0,.2),(0,7.1),(2.6,7.1),(4,5),(4,.2)],TRUNK,20)
    with part('Transfer oil strainer',A,'estimated',32,out=(1,0,0),
              move='Transfer rear extension housing'):
        strainer()
    with part('Transfer oil pump plate',A,'estimated',35,out=(1,0,0),
              move='Transfer rear extension housing; Transfer speedometer driven gear; Rear propeller shaft spider, front'):
        oil_plate()
    with part('Transfer oil pump cover',A,'estimated',35,out=(1,.65,-.45),
              move='Transfer rear extension housing; Transfer oil pump relief plug'):
        pump()
    with part('Transfer oil pump relief plug',A,'estimated',35,out=(1,0,.1),
              move='Transfer rear extension housing; Transfer wire'):
        relief()

# RM0000018DC000X, 8DE000X and Toyota 360353E. There are two
# distinct pockets on the same housing. The larger plate surrounds
# the rear output and the smaller cover aligns with the idler end.
# Shapes and angular registration are estimated. The pump and relief
# internals stay with their covers and have no flow or motion model.
RELIEF=P_(1178,-105,632)
def pump_boss():
    TO.tube(1209.3,1210.35,29.2,55.1,CAST,46)
    # The groove in the rear casting around the pump attaches the
    # cover to the same boss that carries the pressure relief valve.
    CI.ring([(1149.1,15.4),(1149.1,27),(1151,28),(1168,28),
             (1175,25),(1185,22),(1189,17),(1189,1),
             (1163.9,1),(1163.9,15.4)],CAST,38)
    p=RELIEF
    turn('relief bore',p,Z,[(-31,7.7),(-31,12),(-15,12),(-5,13),
         (-1,13),(0,11), (0,8.9),(-9.3,8.9),(-9.3,7.7)],CAST,28)
    turn('relief port',p,Z,[(-36,4),(-36,12),(-31.2,11),(-31.2,4)],CAST2,20)
    e=unit(TO.o-CI.o)
    side=np.cross(X,e)
    for s in (1,-1):
        c=CI.p(1155)
        tube('web',[c+18*e+s*13*side,c+22*e+s*18*side,c+33*e+s*18*side-X*3],
             4.8,RIB,G,10)
    # Keep the pump and its three screw heads clear of the wall
    # of the larger return casting over their full depth.
    def bore(name,t0,t1,r):
        cut(loft(name,[[CI.p(t,r,a) for a in np.linspace(0,TAU,36,endpoint=False)]
                       for t in (t0,t1)],CAST,G))
    bore('pump face',1135,1149.05,25.4)
    bore('rotor recess',1147,1163.68,15.3)
    cut(cylinder('recess',RELIEF,Z,13.8,18,CAST,26))
    cut(cylinder('relief drilling',RELIEF-Z*31.25,Z,7.7,29,CAST,24))

def oil_plate():
    # The plate locates on the rib behind the three ears. Distinguish
    # the curved passage and land from the separate pump cover.
    TO.ring([(1204,26.6),(1204,42),(1205,43),(1208,43),
             (1209.2,42),(1209.2,26.6)],CAST,42)
    TO.tube(1202.8,1204.1,26.8,29,STEEL,42)
    for w in (-.33,1.77,3.86):
        p=TO.p(1204,35.7,w)
        hexhead(p,-X,8,4)
        tube('oil groove',[TO.p(1203.96,35.9,t)
             for t in np.linspace(w+.41,w+1.65,16)],1.28,IRON,G,7)

def pump():
    CI.ring([(1144.2,5),(1144.2,23.5),(1145.5,25),(1149,25),
             (1149,5)],STEEL,36)
    CI.tube(1143.8,1144.4,5,8.1,IRON,24)
    # Two opposite removal bolt holes, apart from the three screws.
    for w in (1.14,1.14+math.pi):
        ax=CI.off(11.5,w)
        cut(loft('puller hole',[[ax.p(t,2.35,a) for a in np.linspace(0,TAU,16,endpoint=False)]
                 for t in (1143.8,1149.4)],CAST,G))
        ax.tube(1144,1144.25,2.45,3.26,IRON,16)
    for w in (.27,2.38,4.46):
        p=CI.p(1144.2,17,w)
        turn('cover screw',p,-X,[(0,.1),(0,4.8),(1,5.1),
             (2.6,4.6),(3.2,3.8),(3.2,.1)],BOLT,16)
        ring=[(2+.88*(i%2))*P_(0,math.sin(a),math.cos(a))
              for i,a in enumerate(np.linspace(0,TAU,12,endpoint=False))]
        loft('T30 socket',[[p-X*d+q for q in ring] for d in (3.16,3.35)],BLACK,G,sharp=38)
        tube('oil groove',[CI.p(1144.14,17,t)
             for t in np.linspace(w+.59,w+1.53,13)],1.28,IRON,G,7)
    # RM0000018WU000X C115084. Four lobes in five pockets.
    # Each pocket traces the envelope of the offset inner lobe at
    # the 4/5 angular ratio. Tooth sizes and clearance are illustrative.
    flank=(8.66,8.68,8.75,8.88,9.08,9.47,9.91,10.32,10.68,10.98,
           11.20,11.33,11.38)
    q=np.linspace(0,TAU,120,endpoint=False)
    for k in (0,1):
        A=CI.off(1.36,0) if k else CI
        def row(x):
            return [A.p(x,flank[abs((j+12)%24-12)] if k else
                       8.2+1.58*math.cos(4*w),w) for j,w in enumerate(q)]
        def rim(x):
            return [A.p(x,13.4 if k else 4.15,w) for w in q]
        loft('driven rotor' if k else 'drive rotor',
             [rim(1150),row(1150),row(1163.5),rim(1163.5),rim(1150)],
             STEEL if k else IRON,G,caps=False,sharp=32)
        cylinder('alignment mark',A.p(1149.76,12.1 if k else 7.2,.18),X,.55,.3,BLACK,10)
    CI.rod(1130.1,1163.8,4,STEEL,18)
    CI.rod(1131.8,1135.8,6.6,STEEL,18)
    box('coupling',(1129.12,-101.8,585.9),(1132,-88.2,590.1),BOLT,G,.6)

def relief():
    # Plug, spring, ball and seat remain grouped. Do not represent it
    # as an external hex or a third oil level plug.
    p=RELIEF
    turn('relief screw',p,Z,[(-9,.1),(-9,8.6),(.3,8.6),(.6,8),(.6,.1)],STEEL,24)
    cylinder('socket',p+Z*.58,Z,5.7,.17,BLACK,6)
    tube('spring',[p-Z*(9.2+9.4*t)+P_(3.7*math.cos(10*TAU*t),3.7*math.sin(10*TAU*t),0)
                   for t in np.linspace(0,1,101)],.55,SATIN,G,7)
    turn('ball',p-Z*23.9,Z,[(5*math.sin(a),5*math.cos(a)+.01)
         for a in np.linspace(-math.pi/2,math.pi/2,18)],STEEL,20)
    turn('valve seat',p,Z,[(-31,4),(-31,7.1),(-26.9,7.1),(-26.9,4.5)],BRASS,20)

def strainer():
    # Rear case immediately below the output bore (8CZ C114981-A).
    # The suction gallery is internal. Do not run an external tube
    # through the rotating differential case or out to the plate.
    box('sump',(1138.24,-206,468.5),(1143,-174,475.7),CAST2,G,1.3)
    box('gauze',(1138.9,-201,468.2),(1142.3,-179,468.6),IRON,G,.1)
    for y in (-205,-175):
        cylinder('ear',P_(1138.1,y,473),X,5.8,5.3,CAST2,18)
        hexhead(P_(1143.4,y,473),X,7.65,3.8)

ACT_BOLTS=((958,-170),(974,-224),(1015,-222),(1014,-156))
PLUGS=[('Transfer filler plug',P_(1104,TY-96,TQ-12),unit(P_(0,-96,-12))),
       ('Transfer drain plug',P_(1102,TY-45,TQ-88),unit(P_(0,-45,-88)))]
def actuator():
    with part('Center differential lock motor',A,'estimated',40,out=(0,0,1)):
        c=P_(990,-190,610)
        outline=fillet(np.array([(958,-178),(964,-201),(973,-225),
            (1013,-225),(1018,-196),(1018,-154),(992,-152),(959,-165)],float),9,4)
        loft('flange',[[P_(x,y,z) for x,y in outline] for z in (610,615)],CAST2,G)
        turn('reduction',c,Z,[(0,.1),(0,31),(6,34),(12,34),
             (14,32),(30,30),(31,26),(32,.1)],CAST,32)
        cylinder('edge seal',c+Z*32,Z,31,1.3,BLACK,30)
        turn('lid',c+Z*33,Z,[(0,.1),(0,32),(4,32),(7,26),(8,14),(8,.1)],DUST,32)
        for w in (.21,2.14,4.27):
            p=c+P_(math.cos(w),math.sin(w),0)*31
            cylinder('lid ear',p+Z*21,Z,5.7,16,CAST2,12)
            hexhead(p+Z*37,Z,6,3)
            tube('lid rib',[p+Z*36,(p+c)*.5+Z*40,c+Z*40],1.4,DUST,G,7)
        for a,b in ACT_BOLTS:
            p=P_(a,b,610)
            cylinder('mount lug',p,Z,9.6,9,CAST,16)
            hexhead(p+Z*9,Z,12,6)
        p=P_(990,-158,634)
        turn('motor',p,-X,[(0,.1),(0,20),(11,22),(17,22),(18,20),
            (47,20),(51,19),(54,14),(54,.1)],DUST,30)
        turn('strap',p-X*15,-X,[(0,19),(0,23),(4,23),(4,19)],CAST,22)
        cylinder('rear cap',p-X*54,-X,8,4,BLACK)
        # Attached lead terminates behind the motor at C2.
        tube('motor gland',[(993,-209,645),(994,-222,647)],7.4,BLACK,G,12)
        pipe('pigtail',[(994,-221,647),(1006,-237,649),(1042,-253,651),
                        (1095,-245,647),(1112,-240,645)],4.6,TRUNK,G,11,False,16)
        box('C2',(1106,-250,638),(1126,-230,653),INS,G,2)
        box('harness plug',(1125,-250,637),(1141,-230,653),PLATE,G,1.6)
        box('latch',(1114,-245,652),(1134,-235,656),INS,G,1)
        for y in (-246,-240,-234):
            tube('seal',[(1104,y,645),(1107,y,645)],2,BLACK,G,9)
def controls():
    for n,p in (('Center differential lock indicator switch',P_(950,-218,600)),
                ('Transfer L position switch',RANGE_SEATS[0]),
                ('Transfer neutral position switch',RANGE_SEATS[1])):
        with part(n,'Engine electrical','estimated',38,out=(0,0,1)):
            cylinder('sensor',p-Z*10,Z,6.3,11,IRON,14)
            cylinder('gasket',p,Z,11,1.6,STEEL)
            cylinder('hex',p+Z,Z,12.5,12,STEEL,6)
            cylinder('barrel',p+Z*13,Z,10,7,STEEL,18)
            cylinder('body',p+Z*19,Z,8.8,14,DARK,18)
            cylinder('cap',p+Z*31,Z,10,12,INS if 'neutral' in n else TRUNK,16)
            cylinder('gland',p+Z*42,Z,5,5,BLACK,10)
            box('latch',tuple(p+P_(-4,-12,25)),tuple(p+P_(4,-8,40)),IRON,G,.7)
    with part('Transfer speedometer driven gear',A,'estimated',40,
            'clip inside the speedometer sensor','',tuple(V2_D),'No.1 vehicle speed sensor'):
        S=Axis(V2_GEAR,V2_D,-V2_UP,X)
        S.gear(-3,3,32,10.2,.48,3.6,TAU/64,INS,helix=90-V2_HELIX)
        S.rod(-3.4,V2_DEPTH-1,3.7,STEEL,18)
        S.tube(V2_DEPTH-20,V2_DEPTH-18,3.7,4.6,IRON,18)
        S.tube(-3.5,-3,2,8.4,STEEL,24)
    with part('No.1 vehicle speed sensor','Engine electrical','estimated',40,out=tuple(V2_D)):
        c=V2_SEAT
        turn('body',c,V2_D,[(-24,4.9),(-24,10),(-22,11),(0,11),(0,16),
            (15,16),(20,12),(21,4.9)],DARK,22)
        turn('seal',c,V2_D,[(-5,11),(-5,11.7),(-3,11.7),(-3,11)],RUBBER,22)
        tube('mounting tab',[c-X*11+V2_D*2,c-X*22+V2_D*2],6.2,STEEL,G,12,
             squash=(1,.31),up=V2_D)
        hexhead(c-X*22+V2_D*4,V2_D,10,5)
        box('V2',(1208,-110,548),(1228,-89,568),BLACK,G,3)
        box('lock',(1212,-107,565),(1224,-94,570),IRON,G,1)
    for n,p,d in PLUGS:
        with part(n,A,'estimated',44,out=tuple(d)):
            cylinder('thread',p-d*9,d,9,10,IRON,18)
            cylinder('seal',p,d,15,1.2,STEEL,22)
            hexhead(p+d,d,24,9)
    with part('Transfer shift lever rod',A,'estimated',54,out=(0,0,1)):
        import lc_shift
        lc_shift.range_rod()
def detail():
    extensions()
    actuator()
    controls()
