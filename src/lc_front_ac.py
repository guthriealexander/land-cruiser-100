"""Front blower and evaporator for the 2006 US 100.

RM0010U (18Q3/4/5/6/2, 18QD/E, BCK, 18NI), EM0011U AC-FRO,
Toyota plates 87-14, 87-18. Connector cavities and service joints
are modeled separately. Molded surfaces and bends are estimates.
"""
import math
import numpy as np
from lc_lib import part, box, bolt, cut, loft, tube, pipe
from lc_mat import mat, DARK, BLACK, STEEL, ALLOY, RUBBER, BRASS
from lc_engine import ALU, BOLT, HOSE
from lc_engine_plugs import connector, lead
from lc_frame import turn, rrect
from lc_heating import bend
from lc_lube import hollow
from lc_seat_heater_unit import screw
from lc_connectors import SHELL, LOCK
from lc_bay import COREM

X,Y,Z=np.eye(3)
P=lambda *a:np.array(a,float)
G='Air conditioning'
D='Dash wire'
CASE=mat('Blower nylon',(207,199,175),0,.55)
IMPEL=mat('Blower vanes',(196,193,179),0,.5)
FELT=mat('Foam packings',(55,52,48),.01,.96)
LID=mat('Evaporator housing',(48,49,50),.04,.53)
RES=mat('Controller label',(48,84,134),.04,.56)
BLUE=mat('Blue loom band',(46,111,153),.01,.53)
SEAL=mat('Cooling unit O-rings',(41,73,58),0,.73)
M='Front blower motor'
B='Blower unit case'
A='Air inlet servomotor'
K='Blower motor controller'
H='Blower motor wire'
C='Front cooling unit case'
E='Front evaporator'
L='Front cooler cover No.1'
R='Automatic antenna relay'
V='Front expansion valve'
T='Evaporator tubes'
W='Evaporator temperature sensor'
CX,CY=766,-502
N={'BLW':(899,-501,843),'INS':(744,-626,1033),'EVS':(929,-245,891),
   'ANT30':(916,-211,958),'DLR':(926,-640,1054)}
CAGE=P(CX,CY,867)
MOUNTS=((-74,-48),(75,-46),(21,89))

def perimeter(z,g=0):
    out=[]
    # Volute grows toward the side outlet, next to the cooler. The
    # split in the spiral faces the throat rather than the firewall.
    for theta in np.linspace(1.45,1.45+math.tau,49):
        r=88+19*(theta-1.45)/math.tau+g
        out.append((CX+r*math.cos(theta),CY+r*math.sin(theta),z))
    return out

