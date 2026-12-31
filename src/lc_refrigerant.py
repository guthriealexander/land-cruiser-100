"""Dual air conditioning. US UZJ100 2006, 87-18 plates 877602, 877603.

Pipe identities, order, nature of attachments and end connections come from
the parts plates and RM0010U. Paths and support stations are estimates,
constrained by the modeled panels and frame. Do not use as bending templates.
"""
import math
import numpy as np

import lc_compressor as cp
import lc_condenser as cond
from lc_compressor import X,Y,Z,G,unit,bent,sleeve,turn
from lc_lib import loft,box,part,tube,cut
from lc_mat import ALLOY,BLACK,RUBBER,SATIN,STEEL,mat
from lc_engine import ALU,BOLT,HOSE

H = 'A/C liquid tube, front feed'
P = 'A/C liquid tube, to the cooling unit'
C = 'A/C liquid tube, rear, beyond the condenser'
J = 'A/C liquid tube, rear, across the dash'
K = 'A/C liquid tube, rear, in the engine bay'
T = 'A/C suction tube, rear, in the engine bay'
L = 'A/C liquid tube, rear, by the right sill'
M = 'A/C liquid tube, rear, under the floor'
FLEX = 'A/C suction hose, rear'
B = 'A/C suction tube, rear, by the right sill'
A = 'A/C suction tube, rear, under the floor'
GUARD = 'Rear A/C pipe protector'
CL = 'Rear A/C pipe clamps'
FCL = 'A/C liquid tube clamps'
COAT = mat('A/C protector finish',(68,68,64),.6,.51)
LINER = mat('Refrigerant line buffer',(34,36,36),0,.72)

# Start at the liquid outlet of the pressure switch block. The branch
# travels under the battery tray beside the front feed (four paired clips).
# The high and low branches join different ports of the rear cooling unit.
TEE=np.array([-560.,510.,770.])
LP=np.vstack([[cond.SWITCH+14*Y],bent([TEE,(-506,527,820),(-415,520,804),(-246,529,822),(-120,550,866),
         (125,615,980),(172,640,1010),(234,673,1057),(335,675,1068),(425,630,1081),(524,580,1120),(560,539,1130),
         (544,-292,1124),
         (535,-311,1016),(510,-309,979),(498,-351,984),(576,-351,984)],24)])
LR=bent([TEE,(-559,505,838),(-494,508,830),(-412,501,805),(-244,510,823),
         (-118,532,867),
         (31,562,909),(121,575,944),(155,599,988),(205,632,1034),(241,650,1057),(274,655,1060),(318,650,1062),(368,643,1120),
         (419,653,1127),(540,600,1145),(561,558,1151),(563,264,1164),(570,-52,1166),
         (542,-256,1174),(531,-492,1180),(554,-528,1118),(560,-693,965),(581,-536,869),
         (578,-531,655),
         (600,-547,625),(665,-547,621),(682,-620,594),(682,-710,579),(775,-710,579)],36)
SR=bent([cp.REAR_TEE,(548,-372,1100),(530,-397,1075),(530,-492,1065),(566,-543,1085),
         (591,-684,956),(552,-689,928),(545,-609,927),(555,-532,875),(555,-528,622),
         (610,-526,578),(670,-536,561),(707,-652,546),(707,-731,546),(775,-731,546)],35)
LF=bent([LR[-1],(864,-710,579),(1262,-730,562),(1302,-756,560),(1430,-756,559),
         (1495,-735,550),(1562,-734,550),(1690,-748,562),(2110,-742,578),(2312,-721,662),
         (2517,-641,662),(3236,-654,662),(3390,-854,742),(3390,-854,799)],51)
SF=bent([SR[-1],(907,-731,546),(1090,-733,537),(1380,-720,524),(1450,-720,524),
         (1494,-676,521),(1518,-676,521),(1575,-742,521),(1739,-751,520),(1875,-758,552),
         (2042,-763,568),(2124,-757,566),(2304,-716,624),(2509,-615,663),(2670,-643,704),
         (3100,-637,677),(3199,-626,666),
         (3232,-617,648),(3357,-752,718),(3414,-854,738),(3414,-854,799)],40)


