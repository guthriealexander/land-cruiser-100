"""2006 US Land Cruiser condenser, liquid outlet, A4 pressure switch.

Mounting order and hardware counts follow RM0000018QW000X. Core
construction and asymmetric mountings follow EPC 87-18 condenser illustration.
Coordinates, shell thickness and hole spacing are for identification.
Use the service illustration and the truck for actual locations.
"""
import math
import numpy as np
from lc_lib import part, box, bolt, tube, loft, cut
from lc_frame import turn
from lc_mat import mat, BLACK, RUBBER, ALLOY, STEEL
from lc_engine import ALU, BOLT
from lc_engine_plugs import connector
from lc_compressor import bent
from lc_bay import COREM

X,Y,Z=np.eye(3)
G='Air conditioning'
A='A/C condenser'
SW='A/C pressure switch'
LIQ='A/C liquid tube, condenser to pressure switch'
DRY='A/C condenser dryer'
SEAL='A/C pressure switch O-ring'
P=lambda *p:np.array(p,float)
SWITCH=P(-560,486,770)
SW_TAIL=(-560,486,832)
LINE=bent([(-666,342,604),(-689,342,604),(-689,370,616),(-689,370,636),(-678,370,649),(-613,377,665),(-596,405,677),(-595,436,673),(-554,436,671),(-545,440,693),(-548,451,734),(-560,451,770),(-560,472,770)],19)
COAT=mat('Condenser bracket',(79,85,87),.44,.56)
BAG=mat('Dryer packet',(205,204,180),0,.88)
CHAR=mat('Dark gray A4',(71,76,79),0,.53)
GASK=mat('A/C oil seal',(42,67,55),0,.71)

def block():
    with part(A,G,'estimated',45,out=(-1,0,.3),
              move='A/C condenser upper bracket; A/C condenser lower bracket; A/C condenser center bracket'):
        for s in (1,-1):
            turn('header',(-647,s*342,590),Z,[(0,.1),(0,10),(1,11),(471,11),(472,10),(472,.1)],ALLOY,28)
            for z in (591,605,1047,1060):
                turn('rolled seam',(-647,s*342,z),Z,[(-.8,10.9),(-.8,11.7),(.8,11.7),(.8,10.9)],ALLOY,22)
            box('rail',(-655,-342,590 if s < 0 else 1058),(-640.6,342,594 if s < 0 else 1062),ALLOY,G,.8)
            for z in (701,840,989):
                out=369 if s>0 or z==989 else 408
                box('threaded ear',(-658,min(342*s,out*s),z-11),(-654,max(342*s,out*s),z+11),ALLOY,G,.8)
                box('gusset',(-656,min(342*s,out*s),z-11),(-642,max(342*s,out*s),z-8),ALLOY,G,.8)
                if s<0 and z!=989:
                    cut(tube('bore',[(-647,-369,z-20),(-647,-369,z+20)],16.2,ALLOY,G,32))
        # The dryer fits into the receiver on the vehicle's right.
        for z in (641,700):
            box('manifold',(-653,-355,z),(-641,-350,z+16),ALLOY,G,1)
        turn('modulator',(-647,-369,611),Z,[(0,13),(0,15.4),(4,16),(331,16),
             (334,14),(334,.1),(331,.1),(331,12.9),(0,13)],ALLOY,32)
        for z in (615,625,932):
            turn('crimp',(-647,-369,z),Z,[(-1,15.98),(-1,16.6),(1,16.6),(1,15.98)],ALLOY,32)
    with part(DRY,G,'estimated',50,out=-Z,move=A):
        turn('retainer',(-647,-369,610),Z,[(-5,.1),(-5,12.3),(1,14),(1,12.85),
             (14,12.85),(14,.1)],BLACK,24)
        turn('socket',(-647,-369,605),Z,[(-.5,5),(-.5,6),(0,6),(0,5)],STEEL,6)
        for z in (614,620):
            turn('seal',(-647,-369,z),Z,[(-1,12.85),(-.5,13),(.5,13),(1,12.85)],GASK,20)
        for t in range(7):
            a=math.tau*t/7
            tube('cage',[(-647+10*math.cos(a),-369+10*math.sin(a),620),
                 (-647+10*math.cos(a),-369+10*math.sin(a),644)],1.1,BLACK,G,7)
        turn('filter',(-647,-369,630),Z,[(-5,7),(-5,9),(12,9),(12,7)],CHAR,24)
        turn('packet',(-647,-369,640),Z,[(0,.1),(0,4),(5,10.6),(12,11.75),
             (279,11.75),(286,7),(287,.1)],BAG,20)

def banks():
    for name,z0,z1,k in (('upper: gas turns to liquid',836,1056,24),
            ('middle: more turns to liquid',688,834,16),('lower: super cooling part',596,686,10)):
        with part('A/C condenser core, '+name,G,'estimated',45,
                'These are connected zones of one core.',out=(-1,0,0)):
            p=(z1-z0)/k
            for i in range(k):
                z=z0+(i+.5)*p
                box('flat tube',(-654,-331.6,z-1.1),(-640.6,331.6,z+1.1),ALLOY,G,.4,seg=1)
                if i==k-1:continue
                m=202
                loft('folded fin',[[(x,-331+j*662/m,z+(1.15 if j%2 else p-1.15))
                        for x in (-653,-641)] for j in range(m+1)],COREM,G,closed=False,caps=False)

