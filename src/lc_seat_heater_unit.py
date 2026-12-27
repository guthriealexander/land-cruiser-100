"""Rear heater below the US driver's seat.

Layout, connections and fasteners from RM0010U 18PY..18Q1,
EM0011U AC-REA pp. 3, 5, 8, and BodyL-P2. Case and feet follow
the removable unit in photos. Core, grille pitch, motors, short
wire tails and installed coordinates have not been measured.
"""
import math
import numpy as np
from lc_lib import box, loft, part, pipe, lathe_v, bolt, cut, tube
from lc_frame import turn,rrect
from lc_engine import ALU,BOLT,HOSE
from lc_mat import BLACK,DARK,RESERV,STEEL,ALLOY,mat
import lc_connectors as sockets
from lc_engine_plugs import connector
import lc_heating

A='Air conditioning'
WIRE='Rear heater wire'
G=A
X,Y,Z=np.eye(3)
CASE=mat('Rear heater plastic',(202,198,176),.0,.62)
FOAM=mat('Floor duct seal',(112,87,57),0,.93)
GRILL=mat('Blower intake guard',(29,28,26),.17,.4)
XY=(1420,330)
N={'RHB':(1320,263,651),'RHT':(1531,462,659),
   'RMX':(1584,227,649),'RIN':(1367,252,705)}
PATH={
 ('RHU','RMX'):[(1564,465,643),(1574,448,615),(1577,418,613.5),(1577,255,613.5),
                (1572,228,615),(1572,227,649)],
 ('RHB','RIN'):[(1310,263,656),(1307,248,683),(1326,245,702),(1351,251,704)],
 ('RHU','RHT'):[(1557,480,659),(1540,480,659)],
 ('RHT','RHB'):[(1518,471,661),(1492,476,674),(1461,466,675),(1394,442,671),
                (1341,398,666),(1306,356,653),(1305,297,651)]}

def plug(code,key,p,u,v,w,h,colors,body,depth=10):
    connector(code,WIRE,p,u,v,N[key],w,h,
              {i+1:c for i,c in enumerate(colors)},depth,.98,insert_color=body)

def screw(p,d=Z):
    turn('screw',p,d,[(0,.1),(0,4.55),(1.1,4.55),(2.4,3.5),(2.8,.1)],BOLT,12)
    e=X if abs(d[2])>.5 else Z
    for u in (e,np.cross(d,e)):
        tube('slot',[p+2.58*d+u*2.1,p+2.58*d-u*2.1],.43,DARK,G,6)

def foot(x,y,b,d):
    # Ribbed, sloping outriggers. The lower surface sits on the
    # mounting land in the floor, inside the edges of the seat rails.
    z=624 if y>400 else 614
    end=(x,y,z)
    def face(s,v,h):
        return (x+v,y+(1-s)*(b-y),s*(z+2)+(1-s)*d+h)
    def band(v,w,h):
        loft('web',[[face(s,k,j) for k,j in ((v,0),(w,0),(w,h),(v,h))]
                    for s in (0,.55,1)],CASE,G)
    band(-13,13,3)
    for a in (-13,-1.2,10.6):band(a,a+2.4,8)
    for i in (.26,.53,.8):
        loft('rib',[[face(s,k,j) for k,j in ((-11,2),(11,2),(11,7),(-11,7))]
                    for s in (i,i+.029)],CASE,G)
    turn('foot',end,Z,[(-2,4.8),(-2,13),(5,13),(7,12),(7,4.8)],CASE,24)
    turn('rubber pad',end,Z,[((613 if y>450 else 607)-z,4.2),
         ((613 if y>450 else 607)-z,10),(-2,10),(-2,4.2)],DARK,16)
    bolt((x,y,z+7),8,'z',1,G,BOLT)

