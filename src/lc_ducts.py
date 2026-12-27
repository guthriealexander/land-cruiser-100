"""Vent plenum, register outlets and the five separate stubs and ducts.

RM000001ATV001X illustrations 1, 2 and 5 and RM0000018PM000X.
The pad carries No.1 and No.5. No.2 is removed before the meter.
The two tall center fittings stay on the heater when lifting the pad.
Dimensions and centerlines are estimates fitted to the modeled dash.
"""
import math
import numpy as np
from lc_frame import rrect
from lc_lib import part,box,bolt,mesh,loft,lathe_x,tube,triangulate,cut
from lc_mat import mat,STEEL,SATIN,RUBBER
from lc_defrost import BODY,FOAM,WELL
import lc_registers as reg

A='Air conditioning'
G=A
P='Instrument panel'
VENT='Air duct (vent)'
DUCT='Heater to register duct No.'
PORTS=[(863,73,22,26),(863,124,22,17)]
DARK=mat('Vent duct resin',(45,44,44),.07,.5)
BAND=mat('Vent duct collars',(61,59,54),.02,.58)

def screw5(x,y,z,sign=1):
    lathe_x('duct screw',(x,y,z),[(.1,2.6*sign),(2.5,2.6*sign),
            (4,1.7*sign),(4.7,.8*sign),(4.7,0),(.1,0)],SATIN,G,14)
    for a,b in [(2,.46),(.46,2)]:
        d=x+2.6*sign
        box('cross slot',(d-.14,y-a,z-b),(d+.14,y+a,z+b),WELL,G)

def ventilator():
    # Rear half of the upper heater housing, removable from the heater.
    # Both the bottom and engine side open into the main heater case.
    with part(VENT,A,'traced',40,'two screws and the damper link','',(1,0,0),
              'Mode damper control link'):
        shell=[[ (832.25,y,1119.96),(883,y,1119.96),(891,y,1116),
            (895.96,y,1108),(895.96,y,976.25),(893.44,y,976.25),
            (893.44,y,1108),(889,y,1114),(883,y,1117.45),(832.25,y,1117.45)]
            for y in (-158.8,146.8)]
        # Rounded return, rear wall and the top plate use the same sockets.
        lo,hi=-158.8,146.8
        plate=[(832.25,lo),(883,lo),(883,hi),(832.25,hi)]
        holes=[]
        for x,y,w,h in PORTS:
            for s in (-1,1):
                holes.append(rrect(x-w+2.2,x+w-2.2,s*y-h+2.2,s*y+h-2.2,4.4,5))
        def level(r,z):return [(x,y,z) for x,y in r]
        uv,faces=triangulate([plate,*holes],12)
        for z in (1119.96,1117.45):
            mesh('outlet seat',level(uv,z),faces,DARK,G)
        for r in holes:
            loft('socket',[level(r,z) for z in (1117.45,1119.96)],DARK,G,caps=False)
        loft('cover',[r[1:-1] for r in shell],DARK,G,closed=False,caps=False)
        for r in shell:
            mesh('return',r,[tuple(range(len(r)))],DARK,G)
        for s in (-1,1):
            # Fastening lands on the deep rear wall and flanking gussets.
            y=s*128
            x=896
            box('mounting pad',(895.8,y-10,979),(900,y+10,998),BODY,G,1.1)
            screw5(900,y,987.5)
            for dy in (-12,12):
                box('rib',(895.4,y+dy-.74,977),(898.2,y+dy+.74,1022),BAND,G,.5)
        for y in (-60,0,60):
            loft('rib',[[(895.6,y+dy,z),(899,y+dy,z),(898,y+dy,1109),
               (888,y+dy,1119),(882,y+dy,1119.5),(890,y+dy,1114),
               (895.6,y+dy,1106)] for dy in (-.95,.95) for z in [996]],BAND,G)

def section(p,s,d=0):
    """Rounded tube normal. Heading turns from outward to rearward.
    Elevation is 90° at the heater top, zero on the horizontal runs."""
    x,y,z,w,h,heading,pitch=p[:7]
    a,b=map(math.radians,(heading,pitch))
    u=np.array([math.cos(a),-s*math.sin(a),0])
    v=np.array([-math.sin(a)*math.sin(b),-s*math.cos(a)*math.sin(b),math.cos(b)])
    arc=min(5.75,w*.34,h*.39)
    pt=rrect(-w-d,w+d,-h-d,h+d,arc+d,4)
    c=np.array([x,s*y,z])
    return np.array([c+u*i+v*j for i,j in pt])

