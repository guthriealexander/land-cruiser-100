"""2006 U.S. 2UZ-FE delivery and return assemblies.
RM0000018RB000X and RM0000018R8000X. 23801-50070, 23803-50130,
23209-50080 and 23291-41010. Flange and clamp placement after the
service plates and IH8MUD VVT-i photos. Bend profiles are approximate.
"""
import math
import numpy as np
from lc_lib import tube,pipe,lathe_x,lathe_v,loft,box,bolt,part
from lc_frame import turn
from lc_engine import CYL,OFF,BK,CZ,BOLT,ALU,HOSE,PLASTIC,CAST
from lc_mat import mat,BLACK,RUBBER,DARK,BRASS,STEEL
G='Fuel'
T=math.tau
P=lambda *v:np.array(v,float)
Z=P(0,0,1)
X=P(1,0,0)
SEAL=mat('Injector O-ring',(112,63,45),.1,.56)
INS=mat('Injector body brown',(112,63,48),.05,.39)
FACE=mat('Fuel union gasket',(171,138,86),.68,.43)
FUEL=mat('Fuel line finish',(150,154,148),.74,.3)
RAIL=mat('Fuel rail casting',(154,158,160),.6,.49)
REG=P(-19,-168,1026)
DMP=P(146,168,1024)
U1,U2=P(-215,-168,1024),P(-231,168,1024)
FRONT='Front fuel pipe'
RETURN='Fuel return pipe'
# Fuel flows from the left rail into the right. The regulating
# diaphragm remains on RH. The high crossover has its own support.
ARCH=[U2,U2+[0,-11,0],P(-230,149,1035),P(-223,146,1054),
      P(-203,120,1101),P(-193,92,1124),P(-190,67,1134),P(-190,41,1136),
      P(-190,-36,1136),P(-190,-70,1134),P(-193,-104,1112),
      P(-205,-136,1074),P(-212,-145,1043),P(-215,-153,1024),U1]
END=P(262,250,1052)
HOSE=[REG+[36,0,12],P(46,-168,1038),P(76,-168,1043),P(129,-150,1052)]
TUBE=[HOSE[-1],P(175,-149,1062),P(220,-132,1085),P(227,-105,1093),
      P(223,-49,1098),P(209,8,1094),P(191,74,1089),P(193,123,1084),
      P(203,167,1072),P(241,229,1059),END]
def washer(p):
    lathe_v('sealing washer',p,[(6.2,-.69),(11.4,-.69),(11.4,.69),
                  (6.2,.69),(6.2,-.69)],FACE,G,26)
def eye(p):
    lathe_v('union',p,[(6.2,-5.6),(11.2,-5.6),(12.2,-4.7),(12.2,4.7),
            (11.2,5.6),(6.2,5.6),(6.2,-5.6)],FUEL,G,24)
    washer(p-Z*6.34)
    washer(p+Z*6.34)
def crossover():
    with part(FRONT,G,'estimated',42,out=(0,0,1),move='V-bank cover'):
        pipe('crossover',ARCH[1:-1],4.8,FUEL,G,16,step=7)
        for p in (U1,U2):
            eye(p)
            turn('hollow union bolt',p,Z,[(-15,2.35),(-15,5.85),(7.1,5.85),
                   (7.1,11.8),(8.85,11.8),(8.85,2.35),(-15,2.35)],BOLT,20)
            turn('union head',p,Z,[(8.85,.1),(8.85,10.9),(16,10.9),
                 (17,9.3),(17,.1)],BOLT,6)
            for z in (-13,-11,-9):
                turn('thread',p,Z,[(z,5.8),(z+.72,6.13),(z+1.4,5.8)],STEEL,14)
        # Spot-welded tab with a single support screw.
        p=P(-190,5,1136)
        turn('clip',p,(0,1,0),[(-6,4.76),(-6,6.1),(6,6.1),(6,4.76)],FUEL,20)
        # The foot rests on the crown of the front intake runner.
        seat=1126.38
        loft('clip foot',[[(x,y,z) for x,z in ((-190,1130),(-186,1130),
             (-174,seat),(-154,seat),(-154,seat+3),(-174,seat+3),
             (-185,1133),(-190,1133))] for y in (-2,12)],FUEL,G)
        bolt((-161,5,seat+3),6,'z',1,G,BOLT)
