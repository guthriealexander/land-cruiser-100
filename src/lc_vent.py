"""US MY06 2UZ ventilation and steering idle-up connections (diagrammatic).
RM0010U 18C5000X, 18IW000X step 8, 17SB001X, 18RD000X, 18NY000X,
18NW000X, US parts catalog 17-08. These are estimated paths between
service points. Port spacing and hose lengths are not specifications.
"""
import numpy as np
from math import cos, sin, tau, radians
from lc_lib import tube,pipe,cut,box,part,curve,lathe_x,lathe_v,loft
from lc_frame import turn
from lc_mat import mat,STEEL,BLACK,DARK,RUBBER,BRASS
from lc_engine import ALU,HOSE,PLASTIC,BOLT,BK
from lc_bay_detail import TIN

G='Intake'
S='Steering'
JACKET=mat('Breather hose',(48,48,50),.07,.64)
WRAP=mat('Idle-up insulation',(64,61,58),.06,.86)
ADH=mat('Thread coating',(156,87,73),.03,.79)
D='Intake air connector'
PV='Ventilation valve'
PC='Ventilation hose'
SV='Power steering air control valve'
AIR='Power steering idle-up hoses'
UP=(0,0,1)
# The threaded valve sits in the LH cylinder head cover. The other
# bank provides fresh air via the intake connector, without a valve.
BASE=np.array([-230.,244.,1015.])
RH=np.array([-129.,-239.,1022.])
INLET=np.array([-241.,88.,1101.])
LH_END=np.array([-230.,244.,1046.])
FWD=np.array([sin(radians(20)),-cos(radians(20)),0.])
LA=LH_END+FWD*15
RHPORT=np.array([-129.,-230.,1048.])
IDLE=np.array([-261.,-209.,1067.])
MAP=np.array([-245.,-67.,1081.])
VAC=np.array([-9.,-207.,1074.])
# The relief spool and the idle-up valve are different components.
# The latter threads horizontally into the pressure banjo fitting.
IV=np.array([cos(radians(15)),sin(radians(15)),0.])
IT=np.array([-IV[1],IV[0],0.])
BANJO=np.array([-338.,-334.,852.])
SPOOL=BANJO+23.3*IV

def band(p,q,r,name='spring band'):
    vec=np.subtract(q,p)
    turn(name,p,vec,[(5,r+.08),(5,r+1.05),(11,r+1.05),(11,r+.08)],TIN,18)
    # Paired finger tabs on the clamp.
    u=vec/np.linalg.norm(vec)
    v=np.array([0.,0.,1.])
    if abs(u[2])>.72:v=np.array([1.,0.,0.])
    v=v-u*np.dot(v,u)
    v/=np.linalg.norm(v)
    for k in (-1,1):
        a=p+u*(8+1.5*k)+v*r
        tube('ear',[a,a+v*4+u*(1.25*k)],1.15,TIN,G,6,False,(1.15,.6))

def port(p,d,r,b=14,m=PLASTIC):
    turn('hose tail',p,d,[(-b,r-1.6),(-b,r+1.5),(-b+4,r+1.5),
                 (-b+4,r),(3,r),(5,r+.65),(7,r),(7,r-1.6)],m,16)

def duct():
    port(RHPORT,(0,.3,-1),7.6)
    port(VAC,(0,1,0),3.6)
    tube('PS pipe',[(-261,-231,1074),(-261,-220,1071),IDLE],4.3,PLASTIC,G,12)
    port(IDLE,(0,.73,-.68),3.7,7)
def manifold():
    # Molded shoulders under the intake vacuum and ventilation nipples.
    tube('vent neck',[(-222,32,1076),(-228,63,1098),INLET],10,PLASTIC,G,16)
    port(INLET,(-.03,1.,-.04),8,19)
    tube('air neck',[(-221,-34,1069),MAP],6.1,PLASTIC,G,14)
    port(MAP,(0,-1,.36),4.3,12)
def seat(s):
    p=BASE if s==1 else RH
    r=7.4 if s==1 else 8.1
    turn('port boss',p,UP,[(-17,r),(-16,r+4),(-7,r+7),(1,r+6),(1,r)],ALU,23)
    cut(lathe_v('bore',p,[(.1,-30),(r,-30),(r,10),(.1,10)],ALU,G,20))
    if s<0:port(p+[0,0,6],UP,7.5,9,STEEL)

