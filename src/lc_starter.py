"""US 2UZ-FE reduction starter in the engine valley.
2006 Land Cruiser RM00000188K000X fig. 4, RM0000018AU000X,
RM00000188I000X. Housing profile and terminal orientation refer to
28100-50101. Interior laminations, gear pitches, teeth and clearances
are schematic, not service dimensions or a replacement specification.
"""
import math
import numpy as np
from lc_lib import lathe_x,loft,tube,box,pipe,part,bolt
from lc_frame import turn
from lc_mat import mat,STEEL,BLACK,BRASS,DARK,RUBBER
from lc_engine import CAST,ALU,BOLT
G='Starting'
CY,CZ=3,875
DRIVE=825
IDLE=math.atan2(14,21)-.12*math.tau/15
CU=mat('Starter commutator copper',(183,103,62),.87,.3)
YOKE=mat('Starter field yoke',(137,142,144),.66,.37)
E=mat('Starter insulation',(73,56,45),.1,.61)
WHITE=mat('Cable protector',(206,198,163),.04,.57)
def ring(n,a,b,ri,ro,m=STEEL,y=CY,z=CZ,k=32):
    return lathe_x(n,(0,y,z),[(ri,a),(ro,a),(ro,b),(ri,b),(ri,a)],m,G,k)
def drum(n,a,b,r,m=ALU,y=CY,z=CZ,k=24):
    turn(n,(a,y,z),(1,0,0),[(0,.06),(0,r),(b-a,r),(b-a,.06)],m,k)
def gear(xa,xb,y,z,teeth,r,m=STEEL,phase=0):
    path=[]
    for i in range(teeth):
        for j,w in ((0,-1.5),(.28,-1.5),(.34,-1.1),(.45,1.22),(.79,1.22),(.91,-1.1)):
            a=phase+math.tau*(i+j)/teeth
            path.append((y+(r+w)*math.sin(a),z+(r+w)*math.cos(a)))
    loft('gear', [[(x,j,h) for j,h in path] for x in (xa,xb)],m,G,sharp=31)
def motor():
    with part('Starter motor',G,'estimated',36,out=(-1,0,.4),
              move='Intake manifold; Water bypass pipe; Water bypass joint, rear; Starter wire protector'):
        ring('yoke',72,154,25,30,YOKE)
        for a in (72,152):
            ring('gland',a,a+2,24.9,30.5,CAST)
            ring('O-ring',a+.7,a+1.7,29,30.8,RUBBER)
        for a in np.arange(4)*math.pi/2:
            # Pole shoes carrying the field coils.
            for x0,x1,r0,r1,w in ((78,148,22.6,25,.45),(84,142,21.9,22.7,.6)):
                arc=np.linspace(a-w,a+w,9)
                poly=[(CY+r*math.sin(t),CZ+r*math.cos(t)) for r,ts in
                      [(r0,arc),(r1,arc[::-1])] for t in ts]
                loft('shoe',[[(x,y,z) for y,z in poly] for x in (x0,x1)],DARK if w<.5 else CU,G)
        # ID band wraps only the top of the can.
        for a,b,m in ((93,122,WHITE),(94,103,E)):
            t=np.linspace(-.68,.35,13)
            loft('band',[[(x,CY+r*math.sin(q),CZ+r*math.cos(q)) for x,r in
                 ((a,29.96),(b,29.96),(b,30.25),(a,30.25))] for q in t],m,G)
        for x in (105,107,110,111.4,112.3,114,116,117.5):
            tube('label stripe',[(x,CY+30.4*math.sin(q),CZ+30.4*math.cos(q))
                  for q in np.linspace(-.57,-.2,5)],.29,DARK,G,5)
        for s in (1,-1):
            drum('through screw',50,168,2.45,BRASS,CY+s*32,CZ,12)
            bolt((50,CY+s*32,CZ),5,'x',-1,G,BRASS)
        pipe('motor lead',[(105,30,867),(101,39,857),(111,45,849),
             (138,44,847),(155,42,844)],4.5,RUBBER,G,12,step=4)
    with part('Starter wire protector',G,'estimated',34,out=(0,0,1),
              move='Water bypass joint, rear'):
        # Cream split channel between the motor and the left valley wall.
        for x,w,z in ((42,13,885),(120,14,887)):
            box('clip foot',(x,29,z-13),(x+12,52,z-8),WHITE,G,2)
            box('riser',(x,41,z-10),(x+12,47,z+3),WHITE,G,2)
        qs=[(37,51,893),(63,51,894),(104,50,894),(137,48,895),(158,43,899)]
        for k in (1,-1):
            loft('protector half',[[(x,y+dy,z+k*h) for dy,h in
                 ((-11,-1),(-11,7),(-7,10),(6,10),(11,6),(11,-1),
                  (9,-1),(9,5),(5,8),(-6,8),(-9,5),(-9,-1))] for x,y,z in qs],WHITE,G)
        for x in (45,88,131):
            box('claw',(x,59,889),(x+6,64,898),WHITE,G,1)
            box('keeper',(x,60,891),(x+6,65,894),DARK,G,.7)
        box('bracket',(144,31,877),(157,50,881),YOKE,G,2)
        bolt((151,37,881),6,'z',1,G,BOLT)