def blower_case(shell):
    with part(B,G,'estimated',44,'One bolt and two nuts',out=X,move=C):
        loft('scroll',[perimeter(863),perimeter(954),perimeter(962,-4)],CASE,G,sharp=42)
        cut(loft('clear',[perimeter(866,-3),perimeter(954,-3),perimeter(959,-6)],CASE,G))
        box('outlet',(780,-431,865),(859,-358,959),CASE,G,4)
        cut(box('throat',(784,-450,868),(856,-355,956),CASE,G,2))
        cut(tube('motor access',[(CX,CY,855),(CX,CY,956)],80.4,CASE,G,60))
        cut(tube('intake',[(CX,CY,952),(CX,CY,970)],60.6,CASE,G,42))
        for x,y in MOUNTS:
            p=P(CX+x,CY+y,863)
            turn('boss',p,Z,[(0,2.3),(0,6),(9,6),(13,4.5),(13,2.3)],CASE,16)
        turn('body lip',(CX,CY,863),Z,[(0,82.8),(0,85),(2,85),(2,82.8)],CASE,48)
        for i in range(23):
            a=i*math.tau/23
            r=84
            def q(r,k,z):return (CX+r*math.cos(a)-k*math.sin(a),CY+r*math.sin(a)+k*math.cos(a),z)
            rv=88+19*((a-1.45)%math.tau)/math.tau
            if .33<a<1.54:continue
            loft('fin',[[q(r,k,863),q(rv+3,k,863),q(rv+3,k,878),q(rv-1,k,885)] for k in (-1,1)],CASE,G)
        # One speed controller screw engages the little outboard tab.
        box('mounting ledge',(689,-412,858),(767,-363,865),CASE,G,3)
        box('mounting tab',(683,-395,858),(705,-374,866),CASE,G,4)
        box('web',(702,-435,864),(739,-367,873),CASE,G,2)
        cut(tube('controller relief',[(CX,CY,854),(CX,CY,877)],84.5,CASE,G,54))
        # The metal cover of the controller faces the passenger footwell.
        # Molded seam, ribs and drain-free blower (separate cooler pan).
        loft('seam',[perimeter(947,2),perimeter(950,2),perimeter(950,-.1),perimeter(947,-.1),
                     perimeter(947,2)],CASE,G,caps=False)
        for i in (0,6,11,19,26,33,39):
            p=perimeter(947,1)[i]
            turn('case screw boss',p,Z,[(-7,.2),(-7,4.8),(3,4.8),(3,.2)],CASE,14)
            screw(P(*p)-7*Z,-Z)
        # Recirculation grille faces rearward. The upper aperture mates
        # to the cowl. Both openings lead into the same drum.
        shell('intake',(650,-593,962),(847,-414,1116),13,3,CASE,
              [((685,-576,952),(839,-427,971)),((660,-580,1101),(746,-425,1126)),
               ((833,-582,982),(856,-425,1096))])
        for z in np.linspace(987,1092,6):
            box('grille',(843,-584,z),(849,-423,z+2.7),CASE,G,.8)
        for y in np.linspace(-579,-431,8):
            box('grille',(843,y,982),(849,y+2.5,1096),CASE,G,.8)
        for z in (977,1100):
            box('frame',(845,-587,z),(853,-420,z+4),CASE,G,1)
        for y in (-591,-424):
            box('frame',(845,y,977),(853,y+5,1104),CASE,G,1)
        for z in (979,984,1100,1105):
            for y in (-593,-418):box('bead',(657,y,z),(845,y+4.5,z+2),CASE,G,.9)
        box('drive lands',(708,-614,1050),(783,-592,1100),CASE,G,4)
        cut(tube('shaft bore',[(744,-622,1098),(744,-575,1098)],5.5,BLACK,G,20))
        for x,z in ((716,1062),(777,1064),(774,1106)):
            turn('stand',(x,-613,z),Y,[(0,2),(0,6),(22,6),(22,2)],CASE,16)
        for w,z,m in ((1,1116,CASE),(2,1157,FELT)):
            loops=[]
            for height,k in ((z,0),(1157 if w==1 else 1163,0),
                             (1157 if w==1 else 1163,4),(z,4),(z,0)):
                loops.append([(x,y,height)for x,y in rrect(654+k,749-k,-588+k,-419-k,14)])
            loft('inlet',loops,m,G,caps=False)
        for x,y,z,op in ((646,-607,1072,'nut'),(644,-407,1040,'nut'),(668,-550,900,'bolt')):
            box('stay',(x-4,y-12,z-10),(x+27,y+12,z+10),CASE,G,4)
            turn('washer',(x-5,y,z),X,[(-1,3),(-1,9),(0,9),(0,3)],STEEL,18)
            bolt((x-6,y,z),6,'x',-1,G,BOLT,op)