def injector(s,x):
    c=P(x+OFF[s],168*s,CZ+352)
    a=P(0,-.46*s,-.888)
    a/=np.linalg.norm(a)
    def section(n,profile,m,w=18):turn(n,c,a,profile,m,w)
    section('inlet',[(-2,2),(-2,5.5),(0,5.5),(0,4),(4,4),(4,5.7),
            (12,5.7),(12,2),(-2,2)],STEEL)
    section('O-ring',[(2.2+1.7*math.cos(q),5.43+1.66*math.sin(q))
                    for q in np.linspace(0,T,11,endpoint=False)],SEAL,24)
    section('valve casing',[(9,.1),(9,7.4),(12,7.4),(14,9.15),(18,9.35),(19,8.75),
             (36,8.75),(37,9.3),(39,9.3),(41,7.6),(44,7.4),(44,.1)],INS)
    section('band',[(17.45,8.7),(17.45,9.52),(19.4,9.52),(19.4,8.7)],DARK)
    section('tip',[(43,.1),(43,7.2),(47,7.2),(47,6.1),(57.8,6.1),
              (58.8,5.3),(58.8,.1)],STEEL)
    section('skirt',[(47.3,6),(47.3,7.35),(49.7,7.3),(49.7,6)],BLACK)
    section('pintle',[(58.8,.1),(58.8,4.4),(60,4.1),(60,.1)],DARK)
    # Socket points outward after the free-rotation check.
    p=c+P(0,14*s,-13)
    v=P(0,.707*s,.707)
    # Bring the molded neck over the valve cover and bolt head before
    # turning up to the keyed connector. Keep the lc_ignition mating face.
    tube('branch',[c+a*21,c+P(0,2*s,-17),p-v*3.8,p-v*2],
         (6.2,5.65,5.7,6.15),INS,G,12,False,(1.08,.8))
    tube('socket',[p-v*4,p-v*2.2,p],[6,8.35,8.5],INS,G,12,False,(1.07,.78))
    for k in (-2.5,2.5):
        q=p+k*X
        tube('contact',[q-v*4,q-v*.12],.94,BRASS,G,6)
def rail_nut(p):
    # A hex exterior over a round bore. A six-sided bore pinches the
    # round stud and the fit pass can remove the entire mounting nut.
    theta=np.arange(24)*(T/24)
    ray=np.stack((np.cos(theta),np.sin(theta),np.zeros_like(theta)),axis=1)
    flat=math.cos(T/12)/np.cos(theta%(T/6)-T/12)
    rings=[p+z*Z+ray*np.broadcast_to(r,(24,))[:,None]
           for z,r in ((11.4,4.45),(11.4,8.4*flat),(18.75,8.4*flat),
                       (19.5,7.2*flat),(19.5,4.45),(11.4,4.45))]
    loft('nut',rings,BOLT,G,caps=False)
def regulator_spigot():
    # Non-reusable radial seal on the RH pressure regulator. Match the
    # recessed female bore in the rail. See RM0000018RD000X and 8RC000X.
    turn('outlet',REG,Z,[(-10,2),(-10,6.25),(-9.3,7),(-8,7),(-7.9,5.65),
         (-5.3,5.65),(-5.2,7),(1,7),(2,12),(8,12),(8,2)],STEEL,28)
    turn('regulator seal',REG,Z,[(-6.6+1.16*math.sin(t),6.5+.92*math.cos(t))
         for t in np.linspace(0,T,13)],SEAL,32)
