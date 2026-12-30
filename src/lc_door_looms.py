"""Door branches and connector pairs, US 2006.

RM0010U 8PD000X / 8PH000X, EM0011U BodyL-G, DLC, P/W, RCM,
mirror heater, interior light, audio and the connector list. The sleeves
terminate on the door side of the jamb. Estimates from photographs
include the route, plug sizes, branch points, mounting and tape positions.
The cavities distinguish connectors. Use the EWD for terminal orientation.
"""
import math
import numpy as np
from lc_lib import part,tube,lathe,curve,box,loft,mesh,smooth
from lc_mat import mat,BLACK,STEEL,SATIN,RUBBER
from lc_gate_shell import passage
G='Cabin'
SHEATH=mat('Door loom jacket',(48,49,47),0,.76)
FOAM=mat('Service hole seal',(125,159,178),.01,.86)
NYLON=mat('Door connector',(219,216,194),.01,.5)
SEAL=mat('Connector rib',(162,157,146),.04,.52)
GREEN=mat('Cylinder switch green',(44,123,77),0,.41)
BLUE=mat('Cylinder switch blue',(49,94,167),0,.41)

CONDUCTORS={
    'B': BLACK,'W': NYLON,'G': GREEN,'L': BLUE,
    'BR':mat('Door loom brown',(117,81,57),0,.43),
    'GR':mat('Door loom gray',(159,163,160),0,.43),
    'LG':mat('Door loom light green',(141,199,134),0,.43),
    'O':mat('Door loom orange',(231,136,58),0,.43),
    'P':mat('Door loom pink',(235,155,171),0,.43),
    'R':mat('Door loom red',(205,60,44),0,.43),
    'V':mat('Door loom violet',(132,70,169),0,.43),
    'Y':mat('Door loom yellow',(240,194,51),0,.43),
}

# c is the interface between harness end and device. The axis points
# from the harness toward the device. Rows reflect EM0011U cavities.
# Suffix '2' on switch indicates the separate RH lock rocker, D20.
PINS={
 'Flock':     ((1614,856,850), 'x', 1,(4,)),    # D21/22
 'Rlock':     ((2536,868,890), 'x', 1,(4,)),    # D23/24
 'Freg':      ((995,845,917),  'z',-1,(3,2)),   # P14/15
 'Rreg':      ((2076,850,885), 'x',-1,(3,2)),   # P16/17
 'Fcourtesy': ((1370,815,875), 'z',-1,(2,)),    # D10/11
 'Rcourtesy': ((2190,816,875), 'z',-1,(2,)),    # D12/13
 'Fspeaker':  ((946,815,850),  'z',-1,(1,1)),   # F8/9
 'Rspeaker':  ((1936,817,838), 'z',-1,(1,1)),   # R19/20
 'Fswitch':   ((1010,790,984), 'y',-1,(10,10)), # P12
 'Fwindow':   ((1045,790,984), 'y',-1,(6,6)),   # P18
 'Fswitch2':  ((979,790,984),  'y',-1,(4,)),    # D20
 'Rswitch':   ((1904,788,984), 'y',-1,(6,6)),   # P19/20
 'Fkey':      ((1654,881,1054),'z', 1,(3,)),    # D18/19
 'Fmirror':   ((824,835,1112), 'z', 1,(9,9)),   # R32/33, A with TPWS
 'Ftweeter':  ((816,796,1126), 'z', 1,(2,)),    # T13/14
}
SIDES={'Fswitch':'L','Fswitch2':'R','Fwindow':'R'}