def motor():
    c=CAGE
    with part(M,G,'estimated',35,'Three screws and the two-terminal motor plug',out=-Z):
        turn('motor housing',c,Z,[(-68,.1),(-68,12),(-65,17),(-62,17),
             (-61,30),(-57,34),(-51,37),(-20,39),(-17,52),(-10,58),
             (-8,67),(-8,.1)],BLACK,38)
        for z,r in ((-61,28),(-55,35),(-18,45),(-11,54)):
            turn('rib',c,Z,[(z-1,r-3),(z-1,r+1.5),(z,r+2),(z+1,r-3)],DARK,28)
        for d in (1,-1):
            q=c+25*d*X-61*Z
            turn('cap seat',q,Z,[(0,.1),(0,6),(3,6),(3,.1)],BLACK,14)
            turn('cap',q,-Z,[(0,.1),(0,3),(1.4,3),(1.8,.1)],BOLT,8)
        turn('base',c,Z,[(-11,.1),(-11,72),(-10,80),(-7,83),(-4.1,83),
             (-4.1,78),(-.2,78),(0,.1)],BLACK,50)
        for t in np.arange(18)*math.tau/18:
            a=math.cos(t)*X+math.sin(t)*Y
            d=np.cross(Z,a)
            loft('rib',[[c+d*k+r*a+z*Z for r,z in ((42,-17),(75,-12),(78,-9),(48,-10))]
                 for k in (-1,1)],BLACK,G)
        for x,y in MOUNTS:
            p=c+x*X+y*Y-4.18*Z
            d=P(x,y,0)/math.hypot(x,y)
            v=np.cross(Z,d)
            loft('tab',[[p+z*Z+r*d+k*v for r,k in ((-14,-11),(6,-9),(9,-6),
                 (9,6),(6,9),(-14,11))]for z in (-5,0)],BLACK,G)
            turn('bezel',p-7*Z,Z,[(0,2),(0,5),(2,5),(2,2)],STEEL,16)
            screw(p-7*Z,-Z)
        # One-piece squirrel-cage impeller with curled vanes, flanged
        # rim, domed web and the metal shaft clip seen on the OEM unit.
        turn('hub',c,Z,[(0,.1),(0,29),(26,28),(36,19),(39,10),(39,.1)],BLACK,26)
        turn('impeller',c,Z,[(3,66),(3,76),(6,79),(9,79),(9,67),(13,48),(23,38),(37,28),
             (43,15),(43,6),(40,6),(39,14),(34,25),(21,36),(11,45),(7,65),(3,66)],IMPEL,54)
        turn('ring',c,Z,[(75,66),(75,79),(82.6,79),(83,72),(83,66)],IMPEL,54)
        for i in range(39):
            th=i*math.tau/39
            loft('impeller vane',[[c+z*Z+r*(math.cos(th+k)*X+math.sin(th+k)*Y)
                 for r,k in ((64,0),(70,.013),(77,-.023),(77,-.005),(70,.032),(64,.019))]
                 for z in (7,76)],IMPEL,G)
        turn('rotor shaft',c,Z,[(36,.1),(36,4),(48,4),(48,.1)],STEEL,14)
        turn('clip ring',c,Z,[(43,4),(43,7),(45,7),(45,4)],BOLT,22)
        box('ear',c+[-12,-3,43],c+[-5,3,46],BOLT,G,.9)
        for k in (-2,2):box('jaw',c+[-14,k-.5,43],c+[-11,k+.5,49],STEEL,G,.43)
        # Local motor connector, numbered by RM 18NI figure 2.
        box('stub',(798,-477,819),(815,-461,835),BLACK,G,2)
        box('contact housing',(810,-477,820),(824,-460,834),BLACK,G,2)
        for y in (-472,-465):box('terminal',(823,y-1.6,826),(829,y+1.6,827),BRASS,G,.2)

def controller():
    # 87165-22050 has two detachable looms on its metal cover. The
    # five leads here should not be confused with the numbered cavities
    # at B1 on the vehicle side, which has three assigned terminals.
    with part(K,G,'estimated',44,'Disconnect both connectors and remove one retaining screw',out=-Z):
        box('base',(696,-408,838),(756,-363,858),BLACK,G,4)
        box('heat spreader',(695,-407,835),(754,-364,840),ALLOY,G,3)
        box('cover',(699,-405,834.2),(752,-366,836),ALU,G,1)
        box('mark',(713,-391,833.8),(736,-379,834.4),RES,G,.5)
        for k in range(4):
            x=715+k*1.45
            box('legend',(x,-389,833.56),(x+.65,-381,834),SHELL,G)
        for y in (-396,-376):
            for x in (701,748):
                turn('rivet',(x,y,834),-Z,[(-1,.1),(-1,1.7),(.35,1.55),(.6,.1)],STEEL,10)
        box('ear',(684,-394,848),(697,-376,858),BLACK,G,3)
        screw(P(689,-385,848),-Z)
        for y in (-397,-375):
            box('receptacle',(751,y-10,839),(765,y+10,856),BLACK,G,1.4)
            box('slot',(756,y-3.5,838),(767,y+3.5,842),DARK,G,.5)
    with part(H,G,'estimated',45,'Unplug both the motor and supply. Release the harness screw.',out=-Z):
        for y in (-397,-375):
            box('latched plug',(765,y-9,840),(781,y+9,855),BLACK,G,1.7)
            box('detent',(759,y-3,837.4),(782,y+3,841),BLACK,G,1)
        # Wire colors of the short adapter are illustrative. AC-FRO
        # specifies the three vehicle wires at the B1 mating face.
        for i,col in enumerate(('W','L','W-R')):
            lead('supply',bend([(781,-375+4*(i-1),847),
               (808,-379+3*(i-1),847),(834,-414+i*2,841),(848,-447+i*2,840)],9),col,X,1.18)
        for i,col in enumerate(('W','L')):
            lead('motor lead',bend([(781,-400+i*6,847),(798,-401+i*6,846),
               (829,-425+i*5,837),(851,-445+i*3,837),(858,-461+i*3,830),
               (850,-472+i*7,827),(837,-472+i*7,827)],10),col,Z,1.65)
        box('motor plug',(824.25,-477,820),(838,-460,834),BLACK,G,1.4)
        cut(box('terminal recess',(824,-475,824),(830,-462,829),BLACK,G))
        box('latch',(819,-472,817),(838,-465,819.9),SHELL,G,1)
        tube('sleeve',bend([(846,-441,839),(854,-453,839),(859,-479,838),
             (860,-500,840)],11),4.8,BLACK,G,13,transport=True)
        turn('tape',(859,-481,838),Y,[(-6,4),(-6,5.5),(6,5.5),(6,4)],BLUE,14)
        box('retaining clip',(850,-466,834),(861,-456,863),BLACK,G,1)
        screw(P(854,-461,834),-Z)
        box('body',(852,-514,833),(871,-488,853),BLACK,G,1.5)
        connector('B1',D,(873,-501,843),Y,Z,N['BLW'],25,19,
                  {1:'L-R',2:'W-B',3:'W-R'},10,1.23,insert_color=SHELL)

