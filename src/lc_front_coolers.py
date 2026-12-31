"""2006 U.S. external fluid coolers, with the radiator connections.

RM000001BZC000X / RM000001BZB000X, RM000000V2L003X, U.S. EPC
32906/32910/32941/32942/32943/44402. Lines are illustrative. ATF
passes through the radiator lower tank first. Two tubes and FIVE
clipped hoses, not two continuous tubes piercing the radiator core.
See knowledge/MODEL.md for routing references and limitations.
"""
import numpy as np
from lc_lib import pipe, box, part, bolt, lathe_x, tube, loft
from lc_frame import turn
from lc_engine import HOSE, BOLT
from lc_mat import STEEL, DARK, BLACK, BRASS, ALLOY, mat

G='Driveline'
A='Steering'
E='Transmission oil cooler'
P='Power steering oil cooler'
OX=mat('Cooler frame coating',(60,58,57),.55,.48)
PL=mat('Cooler plate alloy',(125,124,120),.73,.51)
SL=mat('Spring band',(136,141,134),.74,.4)
x0=-681
def sleeved_path(p,w,first=None,last=None):
    # Hold the cylindrical ends straight through the actual rolled
    # barbs. Only blend toward the flexible run beyond the clamp.
    p=np.array(p,float)
    for path,params in ((p,first),(p[::-1],last)):
        if not params:continue
        u,span=params
        u=np.asarray(u,float)/np.linalg.norm(u)
        travel=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
        k=np.clip((travel-span)/w,0,1)
        k=(k*k*(3-2*k))[:,None]
        line=path[0]+u*travel[:,None]
        path[:]=line+(path-line)*k
    return p

def sleeved_hose(p,r,i,w,first=None,last=None,name='oil hose',g=A):
    from lc_lube import hollow
    p=sleeved_path(p,w,first,last)
    if g==G:
        # The flexible hose expands locally around each rolled bead.
        # Relieve only the inner wall. Keep all endpoints and OD.
        along=np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
        span=np.minimum(along,along[-1]-along)
        i=np.interp(span,[0,5,10,18,22],[i,i,7.18,7.18,i])[:,None,None]
    hollow(name,p,i,r,HOSE,g,26)
    return p

def steering_sleeve(q,large):
    """Common centerline for the model bore and the flow display."""
    from lc_lib import curve
    return sleeved_path(curve(q,4.5),22,
                        (np.subtract(q[1],q[0]),34 if large else 29),
                        (np.subtract(q[-2],q[-1]),22 if large else 34))

def hose(q,g=G,r=8.6):
    if g==A:
        from lc_lube import hollow
        hollow('oil hose',steering_sleeve(q,r>10),9.7 if r>10 else 8.54,r,HOSE,g,26)
    else:
        from lc_lib import curve
        # The lower tank, hard lines and forward cooler all have
        # beaded tubes under the hoses. Leave the bores open.
        # Each of the five ATF hoses has square seating at both
        # ends. Leave the hard points on the nipple axes. A measured
        # 24 mm long visual barb needs a straight section through it.
        q=np.asarray(q,float).copy()
        for path in (q,q[::-1]):
            a=path[1]-path[0]
            k=np.argmax(np.abs(a))
            d=np.eye(3)[k]*np.sign(a[k])
            path[1]=path[0]+d*max(28.,abs(a[k]))
            if path[0,0]==-540:path[0]+=.14*d
        sleeved_hose(curve(q,4),r,6.17,13,
              (np.subtract(q[1],q[0]),26),(np.subtract(q[-2],q[-1]),26),g=g)
    for a,b in ((q[0],q[1]),(q[-1],q[-2])):
        d=np.subtract(b,a).astype(float)
        d/=np.linalg.norm(d)
        # Seat the ATF bands behind the bead on the straight neck.
        a=np.array(a)+d*(7.45 if g==G else 13.)
        e=np.cross(d,(0,0,1))
        if np.linalg.norm(e)<.2:e=np.cross(d,(0,1,0))
        e/=np.linalg.norm(e)
        u=np.cross(d,e)
        if u[2]<0:u=-u
        turn('clip band',a,d,[(-4,r),(-4,r+1.35),(4,r+1.35),(4,r)],SL,20)
        for k in (1,-1):
            loft('tabs', [[a+u*j+k*e*w+d*h for h,w in ((-2,f),(-2,f+1.5),
                    (2,f+1.5),(2,f))] for j,f in ((r,1),(r+4,1.6),(r+6,3.2))],SL,g)
        turn('witness mark',a,d,[(6,r-.15),(6,r+.08),(7.4,r+.08),(7.4,r-.15)],SL,18)
