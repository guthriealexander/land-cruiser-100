"""Accessory outlets, lighter and ashtray lamp, 2006 U.S. dash.

EM0011U CIL, POS, ILL and AS-NS identify the leads. D-45/46 and D-53 of
Toyota's general harness book supplies housing profiles, not pin functions.
Locations are schematic, including splits and lengths of exposed pairs.
"""
import numpy as np
from lc_lib import loft, tube, curve, cut
from lc_frame import rrect
from lc_mat import BLACK, BRASS, mat
import lc_connectors as plugs
from lc_engine_plugs import lead
from lc_dash_centers import latch

G='Wiring'
DASH='Dash wire'
FLOOR='Floor No.1 wire'
WHITE=mat('Ivory connector resin',(220,217,199),0,.51)
GRAY=mat('Gray connector resin',(132,138,142),0,.51)
X,Y,Z=np.eye(3)
# Origin at engagement plane. The normal points toward the incoming loom.
DEV={
 'C10':((1057,-17,883),-Y,GRAY,{1:'W-B',2:'GR'},15.5,15.5),
 'P4': ((1057,-88,883),-Y,WHITE,{1:'W-B',2:'G-R'},15.5,15.5),
 'A29':((998,57,871.8),-Y,WHITE,{1:'G',2:'W-G'},12.2,8.6),
 'C11':((1056,-35.4,883),-Y,GRAY,{1:'W-G',2:'G'},13.4,8.7),
 'W4': ((2829,787,1049),Y,WHITE,{1:'L-B',2:'L-W',3:'L-R',4:'L-Y'},15.4,13),
 'P9': ((3629,704,1164),-X,WHITE,{1:'W-B',2:'G-R'},14,10)}
N={k:v[0] for k,v in DEV.items()}
N.update(CigTap=(995,-64,857),AshTap=(965,13,859),P9Tap=(3481,763,1082))
SEG=[
 (DASH,4,'IGC',[(1014,-156,891),(1011,-140,863),(998,-106,857)],'CigTap'),
 (DASH,2.7,'CigTap',[(1007,-86,862),(1018,-88,883),(1029,-88,883)],'P4'),
 (DASH,2.6,'CigTap',[(998,-29,862),(1017,-17,883),(1029,-17,883)],'C10'),
 (DASH,1.9,'CigTap',[(1004,-46,863),(1020,-35.4,883),(1029,-35.4,883)],'C11'),
 (DASH,1.9,'CigTap',[(978,-28,855)],'AshTap'),
 (DASH,1.9,'AshTap',[(959,40,866),(962,57,871.8),(970,57,871.8)],'A29'),
 (FLOOR,4.15,'BMs',[(3458,738,866),(3456,763,958)],'P9Tap'),
 # W4 exits downward near the front end of the JBL enclosure.
 # Follow the sill to the LH quarter, then rise at the wheelhouse.
 # JC22 is a loom waypoint only. No splice to J22 or the outlet.
 (FLOOR,3.25,'JC22',[(2470,727,794),(2520,761,818),(2597,790,851),
                      (2646,800,952),(2706,801,992),(2788,787,1002),
                      (2829,787,1006)],'W4'),
 (FLOOR,2.65,'P9Tap',[(3496,761,1175),(3537,757,1176),(3600,747,1174),
                     (3629,737,1164)],'P9')]

def wiring(n,seg):
    if n.keys() & N.keys():
        raise ValueError(n.keys() & N.keys())
    n.update(N);seg.extend(SEG)

def cavities(code):
    c,u,color,wires,w,h=DEV[code]
    f=plugs.frame(c,u,X if code=='W4' else Z)
    # frame() already projects local +x toward the left at wire entry.
    points,_=plugs.centers(code,w-2.7,h-2.5,back=False)
    pins={a[0]:p for a,p in zip(plugs.CAV[code][0][2],points)}
    if wires.keys()!=pins.keys():
        raise ValueError('incomplete accessory connector '+code)
    return f,pins