def hollow(name,path,t=1.62):
    rings=[f(0) for f in path]+[f(-t) for f in path[::-1]]
    loft(name,rings+[rings[0]],BODY,G,sharp=54,caps=False)

def collar(r,vec,w=2.28,color=FOAM):
    a,b=r(.07),r(w)
    loft('mouth seal',[a,b,b+vec,a+vec,a],color,G,caps=False,sharp=39)

def ring(p,s):
    return lambda d:section(p,s,d)

def center(s):
    # EPC 8715, illustration 3, has 55845A on the LHD driver's side
    # and 55846B on the passenger side. The RM plates swap the labels.
    n=3 if s>0 else 4
    with part(DUCT+str(n),P,'traced',38,'one E screw','',(1,0,.24),P):
        points=[(863,73,1120.25,26,22,90,90),(863,73,1128,26,22,90,82),
               (878,79,1135,26,19,90,55),(899,92,1135,25,20,90,17),
               (920,109,1135,25,23,90,0),(955,134,1136,23,27,90,0),
               (976,146,1128,21,32,90,0),(998,150,1122,18.8,42,90,0)]
        def last(d):
            # Match the tilted stack opening with a narrowing upper lip.
            from lc_cabin import XF
            return np.array([(XF(z)-40.35,s*(151.5-u+min(0,1154-z)*.17),z)
                for u,z in rrect(-19-d,19+d,1071-d,1171+d,5.4+d,4)])
        near=lambda d:last(d)-[8,0,0]
        path=[ring(p,s) for p in points]+[near,last]
        hollow('upright feed',path)
        collar(path[0],[0,0,4.35])
        collar(last,[-6.48,0,0],1.71)
        # Single E screw, size table in the instrument panel chapter.
        box('duct ear',(896.41,s*75-9,1101),(900,s*75+9,1128),BODY,G,2)
        screw5(900,s*75,1110)

def outer(s):
    # Horizontal delivery branches. Each joins the lower of the two
    # openings on the end register. The small slot above is independent.
    first=[(863,124,1120.25,22,17,0,90),(863,124,1129,22,17,0,78),
        (864,140,1138,22,15,5,35),(874,166,1140,22,15,25,7)]
    if s>0:
        first+=[(901,192,1143,23,16,49,0),(940,222,1148,23,18,39,0),
            (964,256,1150,22,20,14,0),(970,330,1147,22,20,0,0),
            (966,389,1171,21,16,0,0),(972,450,1194,21,15,0,0),(970,500,1194,19,15,0,0),
            (965,536,1162,20,17,0,-22)]
    else:
        first+=[(905,190,1141,21,14,64,0),(958,209,1140,20,16,71,0),
            (988,221,1135,19,17,45,0),(1006,263,1131,21,18,9,0),
            (1009,340,1131,22,18,0,0),(1014,432,1131,21,18,0,0),
            (1006,517,1131,21,18,0,0)]
    second=[(981,566,1134,18,15,9,-12),(977,590,1124,18,16,10,0),
        (979,614,1114,19,18,22,0),(989,636,1112,23,20,51,0),
        (1001,646,1111,33,22,83,0)]
    def last(d):
        return np.array([reg.xform(s*(646-dx),z,-40.42)
            for dx,z in rrect(-46-d,46+d,1084.4-d,1136.4+d,4.7+d,4)])
    def endpiece(path):
        outer=[ring(q,s) for q in path]+[lambda d:last(d)-[8,0,0],last]
        hollow('delivery elbow',outer)
        collar(last,[-6.4,0,0],2.1)
    if s>0:
        with part(DUCT+'2',P,'traced',44,'one C screw','',(1,0,0),'Combination switch'):
            path=[ring(q,s) for q in first]
            hollow('meter branch',path)
            collar(path[0],[0,0,3.45])
            collar(path[-1],[0,-7,0],2.4,BAND)
            box('mount tab',(980,515,1114),(983,529,1168),BODY,G,1.17)
            screw5(983,522,1124)
        with part(DUCT+'1',P,'traced',43,out=(0,-1,0),move=P):
            endpiece([(965,536.6,1161.78,20,17,0,-22),*second])
    else:
        with part(DUCT+'5',P,'traced',43,'G screw','',(0,0,-1),P):
            endpiece(first+second)
            collar(ring(first[0],s),[0,0,3.45])
            box('mount tab',(1027,-390,1094),(1031,-369,1123),BODY,G,1.35)
            screw5(1031,-380,1103)

def build():
    ventilator()
    for s in (-1,1):
        center(s)
        outer(s)