def cover():
    with part('Rear heater inlet cover',A,'traced',45,'Three screws',out=Z,
              move='Rear heater inlet temperature sensor'):
        o=np.array([*XY,695.])
        turn('rim',o,Z,[(-2,65),(-2,70),(1,71),(5,69),(5,63),(1,63),(-1,65)],GRILL,52)
        # Two crossed sets of thin ribs and the circular reinforcement.
        for angle,h in ((.66,2.7),(-.66,3.7)):
            u=X*math.cos(angle)+Y*math.sin(angle)
            v=np.cross(Z,u)
            for d in range(-60,61,6):
                r=math.sqrt(64**2-d**2)
                c=o+v*d+h*Z
                tube('mesh rib',[c+u*r,c-u*r],.68,GRILL,G,6)
        for r in (25,59):
            turn('ring',o,Z,[(0,r),(0,r+1.5),(5.6,r+1.5),(5.6,r)],GRILL,40)
        for a in (-.29,1.80,3.93):
            c=o+66*(math.cos(a)*X+math.sin(a)*Y)
            turn('seat',c,Z,[(.5,2.4),(.5,6.25),(5.7,6.25),(5.7,2.4)],GRILL,18)
            screw(c+5.7*Z)
    with part('Rear heater inlet temperature sensor',A,'estimated',50,'One screw',out=Z):
        # R26 sits on the grille. The sensing tip extends across the inlet.
        c=np.array([1401.,263,705])
        u=np.array([.26,.966,0.])
        v=np.cross(Z,u)
        loft('probe',[[c+t*u+i*v+j*Z for i,j in ((-w,-3),(w,-3),(w,2),(-w,2))]
              for t,w in ((0,7),(11,6),(54,4),(59,2))],GRILL,A)
        turn('probe end',c+u*55,Z,[(-3,.1),(-3,4.7),(3,4.7),(3,.1)],DARK,14)
        for s in (-1,1):
            tube('bead',[c+u*11+s*v*4+2.5*Z,c+u*50+s*v*3+2.5*Z],.8,BLACK,G,8)
        screw(c+4*u+3*Z)
        plug('R26','RIN',(1394,255,705),-Y,Z,13,10,('GR-G','Y-G'),BLACK,14)

def housing():
    with part('Rear heater unit case',A,'estimated',50,out=Z,
              move='Front seat cushion L; Front seat adjuster L; Rear heater duct'):
        def scroll(q,h):
            return [(1420+(r-q)*math.cos(t),330+(r-q)*math.sin(t),h)
                    for t in np.linspace(0,math.tau,48,endpoint=False)
                    for r in (82+18*((1.2-t)%math.tau)/math.tau,)]
        loft('scroll',[scroll(4,622),scroll(0,626),scroll(0,690),scroll(4,695)],CASE,G)
        box('case',(1470,242,622),(1716,424,698),CASE,G,9)
        cut(loft('cavity',[scroll(6,624.6),scroll(3,628),scroll(3,689),scroll(6,692.4)],CASE,G))
        cut(box('cavity',(1450,245,625),(1713,421,695),CASE,G,5))
        cut(tube('intake',[(1420,330,689),(1420,330,702)],65.8,BLACK,G,52))
        cut(box('duct outlet',(1706,300,630),(1722,410,690),CASE,G))
        cut(box('heat sink',(1539,416,641),(1590,431,684),BLACK,G))
        cut(box('tail exit',(1342,253,628),(1368,284,658),BLACK,G,4))
        cut(tube('flap bearing',[(1580,227,669),(1580,265,669)],4.1,BLACK,G,18))
        cut(tube('cover seat',[(1420,330,692.8),(1420,330,700)],70.4,BLACK,G,48))
        cut(box('pipe sockets',(1613,412,630),(1649,433,691),BLACK,G,5))
        # Edge flange, cover retainers, case spring clips and outlet foam.
        loft('seam',[scroll(-2.1,654),scroll(-2.1,657),scroll(1,657),
             scroll(1,654),scroll(-2.1,654)],CASE,G,caps=False)
        for y in (242,424):
            box('flange',(1482,y-3,654),(1712,y+3,657),CASE,G,1)
        for x,y in ((1500,251),(1500,415),(1702,251),(1702,415)):
            turn('boss',(x,y,691),Z,[(0,.1),(0,5.9),(7,5.9),(7,.1)],CASE,14)
            screw(np.array([x,y,698.]))
        for a in (1.9,2.86,4.14):
            u=np.array((math.cos(a),math.sin(a),0))
            o=np.array([1420.,330.,655.])+u*(82+18*((1.2-a)%math.tau)/math.tau)
            v=np.cross(Z,u)
            loft('holding spring',[[o+u*d+v*w+Z*h for d,h in
                   ((-.5,9),(2,9),(4,6),(4,-7),(2,-10),(-1,-9),(-1,-8),
                    (1,-8),(3,-6),(3,5),(1,8),(-.5,8))] for w in (-5,5)],STEEL,G)
        for h in (630,690):box('foam',(1714,298,h-2.3),(1718,412,h+2.3),FOAM,G,.75)
        for y in (300,410):box('foam',(1714,y-2,630),(1718,y+2,690),FOAM,G,.75)
        # Raised exchanger cover, locating ribs and outlet lip.
        loft('cover', [[(x,y,z) for x,y in rrect(1567+k,1706-k,270+k,407-k,9)]
                    for z,k in ((696,0),(700,0),(703,6),(707,18))],CASE,G)
        for side in (-1,1):
            y=338+side*65
            for x in (1579,1626,1685):
                box('gusset',(x-1.3,y-12,687),(x+1.3,y+12,701),CASE,G,.75)
        for x in (1548,1555):
            box('upper fold',(x,262,695),(x+3,405,700),CASE,G,1.25)
        for x in (1514,1526):
            turn('casting mark',(x,381,698),Z,[(0,3),(0,4),(1,4),(1,3)],CASE,14)
        for x in (1554,1606,1690):
            box('latch',(x-6,237,648),(x+6,245,662),CASE,G,1.6)
            box('recess',(x-4,236.6,652),(x+4,237.8,656),BLACK,G,.6)
        foot(1415,511,406,651)
        foot(1595,514,418,647)
        foot(1515,224,253,650)