def socket(tag,harness=False):
    c,axis,sg,rows=PINS[tag]
    side=SIDES.get(tag,True)
    half=-1 if harness else 1
    index='xyz'.index(axis)
    d=np.eye(3)[index]*sg*half
    u,v=np.delete(np.eye(3),index,axis=0)
    # Center the second row of a five-way plug between first-row pins.
    pitch=2.55 if max(rows)>5 else 3.05
    w=max(4.3,(max(rows)-1)*pitch/2+3.7)
    h=(len(rows)-1)*1.8+4
    if tag.endswith('speaker'):h-=.6
    def point(x,y,t):return np.asarray(c)+x*u+y*v+t*d
    def rim(x,y,t):
        r=1.45
        return [point(a,b,t) for a,b in ((-x+r,-y),(x-r,-y),(x,-y+r),(x,y-r),
                                      (x-r,y),(-x+r,y),(-x,y-r),(-x,-y+r))]
    loft('connector',[rim(w-.25,h-.25,.15),rim(w+.3,h+.3,.9),
          rim(w+.3,h+.3,2.3),rim(w,h,2.6),rim(w,h,8.7),
          rim(w-.75,h-.75,9.45)],NYLON if harness else SEAL,G,mirror=side)
    if harness:
        a=point(-min(w*.52,4),h-.4,2.5)
        b=point(min(w*.52,4),h+1.45,7.9)
        box('release tab',np.minimum(a,b),np.maximum(a,b),SEAL,G,.46,side,1)
    # Recess outlines are visible on disconnection. No assumption about
    # which connector cavities are populated or how they are numbered.
    vs=[]; fs=[]
    for j,n in enumerate(rows):
        for i in range(n):
            a=pitch*(i-(n-1)/2); b=(.5*(len(rows)-1)-j)*3.6
            k=len(vs)
            vs.extend(point(a+x,b+y,.02) for x,y in ((-.85,-.97),(.85,-.97),(.85,.97),(-.85,.97)))
            fs.append(tuple(range(k,k+4)))
    mesh('cavity shadow',vs,fs,BLACK,G,0,side)

def run(q,r,mirror=True):
    p=curve(q,7)
    tube('branch',p,r,SHEATH,G,10,mirror,transport=True)
    # Split loom and a short overlap of black tape near each breakout.
    if len(p)>7:
        for j in ([2,len(p)-4] if len(p)>22 else [2]):
            tube('tape',p[j:j+3],r+.48,BLACK,G,10,mirror,transport=True)

# EM0011U conductor colors on the door side, in connector list order
# left to right, top row first. F8/9 and T13/14 have opposite pin order.
# D12-2 changes from G-Y to G-R at BA4-2. Motor feedback wires are
# separate from the feed and return. See the EWD for terminal views.
COLORS={
    # Interior Light 3. Audio System with Navigation 3-4.
    'Fcourtesy':('R G-W','R G-B'),
    'Rcourtesy':('R G-R','R G-R'),
    'Fspeaker':('P V','LG L'),
    'Rspeaker':('B Y','B Y'),
    'Ftweeter':('P V','LG L'),
    # Power Window 2-4. Door Lock Control 2-6.
    'Freg':('G L-Y L-W Y BR-B',)*2,
    'Rreg':('G L-Y L-W Y BR-B',)*2,
    'Fkey':('G-B L-W W-B',)*2,
    'Flock':('W-B V L-B L-B','W-B V L-B L-O'),
    'Rlock':('W-B V L-B GR-L',)*2,
}

def breakout(tag,path,r):
    """A short, colored service tail on each plug. Keep the loom taped."""
    c,axis,sign,rows=PINS[tag]
    k='xyz'.index(axis)
    direction=-sign*np.eye(3)[k]
    u,v=np.delete(np.eye(3),k,axis=0)
    run(path,r)
    start=np.asarray(path[-1])
    center=np.asarray(c)+direction*9.1
    for side,col in zip(('L','R'),COLORS[tag]):
        # COLORS is in Toyota's mating-face order. From the harness
        # the order reverses. Account separately for the RH door mirror.
        # T13/T14 pin 2 is left at the face, right at the wire entry.
        face_right=-u*sign*(1 if k!=1 else -1)*(1 if side=='L' else -1)
        terms=iter(col.split())
        for j,n in enumerate(rows):
            for i in range(n):
                off=face_right*3.05*(i-(n-1)/2)+v*3.6*((len(rows)-1)*.5-j)
                entry=start+off*.46
                a=entry+direction
                b=center+off
                m=next(terms).split('-')
                p=np.asarray((a,(a+b)*.5+direction*.6,b+direction*1.8,b))
                tube('terminal lead',p,.88,CONDUCTORS[m[0]],G,8,side,transport=True)
                if len(m)==2:
                    stripe=off/max(.001,np.linalg.norm(off)) if np.dot(off,off) else v
                    tube('tracer',p+stripe*.80,.225,CONDUCTORS[m[1]],G,6,side,transport=True)

