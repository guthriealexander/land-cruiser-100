"""M4 pressure sender on the U.S. hydraulic booster, 05/2005-on.

RM0000019ZC000X plate 2, RM0000019ZE000X §8, RM0000019ZF000X §3.
Toyota U.S. 4702 shows 89637-30050 and the order of 47960B/C. EM0011U
ABS gives the three circuits. The front view of 47050-60043 and photos
of plug 90980-11451 inform the profile. Axial dimensions, clocking, bore
detail and thread pitch are illustrative. Use the EWD for pin orientation.
"""
import math
import numpy as np
from lc_connectors import frame,centers,CAV,LOCK,INS,SOCKET
from lc_engine_plugs import lead
from lc_frame import turn
from lc_lib import loft,box
from lc_mat import STEEL,BLACK,RUBBER,BRASS,mat
from lc_plenum import drill

C=(398,360,1006)
N=(-1,0,0)
# Lock on the inboard side. Looking at the disconnected harness face the
# single terminal is below the pair when rotated to put the lock on top.
F=frame(C,(0,0,-1),(0,-1,0))
G='Brakes'
SEAL=mat('M4 terminal seal',(111,57,42),0,.77)
LEADS={1:'B',2:'R',3:'W'}   # A41-10 VCM, A41-22 PMC, A41-12 E2

def terminals():
    pts,_=centers('M4',13,11.8,back=False)
    for (u,v),(number,_,_) in zip(pts,CAV['M4'][0][2]):
        yield u,v,LEADS[number]

def tri(name,profile,col,hollow=True):
    # A rounded triangle with parallel inner and outer contours.
    # Use matching samples on all concentric walls of both halves.
    rings=[]
    for t,r in profile:
        rings.append([F(x+r*math.cos(a),y+r*math.sin(a),t)
            for x,y,theta in ((-3,1.75,90),(0,-3.45,210),(3,1.75,330))
            for a in np.radians(np.linspace(theta,theta+120,8))])
    return loft(name,rings+[rings[0]]*hollow,col,G,caps=not hollow)

def pad(name,a,b,col,bevel=0):
    low,high=F(*a),F(*b)
    return box(name,np.minimum(low,high),np.maximum(low,high),col,G,bevel,seg=2)

def boss(casting):
    # The receiving bore continues into the front face in lc_brakes.
    turn('pressure boss',C,N,[(0,8.41),(0,18),(6,18),(7.58,16.45),
         (8,15.4),(8,10.44),(7.55,10),(5,10),(4.4,8.41)],casting,36)

def sender(finish):
    # The spacer is on the hex side of the O-ring. Both stay with the
    # non-reusable sensor in the viewer. The pressure port is open at the tip.
    turn('pressure port',C,N,[(-7.53,2.05),(-7.53,6.65),(-6.98,7.24),
         (2.3,7.24),(2.65,7.98),(4.55,7.98),(4.86,7.38),(7.99,7.38),
         (8.17,7.93),(9.45,7.93),(9.45,2.05)],STEEL,32)
    def crest(q):
        t=-6.34+1.5*q
        rise=.76*max(0,min(1,q*2,(5.3-q)*2))
        a=q*math.tau
        return [F(r*math.cos(a),r*math.sin(a),t+h)
            for h,r in ((-.61,7.15),(-.12,7.28+rise),(.12,7.28+rise),(.61,7.15))]
    loft('pressure port thread',[crest(q) for q in np.linspace(0,5.3,134)],finish,G)
    turn('47960B O-ring',C,N,[(6.52+1.23*math.cos(a),8.60+1.14*math.sin(a))
         for a in np.linspace(0,math.tau,13)],RUBBER,32)
    turn('47960C spacer',C,N,[(8.115,8.09),(8.115,13.4),(8.27,13.65),
         (9.14,13.65),(9.3,13.4),(9.3,8.09)],STEEL,32)
    # Type B has a cylindrical case outboard of the hex. Keep that
    # diameter small enough to admit the specified 30 mm deep socket.
    turn('30 mm flats',C,N,[(9.42,16.25),(10.27,30/math.sqrt(3)),
         (17.98,30/math.sqrt(3)),(18.5,16.68)],finish,6)
    turn('pressure sensor',C,N,[(18.47,14.45),(18.9,14.84),(31.9,14.84),
         (32.2,14.6),(32.75,14.6),(33.2,13.65)],STEEL,40)
    turn('insulator',C,N,[(33.1,11.65),(33.51,11.65),(34.13,10.9),
         (34.13,9.42),(35.34,9.42)],BLACK,28)
    tri('M4 terminal well',[(35.26,4.83),(49.42,4.83),(49.75,4.53),
         (49.75,3.88),(49.39,3.68),(35.26,3.68)],BLACK)
    tri('M4 insert',[(35.26,3.71),(35.85,3.71)],INS,False)
    for x,y,_ in terminals():
        pad('insulating shoulder',(x-1.4,y-1,35.8),(x+1.4,y+1,36.5),BLACK,.25)
        pad('M4 blade',(x-.77,y-.33,36.42),(x+.77,y+.33,45.9),BRASS,.13)