def nipple(p,d,m=PL):
    turn('rolled barb',p,d,[(-1,4.6),(-1,6),(12,6),(13,6.9),
        (15,6.9),(17,6),(24,6),(24,4.6)],m,16)
# The lower tank has two separate barbs and an internal oil passage.
# The drawings do not specify an exchanger cutaway or core dimensions.
def tank():
    for y in (273,-170):
        z=570 if y>0 else 578
        p=(-548,y,z)
        turn('washer',p,(1,0,0),[(-2,6),(-2,14),(2,14),(2,6)],BRASS)
        turn('union',p,(1,0,0),[(2,6),(2,11),(8,11),(8,6)],BOLT,6)
        nipple((-540,y,z),(1,0,0),BRASS)
    for z in (558,597):
        box('folded lip',(-600,-360,z-1.3),(-547,360,z+1.3),PL,'Cooling',1)
    for y in range(-348,356,22):
        for z in (600,998):
            box('crimp tab',(-557,y,z-5),(-546,y+11,z+6),PL,'Cooling',1)
def shroud():
    # Retainer for the two No.1 oil tubes, below the RH radiator hose.
    box('tube support',(-478,-201,589),(-463,-188,677),OX,'Cooling',2)
    box('strap',(-478,-225,585),(-463,-177,590),OX,'Cooling',1)
    for y,z in ((-184,557),(-212,555)):
        turn('retainer',(-470,y,z),(1,0,0),[(-7,6.7),(-7,10),(7,10),(7,6.7)],BLACK,18)
        box('stalk',(-475,y-3,z+9.8),(-465,y+3,586),OX,'Cooling',1)
def cooler():
    # Plate stack and mounting brackets, two upper and two lower,
    # with the hose stubs facing the RH side of the truck.
    with part(E,G,'estimated',50,out=(-1,0,0),
              move='Radiator grille; '+P+'; '+E+' inlet hose; '+E+' outlet hose'):
        x=x0
        for y in (54,308):
            for z in (759,998):
                box('header cap',(x-9,y-13,z-2.5),(x+9,y+13,z+2.5),PL,G,2)
            turn('header',(x,y,759),(0,0,1),[(0,.2),(0,10),(239,10),(239,.2)],PL,24)
        for k in range(20):
            z=764+k*12.
            box('plate',(x-9,40,z-2.65),(x+9,322,z+2.65),PL,G,2.6)
            box('rim',(x-9.5,41,z-.6),(x+9.5,321,z+.6),SL,G,.55)
            if k<19:
                for side in (-1,1):
                    tube('fin',[(x+4*side,65+3.85*i,z+(3 if i%2 else 9)) for i in range(61)],
                         .64,PL,G,4)
        for y,z,s in ((112,996,1),(242,996,1),(80,761,-1),(281,761,-1)):
            box('mount',(x-13,y-24,z-2),(x+12,y+24,z+2),STEEL,G,1)
            h=z+s*25
            box('bracket',(x-13,y-13,min(z,h)-1),(x-10,y+13,max(z,h)+1),STEEL,G,1)
            box('lug',(x-13,y-13,h-8),(x-10,y+13,h+8),STEEL,G,1)
            for k in (-1,1):
                bolt((x,y+17*k,z+2*s),6,'z',s,G,BOLT)
            bolt((x-13,y,h),8,'x',-1,G,BOLT)
        pipe('top port',[(x,47,993),(x,26,993),(x,18,985),(x,18,959)],6,PL,G,16,step=4)
        nipple((x,18,959),(0,0,-1))
        pipe('bottom port',[(x,49,764),(x,37,764),(x,30,758),(x,17,756)],
             6,PL,G,16,step=4)
        nipple((x,17,756),(0,-1,0))
    with part(E+' pipe bracket',G,'estimated',45,out=(-1,0,0),
              move='Radiator grille; '+P):
        for k in (0,1):
            # At the right radiator support the lower pipe feeds the
            # upper cooler nipple via the long inlet hose. The shorter
            # outlet hose connects to the upper return pipe. The bend
            # between these two parallel runs swaps their vertical order.
            z=802-k*26
            xl=-686+9*(1-2*k)
            q=[(-475,-422,z),(-553,-422,z),(-655,-422,z),(-680,-409,z),
               (xl,-380,z-14),(xl,-354,750+1*k),(xl,-332,716+24*k),
               (-686,-292,705+25*k),(-686,-250,705+25*k),(-686,-147,705+25*k)]
            pipe('paired tube',q,6,OX,G,16,step=6)
            nipple(q[0],(1,0,0),OX)
            nipple(q[-1],(0,1,0),OX)
        for y,z in ((-420,788),(-212,717)):
            box('brace',(-679,y-8,z-19),(-666,y+8,z+20),OX,G,2)
            box('foot',(-679,y-7,z+14),(-662,y+20,z+34),OX,G,3)
            bolt((-680,y+8,z+25),6,'x',-1,G,BOLT)
    with part(E+' inlet hose',G,'estimated',50,out=(-1,0,0)):
        hose([(-686,-146,730),(-686,-117,730),(-694,-79,741),(-702,-44,779),
              (-709,-23,846),(-706,-8,875),(-689,14,904),(-681,18,934),(-681,18,959)])
    with part(E+' outlet hose',G,'estimated',50,out=(-1,0,0)):
        hose([(-686,-146,705),(-686,-116,705),(-691,-76,711),(-691,-31,744),
              (-681,-9,756),(-681,17,756)])
