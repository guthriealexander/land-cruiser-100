"""2006 2UZ-FE ignition and injector interfaces.

Locations use the block, cam axes and cylinder pitch of lc_engine. Toyota
RM0010U RM0000017P5001X, 7P6001X, 7P7001X and EM0011U identify the
parts, mounting, clamps and lead counts. The boot, casting, plug insulation,
socket envelopes, wire dressing and tap positions are visual estimates.
The short tails use ECS and IS wire colors. The connector index shows
the mating face, opposite the installed wire-entry view.
"""
import math
import numpy as np
from lc_engine import (BK, CYL, OFF, Q, CZ, G, ALU, BOLT, COPPER, HOSE,
                       BLACK, STEEL, RUBBER, PLASTIC, bank, rr)
from lc_lib import part, loft, box, tube, pipe, cut
from lc_mat import mat, RESERV
from lc_engine_plugs import lead

PORCELAIN=mat('Alumina insulator',(228,225,213),0,.23)
SEAL=mat('Connector rear seal',(129,75,55),0,.78)
LOCK=mat('Secondary lock',(106,107,99),0,.49)
EPOXY=mat('Coil epoxy',(44,43,42),0,.29)
AX=np.array([1.,0.,0.])
def axis(s):return np.array([0,s*Q,Q])
def across(s):return np.array([0,s*Q,-Q])
def radial(n,s,x,profile,m,sides=18,closed=False,v=0):
    """Profile along the plug axis. Include the bore for a hollow part."""
    w=np.arange(sides)*(math.tau/sides)
    r=np.outer(np.cos(w),AX)+np.outer(np.sin(w),across(s))
    sections=[BK(s,x,u,v)+radius*r for u,radius in profile]
    if closed: sections.append(sections[0])
    return loft(n,sections,m,G,caps=not closed)
def rectangle(name,s,x,h,u0,u1,v0,v1,r,m):
    return bank(name,s,[(t,rr(u0,u1,v0,v1,r)) for t in (x-h,x+h)],m)

def head_seats(s):
    for x in CYL:
        cut(tube('plug bore',[BK(s,x,u,0) for u in (234,256)],7.22,ALU,G,20))
    for x in CYL:
        radial('plug boss',s,x,[(249.95,7.22),(249.95,13),(262,11.8),(262,7.22)],ALU,20,True)
        radial('well',s,x,[(250,13.75),(250,15.1),(265,15),(279,14.6),
                           (316,14.6),(316,13.75)],ALU,20,True)
        radial('ledge',s,x,[(261.6,11.8),(261.6,13.9),(265.8,13.9),(265.8,11.8)],ALU,20,True)
def cover_seats(s):
    for x in CYL:
        cut(tube('plug well',[BK(s,x,u,0) for u in (408,434)],17,ALU,G,24))
    for x in CYL:
        radial('raised opening',s,x,[(418,16.7),(418,18.1),(428.3,18.1),
               (429,17.6),(429,16.7)],ALU,24,True)
        radial('plug tube seal',s,x,[(417,13.7),(417,16.6),(427.7,16.6),
               (429,15.5),(429,12.5),(425.9,12.5),(425.9,13.7)],RUBBER,20,True)
        radial('coil boss',s,x-25,[(427,3.15),(427,9.2),(433,8.5),(433,3.15)],
               ALU,14,True,15)

