"""Lead exits on the U.S. 2006 UZJ100 made in 2005.

See EM0011U overall 2, overall 4 and 2UZFEL-WG, RM0010U 88L/88I.
These are installed wire-entry views. Use the EWD mating-face layout
to identify a cavity. Housing dimensions and jacket lengths are estimates.
"""
import numpy as np
from lc_lib import box, curve, loft, tube
from lc_mat import BLACK, BRASS, DARK, RUBBER
from lc_frame import turn
import lc_connectors as plugs
from lc_engine_plugs import lead

G='Wiring'
X,Y,Z=np.eye(3)

# Original guide key ED1 points at the ED2 housing. The standalone Starting
# sheet calls the starter leg ED2-1, conflicting with the air pump. Use
# overall 2 for ED2-2 (B-W) and overall 4 for ED2-1 (R). Leave positions
# without a verified circuit closed. BR on EC1-2 carries the screen.
EXITS={
    # EM0011U SRS-BE 1, HL 2, FWW 1, TSHWL 2, TDS 3, PS 1-2,
    # ECS 2,4 and FFL 1. EG1 pins 6 and 7 change insulation color
    # at the No.8 relay box sub-harness. Tuples list -X then +X.
    'EA1':('EA1',{1:'BR-W',2:'B-W'}),
    'EF1':('EF1',{1:'W-R',2:'BR'}),
    'EA2':('EA2',{1:'R-L',2:'L',4:'G-Y',6:'L-B'}),
    'EG1':('EG1',{1:'B-R',2:'B-Y',4:'W-B',6:('B','W'),7:('L','W')}),
    'EH1':('EH1',{1:'R-B',2:'R-B',3:'W-B'}),
    'ED1':('ED2',{1:'R',2:'B-W',3:'B-L',4:'B-R'}),
    'EE2':('EE2',{1:'B-W',2:'B',3:'W-L'}),
    'EC1':('EC1',{1:'W',2:'BR',4:'G',5:'R',6:'B'}),
    'EC2':('EC2',{1:'W-L',2:'B-R',3:'L-R',4:'BR'}),
}

def free_length(path,distance):
    q=np.asarray(path,float)
    d=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]
    i=int(np.searchsorted(d,distance,side='right'))
    if i>=len(q):raise ValueError('Short plug lead')
    p=q[i-1]+(q[i]-q[i-1])*((distance-d[i-1])/(d[i]-d[i-1]))
    if np.linalg.norm(q[i]-p)<.9:p=q[i];i+=1
    return np.vstack((p,q[i:]))

def neck(q,r):
    n=q[1]-q[0]
    n/=np.linalg.norm(n)
    turn('loom ferrule',q[0],n,[(-1.1,.75*r),(-.5,r+.22),
         (3.4,r+.38),(4.8,r-.08),(4.8,.75*r)],plugs.INS,12)

def breakout(node,points,r,connectors):
    code,colors=EXITS[node]
    w,l,h=connectors[code]
    q=free_length(points,w*.481+(11.7 if code.startswith('EC') else 14.6))
    center=np.asarray(points[0],float)
    U,V,D=plugs.axes(code)
    sign=1 if (q[0]-center)@D>0 else -1
    f=plugs.frame(center,sign*U,V)
    layer=1 if sign==1 else 0
    pitch,_=plugs.centers(code,.72*l,.724*h,layer)
    order=plugs.CAV[code][0][2+layer]
    for (u,v),(n,*_) in zip(pitch,order):
        rad=(1.59 if (code=='ED2' and n==1) or (code=='EG1' and n in (6,7)) else 1.38
             if code=='ED2' and n==2 else .92)
        pos=f(u,v,w*.481)
        if n not in colors:
            turn('cavity cap',pos,sign*D,[(-.16,.08),(-.16,1.5),
                 (.72,1.5),(1.22,1.06),(1.22,.08)],BLACK,10)
            continue
        turn('wire seal',pos,sign*D,[(-.2,rad*.9),(-.2,rad+.73),(.95,rad+.73),
             (1.4,rad+.54),(1.8,rad+.7),(2.25,rad+.36),(2.25,rad*.9)],plugs.SEAL,10)
        offset=u*sign*U+v*V
        end=q[0]+.29*offset
        pts=curve([pos+1.3*sign*D,pos+4.1*sign*D,
             (pos+4*sign*D+end)*.5+.16*offset,end,end+.85*(q[1]-q[0])/np.linalg.norm(q[1]-q[0])],2)
        col=colors[n]
        if isinstance(col,tuple):col=col[layer]
        lead(code+' lead '+str(n),pts,col,(-1 if v<0 else 1)*V,rad)
    neck(q,r)
    return q