def inlet():
    with part('Air inlet damper',G,'estimated',45,out=-Y,move=B):
        tube('axle',[(744,-615.9,1098),(744,-418,1098)],5,ALLOY,G,14)
        for y in (-574,-443):
            turn('bearing',(744,y,1098),Y,[(-2.2,4),(-2.2,8),(2.2,8),(2.2,4)],BLACK,18)
        q=[(x,z)for x,z in rrect(658,744,1097,1102,1.6)]
        loft('flap',[[(x,y,z) for x,z in q] for y in (-584,-422)],CASE,G)
        for x in (659,735):
            box('flange',(x,-581,1094),(x+8,-427,1097),CASE,G,1)
        for y in (-577,-535,-493,-451):
            box('rib',(665,y,1092),(738,y+2,1097),CASE,G,1)
        box('foam',(657,-584,1102),(741,-422,1106),FELT,G,1.7)
    with part(A,G,'estimated',45,'Three screws and the keyed A24 connector',out=-Y,move='Glove compartment door'):
        def polygon(y):
            return [(x,y,z) for x,z in [(711,1068),(722,1058),(759,1058),
                    (775,1068),(775,1092),(760,1111),(723,1111),(711,1096)]]
        loft('cover',[polygon(-640),polygon(-616)],BLACK,G,sharp=34)
        loft('edge',[polygon(-633),polygon(-631)],DARK,G)
        for x,z in ((716,1062),(777,1064),(774,1106)):
            turn('lug',(x,-640,z),Y,[(0,2),(0,6),(25,6),(27,5),(27,2)],BLACK,16)
            screw(P(x,-640,z),-Y)
        turn('output',(744,-640,1098),-Y,[(0,.1),(0,7.4),(2,7.4),(3,5),(3,.1)],ALLOY,16)
        box('gear boss',(724,-644,1068),(747,-636,1080),DARK,G,3)
        for x,z in ((722,1089),(751,1066),(764,1085)):
            turn('rivet',(x,-640,z),-Y,[(0,.1),(0,1.8),(.8,2.2),(1.4,.1)],BOLT,8)
        connector('A24',D,(744,-626,1057),X,-Y,N['INS'],25,14,
                  {1:'Y-G',2:'G-R',3:'L-R',4:'G-W',5:'LG-B'},11,
                  .92,insert_color=SHELL)

def blower(shell):
    blower_case(shell)
    motor()
    controller()
    inlet()

# Front air conditioning. W×H×L in NCF147E, BE-257 is 266.2 ×
# 255 × 90 for the original core. The face of the 2006 replacement
# (88501-60190) retains a 90 mm stack. Installation angles, tube pitch,
# the molded condensate tray and the corner clearance are approximate.
CAPS='Evaporator tube clamps'
GS='Evaporator tube grommet'
QS='Evaporator tube seals'
VS='Front expansion valve seals'
DH='Evaporator drain hose'
DG='Evaporator drain hose grommet'
PIPEC=(609,-351,1000)
DRAIN=(710,-288)
YL=-351
PORTS=((984,5.7),(1016,9.35))