def device(tag):
    socket(tag)
    if 'switch' in tag or tag=='Fwindow':
        x,y,z=PINS[tag][0]
        w={'Fswitch':18,'Fswitch2':12}.get(tag,13)
        box('switch pack',(x-w,y-20,976),(x+w,y-8.5,996.7),BLACK,G,1.4,SIDES.get(tag,True),2)
    elif tag=='Fmirror':
        run([(824,835,1121),(817,824,1142),(818,815,1165),
             (821,801,1200),(819,800,1225),(820,857,1226)],3.65)
    elif tag=='Ftweeter':
        run([(816,796,1135),(819,795,1165),(819,781,1205),(803,767,1217)],2.35)

def front_lock(start):
    """BodyL-W1 and DLC 5. The four latch wires pass through the two
    rows at BS1 or BT1. The D18/D19 cylinder leads leave upstream.
    The break point and clip orientation are estimated."""
    import lc_dash_centers as dash
    from lc_power_leads import neck
    from lc_lib import CUR
    center=np.array((1548,858,889),float)
    n=np.array((.61,-.055,-.79))
    n/=np.linalg.norm(n)
    tip=center+22*n
    trunk=center-22*n
    run([start,(822,840,929),(925,838,971),(983,844,982),
         (1083,848,992),(1132,858,989),(1269,860,994),(1403,856,975),
         (1510,859,937),trunk],4.35)
    breakout('Flock',[tip,(1570,854,860),(1578,851,850),(1593,856,850)],3.15)
    # The first EWD half is the lock subwire. Keep the key orientation
    # for each door when fitting the colors to the actual cavity grids.
    for code,side,s in (('BS1','L',1),('BT1','R',-1)):
        flip=(1,s,1)
        axis=n*flip
        u=np.cross((0,-s,0),axis)
        u/=np.linalg.norm(u)
        v=np.cross(axis,u)
        colors={2:'L-B',3:'V',4:'W-B',8:'L-B' if s==1 else 'L-O'}
        w,h,l=17,11.8,23
        CUR.append(CUR[-1]+' '+side)
        try:
            dash.inline(code,center*flip,u,v,w,h,l)
            for direction,k,r in ((1,0,3.15),(-1,1,4.35)):
                p=(tip if k==0 else trunk)*flip
                dash.fan(code,center*flip,direction*u,v,w,h,l,colors,p,r,k)
                neck([p,p+direction*axis*6],r)
        finally:
            CUR.pop()

AUDIO={
    'Fspeaker':[(1038,811,979),(1002,811,938),(980,807,922),(967,806,905),(946,815,871)],
    'Ftweeter':[(1038,811,979),(988,806.7,1019),(921,805,1039),(875,806,1084),
             (840,799,1103),(816,796,1105)],
    'Rspeaker':[(1960,814,949),(1942,800,919),(1937,801,888),(1936,817,859)],
}