# S1 is the single-cavity starter relay lead, separate from the ring
# and sleeve on S2. Keep the socket and blade on the magnetic switch.
def switch_socket():
    f=plugs.frame((176,73,856),Y,Z)
    box('socket foot',(158,60,850),(166,75,862),BLACK,G,2)
    plugs.collar(f,'S1 receptacle',-14,0,14,13,2,BLACK)
    plugs.collar(f,'S1 rim',-.9,.1,14.6,13.6,2,plugs.INS)
    # Molded key and latch on the receptacle.
    box('S1 keyway',(168,71,862.3),(176,75,863.5),BLACK,G,.36)
    box('S1 blade',(175.7,71.1,855.6),(181.5,74.9,856.4),BRASS,G,.18)

def signal(points,r):
    # The installed STA node marks the back of the 14.7 mm plug.
    f=plugs.frame(np.asarray(points[0])-14.7*X,Y,Z)
    plugs.collar(f,'S1 seal',.14,2,11.2,10.4,1.5,plugs.SEAL)
    plugs.collar(f,'S1 plug',2,12.2,11.4,10.5,1.6,plugs.LOCK)
    plugs.collar(f,'S1 retainer',11.8,14.7,9.6,9.2,1.3,plugs.INS)
    plugs.blank(f,'S1',8.7,8.6,14.7)
    loft('S1 latch',[[f(x,y,d) for x,y in ((-2.3,h),(2.3,h),
         (2.3,h+.94),(-2.3,h+.94))] for d,h in ((-3,7.5),(3,6.5),(5,5.1),
         (7,5.1),(13,7.1))],BLACK,G)
    for d in (10,11.8,13.5):
        tube('release ridges',[f(x,7+.36*(d-10),d) for x in (-2.15,2.15)],.5,DARK,G,6)
    turn('S1 gland',f(0,0,14.5),X,[(0,1.2),(0,3.2),(2,3.2),(2.4,2.6),
         (2.9,3),(3.5,2.6),(3.9,2.9),(5.1,2.1),(5.1,1.2)],RUBBER,13)
    q=free_length(points,15.)
    lead('S1 lead',curve([f(0,0,18.5),f(0,0,22),q[0],q[0]+.55*X],2),'B-W',Z,1.41)
    neck(q,r)
    return q

def jacket(a,b,plain):
    if a in ('EA1','EF1') or b in ('EA1','EF1'):
        import lc_srs
        return lc_srs.LOCK
    return plain

def impact(code,p,r):
    # Identification only. The front sensor lead is sealed and clipped
    # with the engine room main loom. The pigtail exits on the rear side.
    import lc_srs
    s=1 if code=='A15' else -1
    f=plugs.frame((-522,719.5*s,940),Y,Z)
    plugs.collar(f,'SRS plug',0,15.2,16,15,2.4,lc_srs.LOCK)
    plugs.collar(f,'rear lock',14,16.7,13,12,1.5,lc_srs.LOCK)
    plugs.blank(f,code,12,11,16.7)
    loft('secondary retainer',[[f(x,y,k) for x,y in ((-3,7),(3,7),(3,9),(-3,9))]
             for k in (3,13)],lc_srs.CLIP,G)
    colors=('BR','W-R') if s==1 else ('BR-W','B-W')
    pitch,_=plugs.centers(code,12,11)
    for (x,y),col in zip(pitch,colors):
        turn('seal',f(x,y,16),X,[(0,.8),(0,1.8),(2,1.8),(2.5,1.26),(2.5,.8)],plugs.SEAL,10)
        lead(code+' lead',curve([f(x,y,18),f(x,y,21),f(x*.42,y,27),f(x*.38,y,30)],2),col,Z,.94)
    neck(p,r)
    return p

def check_lead():
    # ECS p.3, ABS p.5. Keep the known circuits at the back of D1,
    # without populating unused diagnostic cavities on the front.
    f=plugs.frame((150,-716,998),-X,Y)
    pitch,_=plugs.centers('D1',28,14)
    colors={3:'W-B',11:'P-B',12:'B-R',16:'W'}
    for (u,v),(i,*_) in zip(pitch,plugs.CAV['D1'][0][2]):
        if i in colors:
            turn('wire collar',f(u,v,0),-Z,[(0,.9),(0,1.65),(2,1.65),(2,1.)],plugs.SEAL,10)
            lead('D1',curve([f(u,v,1.7),f(u,v,5),f(.45*u,v*.5,16),
                   f(.24*u,.35*v,26)],2),colors[i],Y,1.)