def foot_opening(vertices,faces,zfloor,carpet=False):
    # Punched opening perpendicular to the sloping toe board. The two
    # skins are separated vertically, so their hole centers are offset.
    from lc_lib import triangulate
    o,d=drain_axis(zfloor)
    p=np.asarray(vertices,float)
    x,y=p[:,:2].T
    x0=x[x<672].max()
    x1=x[x>746].min()
    local=(x>=x0)&(x<=x1)
    y0=y[local & (y<-321)].max()
    y1=y[local & (y>-257)].min()
    local&=(y>=y0)&(y<=y1)
    def edge(mask,axis,sign):
        ids=np.flatnonzero(local&mask)
        return p[ids[np.argsort(sign*p[ids,axis])],:2]
    border=np.vstack((edge((y==y0)&(x<x1),0,1),edge((x==x1)&(y<y1),1,1),
                    edge((y==y1)&(x>x0),0,-1),edge((x==x0)&(y>y0),1,-1)))
    center=o+(14*d[2]*d if carpet else 0)
    a=np.arange(36)*math.tau/36
    aperture=np.c_[center[0]+d[2]*np.cos(a)*(15 if carpet else 13.35),
                    center[1]+np.sin(a)*(15 if carpet else 13.35)]
    points,tris=triangulate([border,aperture],6.)
    left=[face for face in faces if not all(local[i] for i in face)]
    used=sorted({i for face in left for i in face})
    index={k:i for i,k in enumerate(used)}
    verts=[vertices[i] for i in used]
    fs=[tuple(index[i] for i in face) for face in left]
    key=lambda v:(round(float(v[0]),3),round(float(v[1]),3))
    existing={key(v):i for i,v in enumerate(verts)}
    ids=[]
    for a,b in points:
        k=key((a,b))
        if k not in existing:
            existing[k]=len(verts)
            verts.append((a,b,zfloor(float(a),float(b))-(0 if carpet else 14)))
        ids.append(existing[k])
    fs.extend(tuple(ids[i] for i in f[::-1]) for f in tris)
    return verts,fs

def drain_axis(zfloor):
    x,y=DRAIN
    d=P(zfloor(x-1,y)-zfloor(x+1,y),0,2)
    return P(x,y,zfloor(x,y)-14),d/np.linalg.norm(d)

def drain(zfloor):
    # The stub projects through the angled toe board on the right,
    # inboard of the rear A/C lines. Keep the bore open at the outlet.
    o,d=drain_axis(zfloor)
    with part(DG,G,'estimated',45,'Two lips at the toe board',out=-d,move=DH):
        turn('gland',o,d,[(-5,9.8),(-5,15),(-2.8,18),(-1,18),
             (-.9,13.1),(1,13.1),(1,16.6),(3.3,15.4),(4,14),
             (10.5,14),(10.5,9.8)],RUBBER,32)
    with part(DH,G,'estimated',52,'Slide off the drain on the bottom of the case',out=-Z):
        path=bend([(739,-288,813.6),(739,-288,794),o+17*d,o-22*d,
                   (676,-286,739),(663,-282,726),(661,-280,709)],11)
        hollow('condensate hose',path,6.6,9.55,HOSE,G,22)
        turn('flare',(739,-288,814),-Z,[(0,6.6),(0,11.6),(8,11.6),(13,9.55),(13,6.6)],RUBBER,22)
        turn('lip',path[-1],P(-2,2,-17),[(-6,9.2),(-6,10),(-2,10.5),(0,9.55),(0,9.2)],RUBBER,22)

def flange(name,x0,x1,y0,y1,z0,z1,r,w,m):
    def ring(x,g):
        return [(x,y,z) for y,z in rrect(y0+g,y1-g,z0+g,z1-g,max(.75,r-g),5)]
    loft(name,[ring(x0,0),ring(x1,0),ring(x1,w),ring(x0,w),ring(x0,0)],
         m,G,caps=False,sharp=34)

def braid(name,block,axis,r,section,metal):
    # One smooth torus, with a single seam on the underside.
    d=np.array(axis,float)
    t= np.cross(d,Z) if abs(d[2])<.9 else X
    v=np.cross(d,t)
    loops=[]
    for a in np.linspace(0,math.tau,11):
        loops.append([np.asarray(block)+(r+section*math.cos(a))*(math.cos(b)*t+math.sin(b)*v)+
                      section*math.sin(a)*d for b in np.arange(24)*math.tau/24])
    loft(name,loops,metal,G,caps=False,sharp=63)