def delivery(s,L):
    def f(x):return P(x+OFF[s],168*s,1012)
    start=f(CYL[0]-(51 if s==1 else 56))
    end=f(CYL[3]+(45 if s==1 else 39))
    pre='V-bank cover; Front fuel pipe; '+RETURN
    # The regulator stays bolted to the RH rail for injector service.
    pre+='; Fuel pressure '+('pulsation damper' if s==1 else 'regulator vacuum hose')
    with part(f'Fuel delivery pipe and injectors {L}',G,'estimated',40,
              '2 nuts each','21',(0,s*.4,1),pre):
        shape=[(-7,-8),(7,-8),(9,-6),(9,6),(7,8),(-7,8),(-9,6),(-9,-6)]
        body=loft('extrusion',[[p+P(0,y,z) for y,z in shape] for p in (start,end)],RAIL,G)
        tube('flute',[p+P(0,s*8.95,-4.5) for p in (start,end)],.85,RAIL,G,8)
        ports=(U2,DMP)if s==1 else(U1,REG)
        # The upper flute stops before the flat sealing faces.
        for a,b in ((start[0],ports[0][0]-11),(ports[0][0]+11,ports[1][0]-11),
                    (ports[1][0]+11,end[0])):
            if b>a:tube('flute',[(a,s*176.95,1017.2),(b,s*176.95,1017.2)],.85,RAIL,G,8)
        for a,b in ((start,-1),(end,1)):
            turn('plug',a,b*X,[(-3,.1),(-3,8),(1,8),(2,6),(2,.1)],RAIL,20)
        from lc_plenum import drill
        for p in ports:
            bore=7.52 if p is REG else 6.27
            drill(turn('cutter',p,Z,[(-25,.1),(-25,bore),(-7.04,bore),(-7.04,12.6),
                     (2,12.6),(2,.1)],RAIL,28),body)
            face=3.07 if p is REG else 7.04
            turn('union seat',p,-Z,[(face,bore),(face,11.6),(9,11.6),
                 (11,10.7),(17,10.7),(19,9.1),(19,bore)],RAIL,28)
        for x in CYL:
            turn('injector cup',f(x),(0,-.46*s,-.888),
                 [(-5,7.2),(-5,9.5),(6,10),(9,9),(9,7.2)],RAIL,20)
            injector(s,x)
        for x in (CYL[0]+52.8,CYL[2]+52.8):
            p=f(x)
            drill(tube('passage',[p-12*Z,p+12*Z],4.46,RAIL,G,24),body)
            turn('boss',p,Z,[(-10.7,4.45),(-10.7,10.5),(-6,11),(6,11),
                (9.5,10.6),(9.5,4.45)],RAIL,24)
            turn('washer',p,Z,[(9.5,4.45),(9.5,10.3),(11.4,10.3),(11.4,4.45)],BOLT,24)
            rail_nut(p)
        if s<0:
            for dx in (-21,21):
                turn('regulator pad',REG+[dx,-4,0],-Z,[(3.07,3.25),(3.07,7.25),
                     (4,8.1),(11,8.1),(12,7.8),(12,3.25)],RAIL,20)
            # Two harness clamp brackets on the RH rail.
            for x in (-42,84):
                loft('wire stay',[[(a,y,z) for y,z in ((-174,1012),(-192,1011),
                     (-209,1028),(-255,1028),(-255,1030),(-208,1030),
                     (-191,1013),(-174,1014))] for a in (x-6,x+6)],FUEL,G)
                turn('harness clip',(x,-251,1040.5),X,
                     [(-5,10.2),(-5,11.55),(5,11.55),(5,10.2)],BLACK,16)
    with part(f'Injector insulators {L}',G,'estimated',38,out=(0,s*.3,1),
              move=f'Fuel delivery pipe and injectors {L}'):
        for x in CYL:
            turn('vibration insulator',f(x),(0,-.46*s,-.888),
                 [(49.8,6.22),(49.8,9.55),(51.5,9.86),(52,9.38),
                  (56,9.38),(57.3,8.5),(57.3,6.22)],RUBBER,24)
def return_pipe():
    with part(RETURN,G,'estimated',48,out=(0,0,1),move='V-bank cover; Fuel return hose'):
        import lc_return
        axis=lc_return.unit(HOSE[-2]-HOSE[-1])
        points=[TUBE[0]-2.03*axis,*TUBE[1:-1],END-12.31*lc_return.UPPER]
        pipe('return tube',points,4.2,FUEL,G,16,step=7)
        lc_return.barb(TUBE[0],axis)
        # Pipe is attached to the rear of the manifold with three bolts.
        for i,(x,y,z) in enumerate((TUBE[3],TUBE[5],TUBE[8])):
            d=P(-1,0,0) if i!=2 else P(0,0,-1)
            q=P(184,-110,1079) if i==0 else P(194,63,1057) if i==1 else P(166,158,1064)
            v=P(x,y,z)
            a=np.array(TUBE[(4,6,9)[i]])-v
            turn('support clip',v,a,[(-5,4.1),(-5,5.8),(5,5.8),(5,4.1)],FUEL,18)
            tube('support tab',[v,v+[0,0,-9],q-d*5,q],6.65,FUEL,G,8,squash=(1,.23))
            turn('seat',q,d,[(-2,3.3),(-2,9),(0,9),(0,3.3)],FUEL,18)
            turn('washer',q,d,[(-3,3.3),(-3,7.3),(-2,7.3),(-2,3.3)],BOLT,18)
            turn('support bolt',q,d,[(-7,.1),(-7,6.23),(-3,6.23),(-3,.1)],BOLT,6)
        lc_return.male(END,lc_return.UPPER)
def feed_eye():
    eye(DMP)
    turn('stem',DMP,Z,[(-15,2),(-15,5.75),(8,5.75),(8,2)],STEEL,18)
    turn('washer seat',DMP,Z,[(7.05,.1),(7.05,11.5),(9,11.5),(9,.1)],FUEL,18)
    turn('hex',DMP,Z,[(9,.1),(9,12.7),(18,12.7),(18,.1)],FUEL,6)
    turn('cap',DMP,Z,[(18,.1),(18,15),(19.4,17),(21,17),
         (21.7,16.1),(25,16.1),(29,15),(32,10.4),(32,.1)],FUEL,24)
    turn('screw',DMP,Z,[(32,.1),(32,4),(35.1,4),(35.1,.1)],BRASS,12)
    tube('slot',[DMP+[-3,0,35.1],DMP+[3,0,35.1]],.55,DARK,G,5)
    pipe('eye neck',[DMP+[9,4,1],DMP+[28,14,2],DMP+[42,21,2]],5.2,FUEL,G,14)
    turn('crimp',DMP+[26,13,2],(1,.5,0),[(0,4.7),(0,7.6),(15,7.6),
           (17,6.7),(17,5)],FUEL,16)