def fittings():
    # W1 passes down through the pierced LH apron shelf. The horn
    # boots remain on the two side tabs. EM0011U HS p.1.
    check_leads={'H9':(-689,-147.5,'G-W'),'H10':(-681,-348.5,'G-R')}
    for name,(x,y,color) in check_leads.items():
        turn('horn gland',(x,y,939),-Y,[(0,1.1),(0,3.2),(2,3.2),(3,2.9),
             (4,3.1),(4.8,1.3)],RUBBER,12)
        lead(name,[(x,y-4.5,939),(x,y-13,939)],color,X,1.35)
    turn('W1 grommet',(-529,594,838),Z,[(-3,4.6),(-3,12),
           (-2,13.5),(-1,13.3),(0,12),(1.4,13.6),(2.6,12),
           (2.6,7),(5,6.9),(6,5.9),(6,4.6),(-3,4.6)],RUBBER,20)

def coolant(x,z,tail):
    # E2 inserts into the existing joint sender. EM0011U ECS 7.
    from lc_connectors import INS, SEAL
    p=np.array([x,-60,z+18],float)
    # Two separate blade wells. The sender has 14 x 10 mm inside
    # the rim, with contacts at x = ±3 to z = 31 in this frame.
    for sign in (-1,1):
        y=sign*2.77
        box('E2 shank',p+[-6.4,y-1.53,19.65],p+[6.4,y+1.53,32.2],INS,G,.42)
    for x0,x1 in ((-6.4,-4.56),(-1.44,1.44),(4.56,6.4)):
        box('E2 divider',p+[x0,-1.75,19.65],p+[x1,1.75,32.2],INS,G,.38)
    box('E2 shoulder',p+[-6.4,-4.3,31.75],p+[6.4,4.3,35.2],INS,G,.7)
    box('E2 strain relief',p+[-8,-6,34.6],p+[8,6,37],INS,G,.8)
    # The hook seats below the sensor latch. A bridge returns above
    # the rim, so fit clearance never removes the socket or blades.
    box('latch bar',p+[-12,-2.6,19.1],p+[-10.65,2.6,37],BLACK,G,.4)
    box('hook',p+[-11.8,-2.6,19.1],p+[-9.47,2.6,20.4],BLACK,G,.3)
    box('bridge',p+[-11.3,-2.6,34.85],p+[-7.6,2.6,37],BLACK,G,.4)
    for t,col in enumerate(('G-B','BR')):
        dx=(-1 if t==0 else 1)*3
        a=p+[dx,0,37]
        turn('seal',a,(0,0,1),[(0,.9),(0,2.2),(2,2.2),(2,1)],SEAL,11)
        lead('E2 lead',curve([a+[0,0,1.9],a+[0,0,5],
             np.array(tail)+[-4,0,-dx*.48],np.array(tail)+[0,0,-dx*.38]],2),col,[0,-1,0])

def compressor(tail):
    # AC-FRO 2. A5, lock pickup and clutch share a three-way shell.
    from lc_connectors import SEAL,frame,centers
    box('A5 plug',(-328.4,216.5,783),(-309.6,233.5,797),DARK,G,2)
    box('A5 key',(-323,232,781),(-315,235,793),BLACK,G,.75)
    f=frame((-319,225,797),(1,0,0),(0,1,0))
    points,_=centers('A5',16.5,13)
    for (dx,dy),col in zip(points,('L','BR','B-Y')):
        a=f(dx,dy,0)
        turn('seal',a,(0,0,1),[(0,1),(0,2.5),(3,2.5),(3,1)],SEAL,11)
        lead('A5 lead',curve([a+[0,0,2.6],a+[0,0,5],np.array(tail)+
             [dx*.2,dy*.22,0]],2),col,[0,-1,0])

def ends(a,b,p,r,connectors):
    """Terminate the sleeve before either connector. The trace still
    passes through the center of the mated pair."""
    if a in EXITS:p=breakout(a,p,r,connectors)
    if b in EXITS:p=breakout(b,p[::-1],r,connectors)[::-1]
    if b=='STA':p=signal(p[::-1],r)[::-1]
    if b in ('A15','A16'):p=impact(b,np.asarray(p[::-1],float),r)[::-1]
    return p