def harness():
    # 90980-11451. The gray outer skirt surrounds the sender shroud.
    # The ivory nose and red seal nest inside that shroud.
    tri('M4 outer skirt',[(36.6,5.44),(36.6,6.35),(37.2,6.61),(50.88,6.61),
         (52.21,6.05),(52.21,5.15),(37.35,5.15)],LOCK)
    tri('M4 back wall',[(50.1,5.47),(52.47,5.47),(53.42,4.46)],LOCK,False)
    tri('M4 perimeter seal',[(42.04,2.92),(42.2,3.33),(43.11,3.33),
         (43.31,3.17),(44.36,3.17),(44.56,3.36),(45.41,3.36),(45.8,2.92)],SEAL)
    insert=tri('M4 secondary lock',[(37,2.52),(37.37,2.97),(50.23,2.97)],SOCKET,False)
    for x,y,color in terminals():
        # Actual open terminal wells, with room for each male blade.
        drill(pad('passage',(x-1.39,y-1.56,36.5),(x+1.39,y+1.56,47.73),STEEL),insert)
        for side in (-1,1):
            pad('terminal spring',(x-1.12,y+.75*side,38.48),
                (x+1.12,y+1.23*side,47.75),BRASS)
        pad('terminal stop',(x-1.32,y-1.44,46.41),(x+1.32,y+1.44,47.8),INS)
        o=F(x,y,0)
        turn('lead ferrule',o,N,[(53.27,1.69),(53.27,2.56),(59.96,2.56),
            (60.33,2.25),(60.33,1.83),(60.07,1.69)],LOCK,16)
        turn('gland',o,N,[(54,1.68),(59.18,1.68),(59.55,1.27)],SEAL,16)
        lead('M4 conductor',[F(x,y,59.45),F(x,y,61.33),F(.81*x,.8*y-.08,63.6),
             F(.49*x,.49*y-.32,66.85),F(.4*x,.4*y-.5,68.4)],color,(0,0,1),r=.91)
    # Raised channel, slotted thumb release and keyed lower buttress.
    for s in (-1,1):
        pad('lock cheek',(3.4*s,7.5,37.61),(4.59*s,10.65,52.48),LOCK,.36)
        pad('lock arm',(1.35*s,9.48,39.8),(3.01*s,10.78,56.33),LOCK,.2)
    pad('lock bridge',(-4.35,10.21,37.65),(4.35,11.32,39.85),LOCK,.27)
    pad('release hinge',(-3,8.17,46.21),(3,10.08,48.03),LOCK,.25)
    pad('release toe',(-2.85,9.17,39.54),(2.85,10.8,41.5),LOCK,.18)
    pad('thumb rest',(-3.29,9.19,50.36),(3.29,11.11,58.25),LOCK,.43)
    for k in (54.21,55.9,57.59):
        pad('thumb rib',(-3.03,11.06,k-.33),(3.03,11.51,k+.33),LOCK,.19)
    pad('skirt key',(-7.24,-6.19,37.01),(-5.26,-4.62,51.73),LOCK,.24)