def coil(s,x):
    # A hollow boot meets the insulator and captures the post. The wide
    # double-lipped end seats on top of the valve cover.
    radial('rubber boot',s,x,[(283,6.3),(283,8.6),(285,9.4),(311,9.4),
           (313,10.5),(327,10.5),(327,7.4),(324,7.4),(320,4.1),
           (302,4.1),(301,6.3)],RUBBER,16,True)
    # A small sprung contact reaches the electrode terminal inside the
    # hollow lower boot. Its pitch and contact length are estimates.
    tube('spark terminal spring',[BK(s,x+3.39*math.cos(t),304+t*.35,3.39*math.sin(t))
         for t in np.linspace(0,16*math.pi,105)],.31,BOLT,G,6,transport=True)
    radial('stem',s,x,[(321,0.1),(321,7.25),(327.1,7.25),(327.1,11.3),
           (421,11.3),(421,10.8),(433.2,10.8),(433.2,.1)],COPPER)
    for u in (304,306.6):
        radial('boot rib',s,x,[(u,9.2),(u,9.95),(u+1.25,9.95),
               (u+1.25,9.2)],RUBBER,15,True)
    radial('upper seal',s,x,[(421.2,10.9),(421.2,11.8),(428.9,11.8),
           (429.1,18.9),(430.7,18.9),(431,16.3),(432,16.3),(432.4,18.9),
           (434,18.9),(434,10.9)],RUBBER,20,True)
    radial('coil body',s,x,[(433.8,.1),(433.8,18.7),(435.5,20.2),
           (455,20.2),(457.5,19.7),(457.5,.1)],BLACK,24)
    radial('potting',s,x,[(457.4,.1),(457.4,17),(457.8,17),(457.8,.1)],EPOXY,20)
    rectangle('igniter',s,x,17.6,434.6,457,-23,6,4,PLASTIC)
    rectangle('ear',s,x-16.7,10.2,433.1,441,6.7,23.2,2.5,BLACK)
    radial('sleeve',s,x-25,[(433.1,3.25),(433.1,8.3),(441.3,8.3),
           (441.3,3.25)],BLACK,14,True,15)
    radial('bolt flange',s,x-25,[(441.3,.1),(441.3,7.6),(442.7,7.6),
           (442.7,.1)],BOLT,14,False,15)
    radial('coil bolt',s,x-25,[(442.5,.1),(442.5,5.76),(447,5.76),(447.4,5.25),
           (447.4,.1)],BOLT,6,False,15)
    for a in (-10,-5,0,5,10):
        rectangle('case ribs',s,x+a,1.15,455.6,458.7,-21.8,-15,.6,COPPER)
    rectangle('socket',s,x,13.3,437,453,-33,-21,3,BLACK)
    rectangle('socket rim',s,x,14,436.4,453.6,-34,-31.4,1,PLASTIC)
    rectangle('key',s,x,4.2,453,455,-31,-26,.9,COPPER)
    for w in (-7.5,-2.5,2.5,7.5):
        rectangle('blade',s,x+w,.85,444.7,445.4,-40,-33.8,.2,BOLT)

def spark_plug(s,x):
    # Seat at u=262. M14 ground shell with 19 mm reach, 16 mm hex.
    radial('plug shell',s,x,[(243,4.75),(243,6.31),(260.7,6.31),(262.3,6.5),
           (263.3,7.8),(266,7.8),(267,7),(275,7),(276,7.5),(277,7.5),
           (277,.1),(250,.1),(249,4.37)],STEEL,18,True)
    # M14 × 1.25. Project the thread as a continuous helical crest.
    turns=[]
    for t in np.linspace(0,14*math.tau,225):
        u=243.58+1.25*t/math.tau
        turns.append([BK(s,x+r*math.cos(t),u+du,r*math.sin(t))
            for du,r in ((-.54,6.25),(-.085,6.97),(.085,6.97),(.54,6.25))])
    loft('thread',turns,STEEL,G)
    radial('seat washer',s,x,[(262.04,6.5),(262.04,9.55),(262.3,9.87),
           (262.6,9.55),(262.88,9.88),(263.3,9.55),(263.3,6.5)],BOLT,18,True)
    radial('16 mm hex',s,x,[(267,.1),(267,9.238),(274,9.238),
           (274,8.65),(274,.1)],BOLT,6)
    profile=[(277,.1),(277,5.81),(287.5,5.81)]
    for i in range(5):
        u=288+i*2.45
        profile.extend([(u,5.38),(u+.7,5.97),(u+1.4,5.97)])
    radial('ceramic',s,x,profile+[(300.45,5.45),(301,4.76),(301,.1)],PORCELAIN,14)
    radial('post',s,x,[(300.95,.1),(300.95,3),(305,3),(305.5,2.5),(308,2.5),
           (308.6,3.15),(311.2,3.15),(312,2.3),(312,.1)],BOLT,12)
    radial('insulator nose',s,x,[(249.9,.1),(249.9,4.35),(247,4.1),
           (243,2.9),(242.3,1.47),(241.9,1.02),(241.9,.1)],PORCELAIN,14)
    # DENSO SK20R11. The 0.7 mm iridium tip faces the ground pad
    # across a nominal 1.1 mm air gap. This is not a regapping guide.
    radial('center tip',s,x,[(241.95,.35),(241.3,.35)],BOLT,10)
    strap=[]
    for a,b,dx,du in [(5.45,243.15,1,0),(5.45,241,1,0),(5.12,240.1,.76,-.64),
                      (4.1,239.56,0,-1),(-.68,239.56,0,-1)]:
        strap.append([BK(s,x+a+dx*h,b+du*h,v) for h,v in
             ((-.47,-1.02),(.47,-1.02),(.47,1.02),(-.47,1.02))])
    loft('ground strap',strap,STEEL,G)
    radial('ground pad',s,x,[(240,.1),(240,.55),(240.2,.55),(240.2,.1)],BOLT,10)