def socket(code):
    # Fixed side. The blades remain with the part when the loom moves.
    f,pins=cavities(code)
    _,u,_,_,w,h=DEV[code]
    plugs.collar(f,'terminal base',-8.25,-1.4,w+.5,h+.55,1.8,BLACK)
    plugs.collar(f,'socket rim',-2,-.13,w+1,h+1,1.6,plugs.INS)
    for pin,(x,y) in pins.items():
        a,b=(.41,1.68) if code in ('P4','C10') and pin==1 else (1.68,.41)
        loft('spade',[[f(x+i*a,y+j*b,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                      for z in (-.18,1.86)],BRASS,G)

def bind(code,path,r):
    # Short tape overlaps at the breakout, including the join between
    # the two sections of the small illumination lead.
    if code not in ('CigTap','AshTap','P9Tap'):return
    q=np.asarray(path,float);d=q[-1]-q[-2];d=d/np.linalg.norm(d)
    tube('branch wrap',[q[-1]+a*d for a in (-9,-7,-2,.6)],
         [1.03*r,1.26*r,1.26*r,1.12*r],plugs.INS,G,10)

def branch(code,path,r):
    if code not in DEV:return False
    c,u,color,wires,w,h=DEV[code]
    f,pins=cavities(code)
    v=X if code=='W4' else Z
    diagonal=code in ('C10','P4')
    housing={}
    if diagonal:
        # The key is diagonal. Two orthogonal blade pockets have different
        # widths. Only the wire-entry side is mirrored from the EWD.
        for pin,(x,y) in pins.items():
            a,b=(3.45,4.1) if pin==1 else (4.1,3.46)
            housing[pin]=loft('offset tower',[[f(x+i,y+j,z) for i,j in rrect(-a+t,a-t,-b+t,b-t,.87,2)]
                 for z,t in ((.04,.45),(2,0),(9.1,0),(10.6,.5))],color,G)
        loft('key bridge',[[f(-i,j,z) for i,j in ((-1,-5),(-5,-1),(1,5),(5,1))]
             for z in (2.62,9.8)],color,G)
        for x,y in ((-1.7,-3),(1.7,3)):
            tube('locator',[f(x,y,.8),f(x,y,9.4)],1.04,color,G,7)
    elif code=='C11':
        # Flared lamp housing, wide outer shoulders, central latch.
        shell=loft('flared housing',[[f(x*t,y,z) for x,y in
                ((-6.7,3.8),(-4.5,-4.1),(4.5,-4.1),(6.7,3.8))]
             for z,t in ((.1,.91),(2.2,1),(9.4,1),(10.6,.94))],color,G,sharp=33)
        latch(plugs.frame(f(0,0,5.26),u,Z),w,h-.65,color)
    else:
        shell=plugs.collar(f,code+' plug',.02,9.6,w,h,1.2,color)
        plugs.collar(f,'lock insert',8.9,10.6,w-.9,h-.7,1.14,color)
        latch(plugs.frame(f(0,0,5.26),u,v),w,h,color)
        for s in (-1,1):
            tube('polarizing rib',[f(s*w*.48,-.7,z) for z in (1.5,8.65)],.76,color,G,6)
    d=np.cross(u,v)
    end=f(0,0,24)
    for pin,(x,y) in pins.items():
        # Seat the fixed blade in the removable housing. Cut only the
        # appropriate nose, never the neighboring tower or a wire.
        # The dimensions illustrate the two key directions, not fit data.
        a,b=(.66,1.93) if diagonal and pin==1 else (1.93,.66)
        pocket=loft('blade pocket',[[f(x+i*a,y+j*b,z)
                    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                    for z in (-.52,2.46)],plugs.INK,G)
        cut(pocket,targets=[housing[pin] if diagonal else shell])
        a,b=(1.41,2.12) if diagonal and pin==1 else (2.1,1.41)
        loft('wire entry',[[f(x+i*a,y+j*b,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
              for z in (10.24,10.7)],plugs.INK,G)
        col=wires[pin]
        # C10/P4 positions are stacked as well as offset. Keep the pair
        # distinct at the binding tape, with no individual rubber seals.
        t=1 if x>0 else -1
        pair=(u*t+(1 if y>0 else -1)*v)*.41 if code=='W4' else u*t*.4
        pts=curve([f(x,y,10.58),f(x,y,14.6),f(.75*x,.7*y,18),
                   end+pair*r+d*.55],2.1)
        lead('accessory conductor',pts,col,v+.26*u,min(r*.43,1.07))
    q=np.array(path[::-1],float)
    k=np.flatnonzero((q-end)@d>.95)
    if not len(k):raise ValueError('short termination '+code)
    tube('wrap',np.vstack([end,q[k[0]:]]),r,plugs.TAPE,G,9,transport=True)
    tube('binding',[end+d*z for z in (0,1,5.4,5.9)],[r*1.12,r*1.26,r*1.26,r],plugs.INS,G,10)
    return True