def hoses():
    with part(E+' hose, to radiator',G,'estimated',50,out=(0,0,-1)):
        hose([(-481,-184,557),(-507,-184,557),(-539,-170,533),(-556,-129,523),
              (-558,-36,512),(-558,110,512),(-551,181,516),(-520,242,522),
              (-495,273,547),(-508,273,568),(-540,273,570)])
    with part(E+' hose, from radiator',G,'estimated',50,out=(0,0,-1)):
        hose([(-540,-170,578),(-515,-170,578),(-504,-178,579),(-504,-210,587),
              (-505,-260,624),(-505,-301,619),(-499,-350,616),(-482,-405,636),(-473,-423,689),
              (-447,-422,738),(-442,-422,760),(-452,-422,776),(-475,-422,776)])
    with part(E+' hose, return',G,'estimated',50,out=(0,0,-1)):
        hose([(-481,-212,555),(-512,-212,555),(-523.2,-243,548),
              (-523.2,-291,544),(-523.2,-329,552),
              (-475,-355,582),(-463,-366,626),(-459,-383,679),(-458,-387,725),
              (-440,-386,765),(-431,-393,790),(-445,-420,802),(-475,-422,802)])
# Follow each hose and its own port when tracing rack return flow in the viewer.
PS_LOOP=[(-475,-453,789),(-552,-453,789),(-654,-453,789),(-710,-412,790),
           (-725,-337,771),(-727,-293,757),(-727,-112,757),(-727,-90,758),
           (-727,-77,746),(-727,-86,734),(-727,-112,733),(-727,-252,733),
           (-728,-284,723),(-728,-284,713),(-728,-254,706),(-729,-95,706),
           (-729,-76,701),(-730,-77,687),(-730,-95,682),(-730,-285,682),
           (-730,-321,686),(-722,-375,733),(-712,-412,762),(-672,-452,765),
           (-564,-453,765),(-475,-453,765)]
PS_RETURN=[(-475,-453,789),(-431,-453,789),(-387,-451,824),(-340,-437,873),
           (-266,-434,884),(-202,-420,904),(-166,-424,918),(-115,-427,939),
           (-92,-435,946),(-74,-456,949),(-74,-488.6,949)]
def steering():
    # The rack return goes to the tube cooler, then to the reservoir.
    with part(P,A,'estimated',55,out=(-1,0,0),move='Radiator grille'):
        q=PS_LOOP
        pipe('cooling loop',q,5.7,OX,A,14,step=6)
        for a in (q[0],q[-1]):nipple(a,(1,0,0),OX)
        for y,z in ((-448,790),(-62,720)):
            x=-696 if y==-448 else -730
            box('strap',(x+5,y-8,z-21),(x+8,y+8,z+9),OX,A,1)
            box('lug',(x+5,y-14,z+7),(x+8,y+13,z+26),OX,A,2)
            bolt((x+5,y,z+17),6,'x',-1,A,BOLT)
        for y in (-245,-116):
            box('spacer',(-732,y-7,680),(-725,y+7,759),BLACK,A,3)
    with part(P+' return hose',A,'estimated',60,out=(0,0,1)):
        hose(PS_RETURN,A,9.0)
        pipe('protection',PS_RETURN[2:9],9.9,BLACK,A,18,step=6)
        for a,b in ((PS_RETURN[2],PS_RETURN[3]),(PS_RETURN[8],PS_RETURN[7])):
            turn('tape',a,np.subtract(b,a),[(-1,9.3),(-1,10.2),(13,10.2),(13,9.3)],OX,18)