def internals():
    with part('Starter magnetic switch',G,'estimated',37,out=(-1,0,-.2),move='Starter motor'):
        # Solenoid pushes the clutch via a ball and spring. The small
        # signal connector and insulated positive stud remain distinct.
        ring('solenoid',84,158,11,21,STEEL,0,DRIVE)
        drum('plunger',86,166,9,DARK,0,DRIVE,22)
        drum('contact cover',80,86,21,BRASS,0,DRIVE,6)
        drum('cap',78,81,15,BRASS,0,DRIVE,20)
        for a in (0,2.09,4.19):
            bolt((80,17*math.sin(a),DRIVE+17*math.cos(a)),4,'x',-1,G,BOLT)
        # Narrow mounting web and terminal block.
        loft('web',[[(x,y,z) for y,z in ((20,818),(31,824),(47,837),(62,849),
              (60,870),(35,869),(23,846),(18,830))] for x in (149,163)],CAST,G)
        box('insulator',(152,35,833),(173,64,873),BLACK,G,4)
        drum('B terminal',172,178,10.4,E,54,864)
        drum('positive stud',176,193,4,CU,54,864,16)
        drum('M insulator',171,177,8.8,E,40,843)
        drum('motor stud',176,184,3.2,CU,40,843,14)
        drum('nut',177,182,6.6,BOLT,40,843,6)
        import lc_power_leads
        lc_power_leads.switch_socket()
    with part('Starter end cover',G,'estimated',30,out=(-1,0,0),move='Starter motor'):
        from lc_lib import cut
        shell=lathe_x('end',(0,CY,CZ),[(4.4,43),(18,43),(28,45),
                (34,52),(34,69),(30.4,71.8),(28,71.8),(31,68),(31,54),(20,49),(4.4,48)],CAST,G,32)
        # Blind bearing seat and two through-screw passages, already
        # present before assembly. Keep the armature and screw axes clear.
        drum('end cap',40,42.72,10,CAST)
        ring('bearing boss',42.7,45,4.5,10,CAST)
        for s in (-1,1):
            y=CY+s*32
            ring('ear',50.15,69,2.73,5,CAST,y,CZ,20)
            for x0,x1,r in ((48,74,2.73),(37,50.1,6.1)):
                cut(tube('screw passage',[(x0,y,CZ),(x1,y,CZ)],r,CAST,G,24),[shell])
            bolt((45,CY,CZ+19*s),4,'x',-1,G,BOLT)
            ring('seal',44,45,2,4,RUBBER,CY,CZ+19*s,14)
    with part('Starter brush holder',G,'estimated',30,out=(-1,0,0),move='Starter end cover'):
        # 35 mm standard bar envelope, RM0010U 2UZ-FE / Starting.
        # The depicted brushes sit under spring load. Measure each
        # loose brush, never scale it from the installed view.
        ring('brush plate',54,57,18,29,STEEL)
        for i in range(4):
            a=(i+.5)*math.pi*.5
            def p(x,r,u):
                return (x,CY+r*math.sin(a)+u*math.cos(a),CZ+r*math.cos(a)-u*math.sin(a))
            for r0,r1,w,m in [(17.53,28.9,3.8,BLACK),(28.9,30,4,E)]:
                loft('brush',[[p(x,r,u) for r,u in ((r0,-w),(r1,-w),(r1,w),(r0,w))]
                      for x in (57,68)],m,G)
            for s in (1,-1):
                loft('guide',[[p(x,r,s*u) for r,u in ((20,3.9),(28,3.9),(28,4.8),(20,4.8))]
                      for x in (57,67)],E,G)
            # Torsion spring on a pin next to the brush.
            tube('pin',[p(x,24,9) for x in (57,68)],1.3,BOLT,G,10)
            tube('spring',[p(63,29.4,1),p(63,29.4,8)]+[
                 p(63+j*.1,24+math.cos(t)*3,9+math.sin(t)*3)
                 for j,t in enumerate(np.linspace(0,math.tau*2.4,32))]+[p(67,20,7)],.54,STEEL,G,7)
            tube('braid',[p(65,25,-3.8),p(66,24,-6),p(63,22,-10),p(57,23,-12)],1.1,CU,G,8)
    with part('Starter armature',G,'estimated',30,out=(-1,0,0),move='Starter brush holder; Starter motor'):
        drum('shaft',43,194,4.3,STEEL)
        drum('commutator',50,73,16.5,DARK)
        for i in range(20):
            a=i*math.tau/20
            def p(x,r,v=0):return (x,CY+r*math.sin(a+v),CZ+r*math.cos(a+v))
            loft('bar',[[p(x,r,v) for r,v in ((16.4,-.143),(17.5,-.14),(17.5,0),(17.5,.14),(16.4,.143))]
                   for x in (52,72)],CU,G)
            tube('winding',[p(x,r,q) for x,r,q in ((72,15,0),(78,16,.03),(89,18.2,.15),
                 (136,18.2,.15),(146,16,.24),(150,9,.3))],1.55,CU,G,7)
            loft('laminated core',[[p(x,r,v) for r,v in ((9,-.11),(17,-.11),
                 (17,-.073),(20,-.15),(20,.15),(17,.073),(17,.11),(9,.11))]
                 for x in (85,142)],DARK,G)
        ring('core',84,143,5,11,STEEL)
        ring('bearing',154,164,4.4,10,STEEL)
        gear(175,189,CY,CZ,10,9.45,STEEL,math.atan2(-14,-21)-.62*math.tau/10)
    with part('Starter drive housing',G,'estimated',30,out=(1,0,0),move='Starter motor'):
        ring('housing',154,166,11,30,CAST)
        # Single open bell around the gear mesh. The three gear axes
        # must share a cavity, without a web crossing any of the teeth.
        def wall(r):
            return [(y+r*math.sin(a),z+r*math.cos(a)) for y,z,at in
                    ((CY,CZ,0),(0,DRIVE,math.pi)) for a in np.linspace(at-math.pi/2,at+math.pi/2,19)]
        outside,inside=wall(31),wall(27.8)
        shell=[[(166,*a),(196,*a),(196,*b),(166,*b)] for a,b in zip(outside,inside)]
        loft('open bell',shell+shell[:1],CAST,G,caps=False)
        ring('solenoid flange',158,167,10.4,22,CAST,0,825)
        ring('socket',196,214,20,23,CAST,0,825)
        ring('clutch support',196,200,20,30,CAST,0,825)
        ring('bearing plate',196,204,5,30,CAST)
        box('web',(196,-26,848),(200,26,857),CAST,G,2)
        ring('shoulder',202,212,8,12,ALU)
        ring('end plate',214.5,222,16,24,CAST,0,825)
        for s in (-1,1):
            y=s*39
            loft('mounting flange',[[(x,y0,z) for y0,z in ((s*19,814),(y,821),
                (y+s*10,830),(y+s*8,841),(y,845),(s*19,861))] for x in (205,215)],CAST,G)
            ring('seat',215,217,5,11,ALU,y,833)
            drum('shank',204,244,4.85,BOLT,y,833)
            bolt((243,y,833),10,'x',1,G,BOLT)
            bolt((200,17*s,884),5,'x',1,G,BOLT)
    with part('Starter idler gear',G,'estimated',30,out=(1,0,0),move='Starter drive housing'):
        gear(174,190,-11,854,15,15.1,STEEL,IDLE)
        drum('stub',166,195,5,ALU,-11,854)
        ring('retainer',191,194,5,9,DARK,-11,854,20)
    with part('Starter pinion',G,'estimated',35,out=(1,0,0),move='Starter drive housing'):
        drum('drive shaft',170,244,7,DARK,0,825)
        drum('overrunning clutch',190,214,19,STEEL,0,825)
        ring('groove',211,213,18,19.5,DARK,0,825)
        phase=(math.atan2(11,-29)-IDLE)*15/math.tau
        gear(175,188,0,825,16,15.74,STEEL,math.atan2(-11,29)-(.74-phase)*math.tau/16)
        ring('drive collar',216,224,7.1,14,STEEL,0,825)
        gear(225,241,0,825,9,12.6,DARK)
        drum('nose',241,245,8.3,STEEL,0,825)
        tube('return spring',[(167.2+6.7*t,9*math.sin(25*t),825+9*math.cos(25*t))
                 for t in np.linspace(0,1,65)],.65,BOLT,G,7)