def locate(path,axis,v):
    """First crossing of a station, including tubes that double back."""
    u=path[:,axis]
    i=np.flatnonzero(((u[1:]-v)*(u[:-1]-v)<=0) & (np.diff(u)!=0))[0]
    delta=path[i+1]-path[i]
    return i,path[i]+delta*((v-u[i])/delta[axis]),unit(delta)


def split(path,axis,v):
    i,p,d=locate(path,axis,v)
    return np.vstack((path[:i+1],p)),np.vstack((p,path[i+1:]))


# Unions on straight tangents, staggered to allow for both wrench flats.
paths={}
paths[H],paths[P]=split(LP,0,470)
paths[C],rem=split(LR,0,501)
paths[J],paths[K]=split(rem,1,-369)
paths[T]=SR
paths[L],paths[M]=split(LF,0,2230)
paths[FLEX],rest=split(SF,0,1413)
paths[B],paths[A]=split(rest,0,2190)
# Flexible hose in the center of the suction subassembly. The diameter
# and the length between crimps differ from the formed aluminum ends.
tip,rem=split(paths[FLEX],0,877)
rubber,end=split(rem,0,1254)


def model_paths():
    paths_all={**cp.LINES,cond.LIQ:cond.LINE,**paths}
    return {n:np.round(v,3).tolist() for n,v in paths_all.items()}


def male(p,d,r):
    # The small ring on the end is the seat of the mating flare nut.
    sleeve('flare neck',p,d,-20,-14,r-.05,r+1.65,ALLOY,18)
    sleeve('counterhold',p,d,-14,-4,r-.05,r+4.7,ALU,6)
    sleeve('flared end',p,d,-4,-.04,r-.05,r+2,STEEL,18)
    for a in (-3.6,-2.4,-1.2):
        sleeve('thread',p,d,a,a+.47,r+1.96,r+2.39,BOLT,18)


def formed(name,path,r,material=ALLOY):
    tube(name,path,r,material,G,18 if r>=8 else 16,transport=True)


def line(n):
    p=paths[n]
    r=8.0 if n in (T,FLEX,A,B) else 4.5
    out=-Z if n in (L,M,FLEX,B,A) else Z
    first=CL if n in (K,T,L,M,FLEX,B,A) else FCL
    if n in (M,A):first='Rear cooler tube plate; '+CL
    if n in (K,L,T,FLEX):first=GUARD+'; '+CL
    if n==P:first='Evaporator tube clamps; '+FCL
    with part(n,G,'estimated',80,out=out,move=first):
        if n==FLEX:
            formed('front end',tip,r)
            formed('rubber section',rubber,11.6,HOSE)
            formed('rear end',end,r)
            cp.crimp(rubber[0],unit(rubber[1]-rubber[0]),11.6)
            cp.crimp(rubber[-1],unit(rubber[-2]-rubber[-1]),11.6)
        elif n==T:
            # The pipe inserts into D at the rear take-off.
            formed('suction branch',np.vstack([p[0]-5*Y,p[1:]]),r)
        elif n==C:
            d=unit(p[1]-p[0])
            formed('rear take-off',np.vstack([p[0]+10.02*d,p[1:]]),r)
        elif n==H:
            formed('switch neck',[p[0],TEE],r)
            formed('liquid line',p[1:],r)
        else:
            formed('formed line',p,r)
        if n==H:
            d=unit(LR[1]-LR[0])
            sleeve('take-off',TEE,d,-3,10,.18,6.55,ALU,22)
            sleeve('bead',TEE,d,6,9.4,6.5,7.2,SATIN,22)
            sleeve('swage',TEE,unit(p[2]-TEE),5,12,4.4,5.85,ALU)
        elif n==T:
            cp.union(p[0]-18.1*Y,-Y,r)
        elif n!=C:
            cp.union(p[0],unit(p[1]-p[0]),r)
        if n==P:
            c=p[-1]
            sleeve('land',c,X,-24,-.2,4.4,6.7,ALU)
            sleeve('clamp stop',c,X,-24,-20,6.6,8.4,ALU)
            sleeve('bead',c,X,-2.4,-.45,6.55,7.7,ALU)
        elif n in (M,A):
            # Slip plate slides out horizontally. Leave the space for
            # its open slots clear and keep both pilots concentric.
            sleeve('neck',p[-1],Z,-20,-10.1,r-.05,r+.88,ALLOY)
            sleeve('retaining bead',p[-1],Z,-13.1,-10.1,r+.87,r+2.33,ALU)
            sleeve('land',p[-1],Z,-9.9,-3.85,r-.05,r+.77,ALU)
        else:
            male(p[-1],unit(p[-1]-p[-2]),r)