def bank_parts(s,L):
    with part(f'Ignition coils {L}','Ignition','estimated',40,'1 bolt each','7.5',
              (0,s*Q,Q),'V-bank cover; Intake air connector'):
        for x in CYL:coil(s,x)
    with part(f'Spark plugs {L}','Ignition','estimated',40,'thread','17.5',
              (0,s*Q,Q),f'Ignition coils {L}'):
        for x in CYL:spark_plug(s,x)
    import lc_rails
    lc_rails.delivery(s,L)

def branch_data(s,k):
    """Return the three graph nodes and arcs for a cylinder. No bank-wide
    placeholder is used for the electrical overlay."""
    x=CYL[k]
    i=2*k+(1 if s==1 else 2)
    p=BK(s,x+9,447,-92)
    c=BK(s,x,445,-54.5)
    q=(x+OFF[s],202*s,1019)
    return i,p,c,q

def wiring(N,SEG):
    for s,L in ((1,'L'),(-1,'R')):
        a=L+'R'
        for k in reversed(range(4)):
            i,p,c,q=branch_data(s,k)
            b,co,inj=f'bank{i}',f'coil{i}',f'inj{i}'
            N.update({b:tuple(p),co:tuple(c),inj:q})
            v=CYL[k]
            SEG.extend([('Engine wire',9,a,[],b),
              ('Engine wire',3.3,b,[tuple(BK(s,v+2,452,-77)),tuple(BK(s,v,446,-63))],co),
              ('Engine wire',2.8,b,[(p[0]+3,s*229,1041),(p[0]-6,s*214,1033)],inj)])
            a=b
        SEG.append(('Engine wire',9,a,[],L+'F'))

# Cylinder order. 2UZ-FE returns IGF1 on 1, 4, 6 and 7, IGF2 on
# 2, 3, 5 and 8. Neither feedback wire follows a single bank.
IGT=('B','R','L','G','Y','B-Y','B-L','L-B')
INJ=('Y','B','L','R','G','R-L','W','B-W')
def plugs():
    for s in (1,-1):
        for k,x in enumerate(CYL):
            i,p,c,q=branch_data(s,k)
            rectangle('four way connector',s,x,12.9,437.5,452.5,-50,-34.1,3,COPPER)
            rectangle('connector skirt',s,x,13.2,437,453,-50,-47.8,.7,LOCK)
            rectangle('coil latch',s,x,4.4,453.3,456.5,-47,-27,1,BLACK)
            rectangle('coil release',s,x,5.1,456,457.7,-49,-42,.55,COPPER)
            rectangle('grommet',s,x,11.8,439,451,-50.7,-50,.32,BLACK)
            cols=['B-R','B-W' if i in (1,4,6,7) else 'B-R',IGT[i-1],'W-B']
            for j,w in enumerate((-7.5,-2.5,2.5,7.5)):
                # The latch faces away from the head. Opposite banks
                # reverse the longitudinal order at the wire-entry faces.
                v=w*s
                tube('coil seal',[BK(s,x+v,445,-50.4),BK(s,x+v,445,-51.9)],
                     2.08,SEAL,G,10)
                lead('coil lead',[BK(s,x+v,445,-51.7),BK(s,x+.82*v,445,-52.8),
                     BK(s,x+.25*v,445,-55.1)],cols[3-j],axis(s),1.07)
            a=np.array(q)
            d=across(-s)*-1
            tube('connector insert',[a-d*28.2,a-d*26],7.45,RESERV,G,12,False,(1.16,.85))
            tube('injector plug',[a-d*26.1,a-d*24,a-d*8,a-d*6],
                 [7.55,8.4,8.4,7],LOCK,G,10,False,(1.14,.84))
            tube('seal',[a-d*6,a-d*5],6.8,SEAL,G,10,False,(1.14,.84))
            tube('latch',[a-d*24+np.array([0,-s*5,5]),a-d*8+np.array([0,-s*6,6])],
                 2,LOCK,G,6,False,(2,.83))
            for w,col in ((-2.8*s,'B-R'),(2.8*s,INJ[i-1])):
                tube('wire seal',[a+AX*w-d*5.1,a+AX*w-d*4],1.95,RESERV,G,9)
                lead('injector lead',[a+AX*w-d*4.2,a+AX*w-d*3.4,
                     a+AX*w*.44+d*.6],col,-across(s),1.18)
    for x in (CYL[0]+55,CYL[2]+14):
        p=BK(1,x,447,-92)
        tube('retainer',[p-AX*4.5,p+AX*4.5],11.35,BLACK,G,14)
        rectangle('retainer foot',1,x,4.5,426,443,-96,-75,2,PLASTIC)
        rectangle('snap tab',1,x,6.2,445,452,-82,-78,1.1,BLACK)
