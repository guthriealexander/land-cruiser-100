"""2006 US fuel filter, Type B coupling and pump resistor.

Use RM0000018R6000X §2 and RM0000018R9000X §2 for connection
identification. The shape of 23300-50090 and filter mounting are based
on Toyota catalog images and installed 100 Series photos from IH8MUD.
The resistor's single bolt and tab follow RM0000018RM000X and 8RK000X.
Fitting projection, ear placement and pigtail dressing are estimates.
"""
import math
import numpy as np
from lc_lib import bolt, box, curve, part, pipe, tube
from lc_frame import turn
from lc_mat import BLACK, BRASS, DARK, RUBBER, RESERV, STEEL, mat
from lc_engine import ALU, BOLT, HOSE
from lc_engine_plugs import connector
from lc_evap import body, ring, U

G='Fuel'
X,Y,Z=np.eye(3)
P=lambda *a:np.array(a,float)
SHELL=mat('Filter enamel',(21,23,25),.35,.21,.15)
BAND=mat('Filter support',(33,34,32),.68,.34)
KEY=mat('Fuel outlet retainer',(47,146,100),0,.44)
OUT=P(396,690,964)
IN=P(548,690,938)

def can(c):
    with part('Fuel filter',G,'estimated',80,'2 bracket bolts, flare nut, Type B outlet',
              '',(0,0,1)):
        # The crimped end faces the tank line. The opposite elbow turns
        # upward into the hose socket. Do not model a second flare nut here.
        turn('filter barrel',c,X,[(-54,.1),(-54,14),(-53,19),(-51,28),
             (-46,33),(-42,34.4),(36,34.4),(40,35.2),(43,35.2),
             (45,36),(50,36),(52,35),(53,30),(54,22),(54,.1)],SHELL,42)
        ring('rolled lip',c+46*X,X,5,39.7,SHELL,4.1,42)
        ring('shell rib',c+27*X,X,3,35.3,SHELL,1.4,38)
        turn('inlet shoulder',c,X,[(53,4.2),(53,15),(57,14.6),(59,12),(59,4.2)],BAND,26)
        turn('filter hex',c,X,[(59,4.2),(59,10.97),(76.7,10.97),
             (78,10.1),(78,4.2)],STEEL,6)
        turn('outlet boss',c,-X,[(50,3.8),(50,8.4),(58,8.4),(59,7.2),(59,3.8)],BAND,18)
        pipe('outlet elbow',[c-58*X,c-67*X,c-72*X+2*Z,c-74*X+7*Z,
             c-74*X+17*Z],4.8,SHELL,G,16,step=3.5)
        turn('filter tube',OUT,Z,[(-11,3.1),(-11,4.3),(-6,4.3),(-5,5.6),
             (-3,5.6),(-2,4.3),(9,4.3),(9.7,3.9),(9.7,3.1)],BRASS,18)
        # The green retaining legs lie inside the two windows of the
        # hose socket. They stay with the filter tube in this model.
        ring('retainer collar',OUT-2.5*Z,Z,2.7,7.5,KEY,3.1,18)
        for s in (-1,1):
            body('retainer leg',OUT+[0,5.9*s,5],(6,2.7,13),KEY,.55)
            body('retainer hook',OUT+[0,6.8*s,10.4],(6,2,2.8),KEY,.38)
        ring('clamp strap',c-9*X,X,25,36.5,BAND,2.2,36)
        body('strap ear',c+[-9,-38,-4],(23,10,3),BAND,.8)
        body('strap ear',c+[-9,-38,4],(23,10,3),BAND,.8)
        bolt(c+[-9,-39,5.5],5,'z',1,G,BOLT)
        # Two offset ears on the wheel-well ledge under the can.
        for x,y in ((424,700),(506,657)):
            body('foot',P(x,y,882),(21,21,3.6),BAND,1.7)
            body('stand',P(x+12 if x<450 else x-9,y+7,897),(13,10,31),BAND,1.6)
            pipe('brace',[P(x,y,883),P(x+11 if x<450 else x-9,y+6,895),
                 c+[-11 if x<450 else 4,(y-690)*.76,-26]],5,BAND,G,8)
            bolt((x,y,883.8),6,'z',1,G,BOLT)
        body('loom tab',c+[-9,34,10],(20,3,20),BAND,.7)
        body('clip seat',c+[-9,28,21],(21,14,3),BAND,.7)
        turn('hose clip',c+[-17,27,28],X,[(0,5.2),(0,7.4),(14,7.4),
             (14,5.2)],RESERV,16)

def socket(p):
    # Both halves of the filter outlet are built independently, so the
    # green retainer is visible when the filter is lifted out.
    turn('hose end',p,Z,[(13.3,5.1),(13.3,8.4),(17,8.5),(20,8.3),
         (22,7.3),(24,7.2),(24,5.1)],BLACK,22)
    for s in (-1,1):
        body('Type B shell',p+[s*6.9,0,6.4],(4.4,14,13.8),BLACK,1.7)
        body('window',p+[0,s*7.7,12.75],(12,1.5,1.5),BLACK,.3)
        body('window',p+[0,s*8.4,1],(12,2.8,1.5),BLACK,.3)
    turn('cuff',p,Z,[(12,5),(12,8.2),(13.6,8.6),(13.6,5)],SHELL,18)
def flare(p):
    turn('flare nut',p,X,[(0,3.8),(0,7.4),(1,8.08),(13,8.08),
         (14,7.5),(14,3.8)],BOLT,6)
    ring('tube seat',p+14.7*X,X,2,6,STEEL,2.1)
def resistor():
    c=P(364,725,975)
    with part('Fuel pump resistor',G,'estimated',80,'1 bolt to body','12',(0,-1,0)):
        body('mounting strip',c+[-10,10,0],(18,3.5,76),BAND,1.4)
        body('locating finger',c+[-10,12,35],(6,5,6),BAND,.65)
        bolt((354,733,944),7,'y',-1,G,BOLT)
        body('ceramic core',c,(52,14,30),ALU,2.2)
        for x in np.linspace(-25,25,11):
            body('heat sink fin',c+[x,-1,0],(2.05,21,34),ALU,.87)
        body('terminal plate',c+[-25,0,0],(7,16,30),ALU,1)
        for z in (-8,8):
            p=c+[-28,0,z]
            turn('terminal',p,-X,[(0,.1),(0,3),(7,3),(7,.1)],STEEL,12)
            tube('insulator',[p-7*X,p-11*X],3.4,RUBBER,G,14)
            pipe('pigtail',[p-11*X,p-14*X-2*Y,P(321,718,958+z*.42),
                 P(334,721,937+z*.33),P(381,712,928+z*.22),
                 P(389,696,930+z*.24),P(383,682,930+z*.24)],1.9,HOSE,G,9,step=4)
        connector('F14','Engine room No.2 wire, left',
                  P(374,682,930),-Y,Z,P(351,682,930),18,13,{1:'L-B',2:'B'},10)