def tab(p,q,width,metal=COAT):
    d=unit(q-p)
    u=unit(np.cross(d,X if abs(d[0])<.6 else Y))
    v=np.cross(d,u)
    loft('strap',[[c+du*u+dv*v for du,dv in [(-1,-width),(1,-width),
           (1,width),(-1,width)]] for c in (p,q)],metal,G)


def clip(path,axis,v,r,ins=False,steel=False):
    i,p,d=locate(path,axis,v)
    # Clamp sleeves stay on the tube when the support is lifted away.
    a=r+.27
    if ins:
        sleeve('liner',p,d,-12,12,a,a+2.4,LINER)
        for s in (-1,1):
            sleeve('liner flange',p,d,s*9,s*11,a+2.35,a+3.3,LINER)
        a+=2.48
    # Rolled strap with a visible gap, tongue and tail.
    u=unit(np.cross(d,X if abs(d[2])>.8 else Z))
    w=np.cross(d,u)
    color=COAT if steel else BLACK
    loft('line clip',[[p+l*d+j*(math.cos(t)*u+math.sin(t)*w)
         for l,j in [(-6,a),(-6,a+1.72),(6,a+1.72),(6,a)]]
         for t in np.linspace(1.83,7.60,26)],color,G,sharp=24)
    loft('catch',[[p+w*t+d*dd+u*du for t,dd in
                   [(a,-4),(a,4),(a+2.5,4),(a+2.5,-4)]]
                  for du in (-.45*a,.49*a)],color,G)
    return p,a+1,d


def link(a,b,metal=COAT):
    # Keep the width of each tab parallel to its own pipe even
    # where one line climbs more steeply, or bends away from the other.
    ends=[]
    for (p,r,d),(q,_,_) in ((a,b),(b,a)):
        v=q-p
        u=unit(v-np.dot(v,d)*d)
        h=unit(np.cross(d,u))
        if ends:
            if d@a[2]<0:d=-d
            if h@h0<0:h=-h
        h0=h
        ends.append([p+(r-.22)*u+du*h+dv*d for du,dv in
                     [(-1,-4),(1,-4),(1,4),(-1,4)]])
    loft('clip bridge',ends,metal,G)


def stud(p,spacing=2.1):
    # Captive M6 post with the washer and hex below the support.
    sleeve('post',p,Z,-spacing-10.2,-.12,.12,2.86,STEEL,16)
    sleeve('flange',p,Z,-spacing-1.55,-spacing-.02,3.21,7.2,BOLT,20)
    sleeve('nut',p,Z,-spacing-6.4,-spacing-1.57,3.04,5.78,BOLT,6)
    for j in range(3):
        sleeve('thread',p,Z,-spacing-10+j,-spacing-9.58+j,2.81,3.01,BOLT,14)


def mount(c,q):
    # Offset body attachment. Place the nut on the free side of the tab.
    p,r,direction=c
    q=np.asarray(q,float)
    v=unit(q-p-np.dot(direction,q-p)*direction)
    t=q-1.5*Z
    d=unit(np.array([p[0]-q[0],p[1]-q[1],0.]))
    h=unit(np.cross(direction,v))
    loft('offset strap',[[c+u*h+m*direction for u,m in
             [(-1,-4),(1,-4),(1,4),(-1,4)]] for c in
             (p+(r-.15)*v,t+11*d-2.8*Z)],COAT,G)
    tab(t+11*d-2.8*Z,t+5*d,5)
    sleeve('stay',q,Z,-2.1,-.15,3.25,9.2,STEEL,20)
    stud(q)