def cooler(shell):
    from lc_cabin import zfloor
    with part(C,G,'estimated',41,'Four screws and two nuts',out=X,
              move='Instrument panel reinforcement; Automatic antenna relay; Evaporator tube clamps'):
        # Three openings in the molded case. The core slides in from
        # the cabin end. The two-piece element is not standard on U.S.
        # Land Cruisers. The solid cover is therefore modeled here.
        shell('pan',(617,-358,823),(883,-212,1104.7),8,3,LID,[
            ((870,-351,831),(889,-219,1101)),
            ((728,-367,865),(860,-350,1032)),
            ((653,-225,854),(872,-206,1085)),
            ((611,-364,951),(624,-317,1050)),
            ((615,-370,955),(709,-331,1050))])
        # Two screwed-together halves, with an eight-screw end lid.
        flange('housing lip',879,883.4,-359,-211,822,1104.7,9,6,LID)
        for z in (840,1088):
            box('seal rail',(628,-357,z),(876,-348,z+3),LID,G,.9)
        for x in (647,698,752,814,860):
            box('tray rib',(x,-348,820),(x+3,-222,824),LID,G,.8)
        # Air passes from the blower on vehicle right to the heater on
        # vehicle left. Foam seals close the joint to the neighboring box.
        for x0,x1,z0,z1 in ((647,881,848,855),(647,881,1084,1091),
                           (647,654,854,1084),(874,881,854,1084)):
            box('air seal',(x0,-212,z0),(x1,-206,z1),FELT,G,1)
        for i in (642,660,670):
            box('rib',(i,-358,855),(i+2,-355,939),LID,G,.85)
        for i in (-343,-227):
            box('shelf',(623,i,829),(879,i+6,834),FELT,G,1.5)
        # Drain spigot below the pan and two locating feet.
        turn('drain spigot',(739,-288,823),-Z,[(-2,4.6),(-2,7.9),(7,7.9),
             (9,6.1),(18,6.1),(19,6.3),(20,5.5),(20,4.6)],LID,20)
        for x,y,z in ((696,-323,1106),(744,-271,1106)):
            box('upper ear',(x-11,y-4,z-1),(x+12,y+6,z+24),LID,G,3)
            bolt((x+12,y,z+14),6,'x',1,G,BOLT,'nut')
        for x,y,z in ((795,-332,1106),(717,-225,1106),(807,-337,821),(746,-224,821)):
            sg=1 if z>990 else -1
            box('clip',(x-14,y-6,z-6),(x+3,y+6,z+6),LID,G,2)
            screw(P(x+3,y,z),X)
        for y,z in COVER_FX:
            turn('boss',(883,y,z),-X,[(0,2),(0,5.25),(1,5.25),(1.8,4.5),(1.8,2)],LID,14)
    cover()
    evaporator()
    expansion()
    valve_tubes()
    drain(zfloor)
    antenna()

COVER_FX=((-342,826),(-284,826),(-227,826),(-215,964),
          (-227,1095),(-284,1095),(-342,1095),(-351,964))

def cover():
    with part(L,G,'estimated',37,'Eight screws. Release the thermistor connector clamp.',out=X,move=R):
        box('molded cover',(883.5,-358,823),(888,-212,1104.7),LID,G,3)
        cut(box('loom notch',(882,-235,884),(897,-225,894),BLACK,G,2))
        flange('rim',886,891,-358,-212,823,1104.7,9.5,2.5,LID)
        for y,z in COVER_FX:
            turn('boss',(888,y,z),X,[(0,2),(0,5.5),(4.5,5.5),(5,4.8),(5,2)],LID,16)
            screw(P(893,y,z),X)
        for z in (856,875,1007,1021,1060):
            box('rib',(887,-349,z),(889.8,-219,z+2),LID,G,.7)
        for y in (-337,-330,-317,-225):
            box('reinforcing bead',(887,y,844),(890,y+2,1087),LID,G,.7)
        for z in (904,1011):
            turn('relay standoff',(888,-272,z),X,[(0,2),(0,8),(11.5,5.75),(11.5,2)],LID,16)
        box('clip',(887,-262,880),(898,-240,886),LID,G,1.7)
        box('pad',(889,-306,847),(890,-274,864),FELT,G,1)
        box('raised panel',(888,-348,907),(890,-323,1062),LID,G,1)
        for z in np.arange(913,1059,14):
            box('flute',(889,-345,z),(891,-326,z+1.6),DARK,G,.65)