def blower(fan):
    with part('Rear heater blower motor',A,'estimated',50,
              'Fan nut and motor screws',out=-Z,move='Rear heater unit case'):
        fan((1420,330,636),62,51,30,mat=RESERV)
        turn('can',(*XY,628),Z,[(-2,.1),(-2,29),(2,30),(4,24),
              (36,24),(45,17),(45,.1)],STEEL,26)
        turn('shaft',(*XY,671),Z,[(0,.1),(0,3.2),(14,3.2),(14,.1)],BOLT,14)
        bolt((*XY,677),6,'z',1,G,BOLT,'nut')
        # The motor pigtail leaves below the impeller. It must not cross
        # the cage, intake screen or the seat-adjuster driveline.
        for i in (-2,2):
            pipe('tail',[(1400,323+i,630),(1378,308+i,630),
                  (1363,281+i,631),(1355,263+i,640),(1353,263+i,651)],1.6,HOSE,G,9,step=5)
        plug('R22','RHB',(1344,263,651),-Y,Z,16,12,('L','L-B'),sockets.SHELL,14)

def controls():
    with part('Rear heater power transistor',A,'estimated',50,
              'Two screws',out=Y,move='Front seat cushion L'):
        box('base',(1523,424,638),(1595,434,685),BLACK,G,3)
        for x in range(1543,1588,7):
            box('fin',(x,404,644),(x+2,425,682),ALLOY,G,.55)
        for p in ((1531,434,643),(1587,434,679)):
            screw(np.array(p,float),Y)
        plug('R25','RHT',(1531,438,659),-X,Z,20,15,('W-B','R-G','R-W','L-B'),BLACK)
    with part('Rear air mix damper',A,'estimated',50,
              'Servo link and pivot',out=-Y,move='Rear heater unit case'):
        # Spindle exits through the inner wall beside the actuator.
        box('flap',(1578,250,629),(1582,400,670),RESERV,G,1)
        tube('pivot',[(1580,231,669),(1580,401,669)],3.7,RESERV,G,16)
        tube('crank',[(1580,233,669),(1599,233,679)],3.6,BLACK,G,12)
    with part('Rear air mix servomotor',A,'estimated',50,
              'Three screws',out=-Y,move='Front seat cushion L'):
        box('housing',(1620,223,631),(1687,242,674),BLACK,G,4)
        turn('gear',(1650,233,654),-Y,[(-5,.1),(-5,18),(10,18),(12,15),(12,.1)],DARK,22)
        tube('link',[(1650,222,654),(1640,222,675),(1599,232,679)],2.6,RESERV,G,13)
        for p in ((1626,223,666),(1679,223,667),(1679,223,638)):
            screw(np.array(p,float),-Y)
        plug('R9','RMX',(1610,227,649),-Y,Z,19,15,
             ('Y','W-L','GR-R','Y-G','R-Y'),sockets.SHELL,15)

def build(core,fan):
    housing()
    cover()
    blower(fan)
    controls()
    with part('Rear heater radiator',A,'estimated',50,
              'Clamps, new O-rings',out=Z,move='Rear heater unit case'):
        core('heater core',(1620,250,628),(1652,416,692),2,6,14,d=1)
        lc_heating.rear_stubs(ALLOY)