def hoses():
    with part(PV,G,'estimated',33,out=UP,move='V-bank cover; '+D+'; '+PC):
        turn('body',BASE,UP,[(-18,3.4),(-18,5.8),(-13,6),(-13,6.8),(3,6.8),
             (3,10),(12,10),(14,8),(17,8),(17,3.4)],STEEL,24)
        for z in np.arange(-12.5,1.5,1.5):
            turn('thread',BASE,UP,[(z,6.7),(z+.55,7.35),(z+1,6.8)],
                 ADH if -10<z<-5 else STEEL,18)
        turn('hex',BASE,UP,[(1.6,7),(1.6,11.65),(12.5,11.65),(12.5,7)],TIN,6)
        turn('elbow base',BASE,UP,[(15,4),(15,9),(20,9),(21,7.5),
                (28,7.5),(28,4)],BLACK,20)
        pipe('elbow',[BASE+[0,0,23],LH_END,LH_END+FWD*5,LA],6.35,BLACK,G,16,step=2.5)
        port(LA,FWD,6.2,7,BLACK)
    with part(PC,G,'estimated',41,out=UP,move='V-bank cover'):
        path=[LA,LA+FWD*23,(-237,179,1078),(-249,143,1091),
              (-245,112,1103),INLET]
        pipe('PCV hose',path,9.1,JACKET,G,18,step=5)
        band(path[0],path[1],9.1)
        band(path[-1],path[-2],9.1)
        a=curve(path,6)
        tube('sleeve',a[5:-5],10.2,HOSE,G,18,transport=True)
    with part('Ventilation hose No.2',G,'estimated',42,out=UP,move='V-bank cover'):
        p=RH+[0,0,5]
        path=[p,p+[0,1,8],(-129,-232,1041),RHPORT]
        pipe('breather',path,9.4,HOSE,G,18,step=3.2)
        band(p,path[1],9.4)
        band(RHPORT,path[-2],9.4)
    from lc_fuel import REG
    with part('Fuel pressure regulator vacuum hose','Fuel','estimated',45,out=UP,move='V-bank cover'):
        # Open hose end slides over the regulator's small vacuum barb.
        # Keep the reference line separate from the liquid return.
        a=REG+[-22.25,0,19]
        path=[VAC,VAC+[0,17,0],(-24,-160,1076),(-51,-151,1070),
              (-62,-161,1055),(-62,-163,1045),(-58.8,-167.6,1045),
              a+[-14.17,0,0]]
        pipe('sensing hose',path,4.4,HOSE,G,16,step=3.6)
        turn('rubber grip',a,(-1,0,0),[(0,3.76),(0,4.33),(.48,4.68),
             (2.36,4.68),(2.78,4.4),(14.68,4.4),(14.68,3.76)],HOSE,22)

def fitting():
    # Idle-up valve is on the pressure feed tube at the banjo.
    # A stopper tab on the tube indexes it against the pump body.
    box('stop',(-358.3,-340,839.05),(-354.2,-328,854),DARK,S,1.1)
    box('tab',(-356.5,-340,850),(-347,-328,854),DARK,S,1.2)
    turn('valve boss',SPOOL,IV,[(-15,6.8),(-15,8),(-11,8.12),(-3,8.12),
           (0,9.05),(0,6.8)],DARK,24)

def idle():
    u=IV
    with part(SV,S,'estimated',50,out=u,move=AIR):
        turn('external thread',SPOOL,u,[(-10,2.3),(-10,6.2),(3,6.2),(3,2.3)],STEEL,20)
        for i in range(5):
            h=-9+i*1.4
            turn('thread',SPOOL,u,[(h,6.15),(h+.6,6.64),(h+1,6.15)],BRASS,16)
        turn('flats',SPOOL,u,[(.1,2),(.1,10.8),(9,10.8),(9,2)],BOLT,6)
        turn('body',SPOOL,u,[(8,.2),(8,10.6),(10,11.4),(16,11.4),(17,9.7),
            (18,8.2),(22,8.2),(24,9.8),(27,9.8),(28,8.5),(28,.2)],BLACK,24)
        turn('paint band',SPOOL,u,[(24,9.7),(24,9.92),(26,9.92),(26,9.7)],BRASS,20)
        for k in (-1,1):
            port(SPOOL+37*u+k*IT*7.23,u,3.7,10,BLACK)
        # Paint witness seen on the molded shoulder.
        t=np.linspace(.86,1.36,7)
        loft('witness',[[SPOOL+j*u+11.47*IT*cos(a)+np.array([0,0,11.47*sin(a)])
              for a in t]for j in (10.5,14.6)],BRASS,S,closed=False,caps=False)
    from lc_front_coolers import sleeved_hose
    with part(AIR,S,'estimated',50,out=UP,move=D):
        # 17030-50150 is listed as a pair. The loops and separation
        # communicate both endpoints, not pump-side nipple order.
        for k in (-1,1):
            a=SPOOL+37*u+k*IT*7.23
            q=[a,a+u*10.5,(-266,-318+6*k,868),(-268,-318+8*k,893),
               (-266,-317+8*k,925),(-268,-314+10*k,959),
               (-268,-295+12*k,982),(-266,-275+9*k,998)]
            if k<0:q.extend([(-268,-264,1019),(-264,-242,1022),(-264,-213,1026),
                             (-263,-195,1045),(-261,-199,1057),IDLE+[0,1.4,-1.3]])
            else:q.extend([(-256,-264,1023),(-250,-259,1042),(-245,-208,1048),
                           (-253,-147,1073),(-249,-108,1083),(-245,-84,1087),MAP+[0,-3.2,1.15]])
            tail=(0,.73,-.68)if k<0 else (0,-1,.36)
            path=sleeved_hose(curve(q,3.9),5.6,5.23 if k>0 else 4.6,5.5,(u,10.5),(tail,9.5),
                'idle-up hose',S)
            band(q[0],q[1],5.6,'spring clip')
            band(q[-1],q[-2],5.6)
            from lc_lube import hollow
            hollow('sleeve',path[9:36],5.45,6.4,WRAP,S,14)