def evaporator():
    # Multi-flow core, paired headers, vertical pressed tube stacks,
    # corrugated fins and removable clip-on thermistor on the outlet side.
    # Represent the 3.5 mm fins at half density for the mobile viewer.
    with part(E,G,'estimated',35,'In the cooler case behind No.1 cover',out=X,move=L):
        for z in (844,1088.2):
            for y in (-304,-259):
                box('tank',(625,y-22,z-11),(880,y+22,z+11),ALLOY,G,6)
                for x in (625,879):
                    box('end',(x,y-20,z-9),(x+1,y+19,z+9),ALU,G,3)
            for y in (-320,-278,-242):
                box('row',(626,y,z-10.2),(879,y+2,z+10.2),ALU,G,1.8)
        for x in (625,878):
            box('rail',(x,-326,850),(x+2,-236,1083),ALLOY,G,.9)
            for y in (-325,-241):
                box('bead',(x-1.2,y,850),(x+2,y+4,1083),ALLOY,G,1.1)
        for x in np.arange(630,878,8):
            for y in (-325,-280):
                box('fold',(x-1.3,y,843),(x+1.3,y+43,1088),ALU,G,.95)
            # Alternating corrugation across each channel. Double-sided
            # ribbon has no large hidden end caps.
            a=np.linspace(854,1078,65)
            loft('fin',[[(x+(1.1 if i%2 else 6.9),y,z) for y in (-324,-238)]
                        for i,z in enumerate(a)],COREM,G,caps=False,closed=False,sharp=36)
        for z,r in PORTS:
            p=P(679,YL,z)
            hollow('stub',bend([p,p+10*X,p+24*X+13*Y,p+24*X+27*Y],9),r-1,r,ALLOY,G,16)
            turn('head fitting',p,X,[(0,r+.2),(0,r+2.3),(7,r+2.3),(9,r+1.8),
                                     (9,r+.2)],ALU,24)
        box('block',(679,-365,972),(687,-337,1029),ALU,G,2)
    with part(W,G,'estimated',40,'Retained between fins, A19 plug',out=Y,move=E):
        # Tip is retained in a fin gap, with the cable dressed across the
        # outlet face and through the edge recess in the end cover.
        box('tip',(720,-246,975),(724,-231,981),BLACK,G,1)
        turn('tip barb',(722,-239,978),Y,[(-.5,.1),(-.5,4),(1.4,5),(2.5,4),(2.5,.1)],DARK,12)
        tube('sheath',bend([(722,-231,978),(746,-229,974),(820,-230,941),
             (841,-231,904),(859,-230,889),(902,-230,889),(901,-244,891)],8),
             1.93,HOSE,G,10,transport=True)
        box('clamp',(889,-259,884),(896,-242,896),LOCK,G,1)
        connector('A19',D,(904,-245,891),Y,Z,N['EVS'],15,10,
                  {1:'Y-G',2:'GR-B'},10,.88,insert_color=SHELL)

def expansion():
    with part(V,G,'estimated',39,'Two 5 mm hexagon-socket bolts through the common plate',
              '3.5',out=-X,move=GS):
        box('valve',(650,-365,971),(678.7,-337,1030),ALLOY,G,2.5)
        for z,r in PORTS:
            cut(tube('bore',[(648,YL,z),(680,YL,z)],r+.12,ALLOY,G,24))
        turn('actuator',(664,YL,1029),Z,[(0,.1),(0,13),(4,13),(4,16),
             (6,17.4),(7,17.4),(7,15),(11,12),(12,7),(12,.1)],STEEL,24)
        turn('plug',(664,YL,972),-Z,[(0,.1),(0,9),(6,9),(8,6),(8,.1)],BRASS,16)
        turn('nut',(664,YL,972),-Z,[(2,6),(2,10),(6,10),(6,6)],ALLOY,6)
        for dy in (-8.4,8.4):
            p=P(641.8,YL+dy,998)
            turn('bolt',p,-X,[(0,.1),(0,5.4),(5,5.4),(6,4.7),(6,.1)],BOLT,18)
            turn('recess',p,-X,[(5.94,.1),(5.94,2.88),(6.1,2.88),(6.1,.1)],DARK,6)
    with part(VS,G,'estimated',40,'Four new O-rings at the valve, two at each mating face',out=Y,move=V):
        for z,r in PORTS:
            for x in (650.1,678.8):braid('valve seal',(x,YL,z),X,r-.91,.85,SEAL)