def wire(nm):
    """Sleeve → lock trunk, service-cover breakout, device connectors."""
    import lc_checks as jc
    rear=nm=='Rear'
    key=nm[0]
    _,b0,_,(_,wire_y,wire_z),_=jc.data(nm)
    start=(b0+23,wire_y,wire_z)
    tube('conduit',[(b0+.1,wire_y,wire_z),start],7.8,RUBBER,G,14,True)
    if not rear:
        from lc_cabin_wiring import antenna_wire
        antenna_wire(door=True)
        front_lock(start)
        breakout('Fkey',[(1510,859,937),(1532,859,970),(1576,864,997),(1593,860,1008),(1614,850,1015),
             (1644,873,1022),(1654,881,1031),(1654,881,1038)],2.85)
        breakout('Freg',[(983,844,982),(995,845,967),(995,845,939)],3.35)
        run([(1083,848,992),(1064,844,982),(1064,812,981)],3.85)
        run([(1064,812,981),(1056,811,976),(1038,811,979)],4.)
        run([(1038,811,979),(1016,810,983),(1010,799,984)],4.,'L')
        run([(1038,811,979),(999,810,984),(979,805,984),(979,799,984)],2.85,'R')
        run([(1056,811,976),(1050,810,980),(1045,799,984)],3.65,'R')
        breakout('Fcourtesy',[(1064,812,981),(1170,812,962),(1240,813,929),(1328,815,911),
             (1370,815,897)],2.25)
        breakout('Fspeaker',AUDIO['Fspeaker'],2.55)
        breakout('Ftweeter',AUDIO['Ftweeter'],2.55)
        run([start,(803,842,990),(825,838,1064),(824,835,1103)],3.65)
    else:
        breakout('Rlock',[start,(1912,843,969),(1972,836,1030),
             (2014,839,1041),(2070,861,1038),(2115,863,1023),(2167,856,990),
             (2250,851,959),(2330,847,906),(2395,859,908),(2485,867,920),
             (2515,878,909),(2522,878,896)],4.25)
        breakout('Rreg',[(2167,856,990),(2149,849,941),(2116,850,908),(2109,850,886),(2096,850,885)],3.35)
        run([(2250,851,959),(2267,838,940),(2268,814,938)],3.85)
        run([(2268,814,938),(2202,814,938),(2132,813,945),(2042,813,947),
             (1960,814,949),(1920,813,972),(1904,808,984),(1904,797,984)],4.)
        breakout('Rcourtesy',[(2202,814,938),(2210,814,916),(2190,816,897)],2.25)
        breakout('Rspeaker',AUDIO['Rspeaker'],2.55)
    for tag in PINS:
        if tag.startswith(key):socket(tag,True)
    x,z=(2268,938) if rear else (1064,981)
    y=820 if rear else 817
    lathe('tapered foam boot',[(4,-5),(8,-5),(15,-1),(18,0),(20,2),(20,4),(7,5),(4,7)],
          FOAM,(x,y,z),G,20,True)

def open_pair(parts,station,r,span=18):
    x,y,z=station
    for s,ob in zip((1,-1),parts):
        passage(ob,(x,s*y,z),r,span,True)

def access(obs,rear):
    # The switches lift out of the shelf including their socket housings.
    for s,ob in zip((1,-1),obs):
        holes=[(1904,18)] if rear else ([(1010,25)] if s>0 else [(979,16),(1045,19)])
        for x,w in holes:
            passage(ob,(x,s*791,987),(w,17),27,True)

def lining(obs,rear):
    """Recess a narrow band of the trim behind the padded arm rest."""
    hx,cx=(1925,2190) if rear else (1000,1370)
    for ob in obs:
        for v in ob.data.vertices:
            y,x,z=v.co*1000
            if abs(y)<790 or z<839 or z>1013 or x<hx-119 or x>cx+165:continue
            s=smooth(839,894,z)*(1-smooth(998,1013,z))
            s*=smooth(hx-119,hx-81,x)*(1-smooth(cx+119,cx+165,x))
            v.co.x-=math.copysign(max(0,abs(y)-(807 if rear else 804))*.001*s,y)
        ob.data.update()
    access(obs,rear)
    open_pair(obs,(cx,812,864),(41,9.7),16)