def bracket(which,z):
    with part('A/C condenser '+which+' bracket',G,'estimated',44,out=-X):
        # Vehicle left and right are different pressings.
        for side in ('L','R'):
            def sheet(x0,x1,y0,y1,z0,z1):
                box('stay',(x0,y0,z0),(x1,y1,z1),COAT,G,.82,side)
            y=360 if side=='L' or which=='upper' else 397
            x,end,h=(-637,382,1055) if which=='upper' else (
                    (-640,392,729) if which=='lower' else (-618 if side=='L' else -621,412,853))
            sheet(-661,-658,y-9,y+10,z-11,z+11)
            if which!='center':
                bolt((-661,y,z),6,'x',-1,G,BOLT,'bolt',side)
            else:
                # Lower lip locates the tab on the corresponding tank.
                sheet(-660,-639,y-9,y+9,z-14,z-11)
                sheet(-642,-639,y-9,y+9,z-12,z-5)
            # Form a jog between the two pads, with flanged edges.
            path=[(-659.5,y,z),(-659.5,y,z+15),(x-7,end,h-9),(x-7,end,h)]
            if which=='upper':path=[(-659.5,y,z),(-659.5,y,z+15),(-642,379,1019),(-644,382,1043),(-644,382,1055)]
            if which=='center':path=[(-660,y,z+5),(-660,y,z+14),(-642,end,h+9),(-625,end,h)]
            loft('web',[[(a+dx,b+dy,c) for dx,dy in ((-1.5,-8),(-1.5,8),(1.5,8),(1.5,-8))]
                         for a,b,c in path],COAT,G,mirror=side)
            for v in (-7,7):
                tube('rib',[(a-1,b+v,c) for a,b,c in path],1.35,COAT,G,8,side,transport=True)
            sheet(x-8,x-4,end-11,end+11,h-12,h+12)
            turn('cushion',(x,end,h),X,[(-4,4.5),(-4,11),(0,11),(0,4.5)],RUBBER,20,side)
            turn('cup',(x,end,h),X,[(-10,4.2),(-10,10),(-8,10),(-8,4.2)],STEEL,22,side)
            cut(tube('bore',[(x-11,end,h),(x+1,end,h)],4.3,COAT,G,18,side)[0])
            bolt((x-10,end,h),8,'x',-1,G,BOLT,'bolt',side)

def condenser():
    block()
    banks()
    bracket('upper',989)
    bracket('lower',701)
    bracket('center',840)

def liquid():
    with part(LIQ,G,'estimated',60,out=-X):
        p=P(-647,342,604)
        box('liquid block',p+[-21,-10,-9],p+[-11,11,23],ALU,G,2)
        bolt(p-21*X+15*Z,6,'x',-1,G,BOLT)
        turn('seal',p,X,[(-11,3.7),(-11,5.9),(-10.45,5.9),(-10.45,3.7)],GASK,20)
        tube('forming',LINE,4.5,ALLOY,G,18,transport=True)
        turn('neck',p,X,[(-27,4.4),(-27,5.3),(-23,6),(-21,6),(-21,4.4)],ALU,20)
        # Counterhold the mount when turning the switch.
        turn('tee',SWITCH,Y,[(-14,.1),(-14,6),(-11,8),(11,8),(14,6),(14,.1)],ALU,20)
        turn('hold hex',SWITCH,Z,[(0,.1),(0,11),(10,11),(10,.1)],ALU,6)
        turn('neck',SWITCH,Z,[(10,4),(10,6),(17,6),(17,4)],ALLOY,18)

def pressure():
    p=SWITCH
    with part(SW,G,'estimated',50,out=Z):
        turn('hex',p,Z,[(11,6.4),(11,11.7),(13,12.35),(22,12.35),(23,11.25),(23,6.4)],STEEL,6)
        turn('can',p,Z,[(17,.1),(17,6.4),(23,9.9),(23,11.2),(26,11.2),
             (27,10),(29,10),(30,11.1),(32,11.1),(33,9.8),(33,.1)],ALU,24)
        turn('top',p,Z,[(32,.1),(32,9.5),(39,9.1),(39,.1)],BLACK,20)
        # EM0011U AC-FRO pp.1, 3, 7. Positions 2 and 3 are unused.
        connector('A4','Engine room main wire',p+40*Z,X,Y,SW_TAIL,17,17,
                  {1:'L-W',4:'W-B'},8,.93,insert_color=CHAR)
    with part(SEAL,G,'estimated',55,out=Z,move=SW):
        turn('o-ring',p,Z,[(10.5+.69*math.cos(t),7.1+.69*math.sin(t))
             for t in np.linspace(0,math.tau,12)],GASK,26)