def valve_tubes():
    with part(T,G,'estimated',39,'Two hexagon-socket bolts clamp the valve and tube to the evaporator',
              '3.5',out=-X,move=GS):
        box('plate',(642,-365,972),(649.7,-337,1030),ALLOY,G,2.5)
        for z,r in PORTS:
            hollow('tube',[(576.18,YL,z),(649.7,YL,z)],r-1.2,r,ALLOY,G,26)
            turn('capture land',(576,YL,z),X,[(.2,r-.4),(.2,r+1),(2,r+1.5),(6,r+.5),
                (6,r),(12,r),(12,r-.4)],ALU,24)
            turn(' collar',(642,YL,z),-X,[(0,r-.2),(0,r+2),(3,r+2),(5,r+.8),(7,r-.2)],ALLOY,20)
    with part(GS,G,'estimated',40,'Seals both pipes to the dash opening',out=-X,move=CAPS):
        for x,w,h,r in ((596,625,24,5),(603,606,35,8),(612,616,36,8),
                      (618,623,33,10),(625,632,27,10)):
            q=rrect(-h,h,-h-14,h+14,r,4)
            loft('rubber block',[[(dx,YL+y,1000+z) for y,z in q] for dx in (x,w)],RUBBER,G)
        for z,r in PORTS:
            cut(tube('bore',[(594,YL,z),(635,YL,z)],r+.23,RUBBER,G,26))
            turn('packing',(597,YL,z),-X,[(0,r+.25),(0,r+6),(4,r+4),(5,r+2),(5,r+.25)],HOSE,24)
    with part(QS,G,'estimated',40,'Two new seals per pipe at the dash connections',out=-X,move=CAPS):
        for z,r in PORTS:
            for x in (561,570):braid('seal',(x,YL,z),X,r+.4,.92,SEAL)
    with part(CAPS,G,'estimated',45,'Two piping clamps. Use the correct release tool on each line.',out=-Z):
        for z,r in PORTS:
            ir=12.5 if z>1000 else 8.8
            # Section the clamp to leave its pawls and the release
            # windows visible. Shape of the release tab is illustrative.
            c=P(568,YL,z)
            def f(dx,a,r):return c+dx*X+r*(Y*math.cos(a)+Z*math.sin(a))
            loft('clip',[[f(dx,a,ir+g) for dx,g in ((-14,0),(-14,2),(-11,2.9),
                  (11,2.9),(14,2),(14,0))]for a in np.linspace(-1.42,4.58,32)],SHELL,G)
            for th in (-1.4,4.56):
                loft('lip',[[f(dx,a,ir+g) for dx,g in ((-7,0),(-7,6.5),(7,6.5),(7,0))] for a in (th,th+.145)],SHELL,G)
            for th in (0,math.pi):
                loft('tab',[[f(dx,a,ir+g) for dx,g in ((-6,2.6),(-5,4),(5,4),(6,2.6))]
                       for a in np.linspace(th-.31,th+.31,5)],LOCK,G)
                loft('detent',[[f(dx,a,ir+g) for dx,g in ((-2.5,3.8),(-2.5,4.6),
                        (3.6,4.6),(3.6,3.8))] for a in (th-.17,th+.17)],DARK,G)

def antenna():
    with part(R,'Body electrical','estimated',36,'Two screws on No.1 cooler cover. Unplug A30 first.',
              out=X,move='Glove compartment door'):
        box('relay',(900,-304,916),(928,-239,999),BLACK,G,3)
        box('cover',(924,-304.5,915.5),(929,-238,999.5),DARK,G,1.7)
        box('lid',(928,-302,917),(929.6,-240,998),BLACK,G,1)
        for z in (904,1011):
            box('ears',(899.6,-282,z-10),(903,-262,z+10),STEEL,G,2)
            box('fold',(900,-277,min(z,957)),(904,-267,max(z,957)),STEEL,G,.7)
            screw(P(904,-272,z),X)
        for y in (-299,-245):
            for z in (922,993):
                turn('pin',(930,y,z),X,[(-2,.1),(-2,1.55),(.1,1.55),(.2,.1)],DARK,10)
        connector('A30',D,(916,-237,958),Z,X,N['ANT30'],45,17,
                  {1:'L-Y',3:'L-Y',4:'L-Y',5:'W-B',6:'L-W',7:'B-W',9:'L-W',
                   10:'W',11:'B',12:'R',14:'B-R',17:'GR'},11,.83,insert_color=SHELL)