def clamps():
    with part(FCL,G,'estimated',66,out=Z):
        for x in (-344,-167,-61,241):
            link(clip(LP,0,x,4.5),clip(LR,0,x,4.5),BLACK)
    with part(CL,G,'estimated',80,out=-Z,move=GUARD):
        # Wheel arch, then four stays along the lower sill. One additional
        # strap keeps the long runs together at the floor transition.
        a=clip(paths[K],2,768,4.5,False,True)
        b=clip(SR,2,768,8,True,True)
        link(a,b)
        tab(b[0]-Y*b[1],np.array([556,-551,768.]),6)
        for x,y,h in ((936,-686,591),(1197,-750,591),(1714,-719,591),(2352,-735,676)):
            a=clip(LF,0,x,4.5,False,True)
            r=11.6 if 877<x<1254 else 8.
            b=clip(SF,0,x,r,True,True)
            link(a,b)
            mount(a,(x,y,h))
        for x in (1350,2689,3050):
            a=clip(LF,0,x,4.5)
            b=clip(SF,0,x,8,x>2000,True)
            link(a,b)
        # Final support under the RH quarter ahead of the floor plate.
        a=clip(LF,0,3344,4.5)
        b=clip(SF,0,3344,8,True,True)
        link(a,b)
        mount(b,(3344,-768,749))


def protector():
    """Folded RH wheelhouse shield, 88688-6A130, three nuts.

    The shape and stud locations are illustrative. The lower channel
    carries fore-and-aft stiffening beads and is open at the rear.
    """
    with part(GUARD,G,'estimated',75,out=-Z):
        rings=[]
        for x,y0,y1,z,h in ((641,-735,-664,514,65),(648,-751,-660,509,78),
                              (681,-765,-658,502,91),(760,-766,-661,502,72),
                              (802,-764,-666,506,68),(850,-758,-673,516,54),
                              (868,-756,-675,519,49)):
            section=[(y0-3,z+h),(y0,z+h-4),(y0,z+11),(y0+3,z+4),(y0+10,z),
                     (-731,z),(-728,z+3.5),(-721,z+3.5),(-718,z),
                     (-704,z),(-701,z+3.5),(-694,z+3.5),(-691,z),
                     (y1-7,z),(y1,z+6),(y1,z+15)]
            inner=[(y0-1.38,z+h+1.15),(y0+1.9,z+h-3.43),(y0+1.9,z+11.31),
                   (y0+4.5,z+5.35),(y0+10.7,z+1.9),
                   (-731.83,z+1.9),(-728.83,z+5.4),(-720.17,z+5.4),(-717.17,z+1.9),
                   (-704.83,z+1.9),(-701.83,z+5.4),(-693.17,z+5.4),(-690.17,z+1.9),
                   (y1-7.75,z+1.9),(y1-1.9,z+6.92),(y1-1.9,z+15)]
            rings.append([(x,y,w) for y,w in section+inner[::-1]])
        loft('pressed channel',rings,COAT,G,sharp=33)
        # Lip toward road debris at the rear of the RH front opening.
        loft('turn-up',[[(x,y,z) for y,z in
             [(-734,527),(-726,514),(-675,514),(-665,522),(-665,597),
              (-676,609),(-720,609),(-734,597)]] for x in (640,642)],COAT,G)
        for y in (-715,-687):
            tube('rib',[(640,y,542),(636,y,554),(636,y,584),(640,y,594)],2.55,COAT,G,10)
        for x,y,z in ((607,-706,640),(893,-752,591),(888,-672,591)):
            p=np.array([x,y,z],float)
            if x<640:
                q=np.array([641.,y,603.])
                mid=np.array([639.,y,619.])
                foot=p+9*X-1.25*Z
            else:
                q=np.array([856.,y-2 if y<-720 else y-5,521.])
                mid=np.array([864.,y,570.])
                foot=p-9*X-1.25*Z
            tab(q,mid,9)
            tab(mid,foot,9)
            sleeve('mounting ear',p,Z,-2.14,-.14,3.27,12.4,COAT,22)
            stud(p,2.14)


def build():
    for n in paths:line(n)
    clamps()
    protector()
