"""Illustrative molded couplers with cavity topology from EM0010U.

Only relative positions and labels come from the installed connector index.
Seals, housings, terminal depth, attachment and wire emergence are estimates.
Mated connectors show the back sides. Refer to the separate EWD face locator
in the viewer for the mating-side pin layout. No populated pin is inferred.
"""
from pathlib import Path
import json,math
import numpy as np
from lc_lib import mesh, loft, box, tube, pipe, curve
from lc_mat import mat, BLACK, RUBBER, DARK, STEEL, RESERV, SATIN
from lc_frame import rrect

G='Wiring'
CAV=json.loads((Path(__file__).parent/'page'/'connectors.json').read_text(encoding='utf8'))
LOCK=mat('Connector secondary lock',(126,132,136),0,.43)
SEAL=mat('Perimeter seal',(65,74,68),0,.83)
INS=mat('Loom sleeve',(44,43,44),0,.65)
SHELL=mat('Connector housing',(195,193,176),0,.46)
SOCKET=mat('DLC3 connector',(208,205,189),0,.52)
INK=mat('Empty cavity',(19,21,20),0,.92)
TAPE=mat('Harness binding tape',(28,27,26),0,.35)
def frame(c,u,v):
    o=np.array(c,float)
    a,b=np.array(u,float),np.array(v,float)
    n=np.cross(a,b)
    return (lambda x,y,z:o+x*a+y*b+z*n)

# These harnesses use frame(u, v, cross(u, v)) on both halves.
# Vehicle -> scene is (y, z, -x), a reflection. Looking toward a plug
# from the wire side with v up, screen right is -u. This already
# supplies the mirror relative to the Toyota mating-face drawing.
# Keep custom cowl J/B axes and separate front-face views independent.
_FRAME_ENTRY = frozenset({
    # AV
    'T20', 'T21', 'T22', 'S6', 'S7', 'N2', 'N3', 'N4',
    'D26', 'R39', 'P5',
    # kick
    'IA2', 'ID3', 'ID5', 'ID4', 'IV3', 'IV4',
    # door
    'IC2', 'IY2',
    # pillar
    'BA3', 'BC3', 'BA4', 'BC4',
    # dash
    'Ia2', 'Ib1', 'Ia3', 'Ia4', 'Ic2', 'Id1', 'Id3',
    # floor
    'BB1', 'BD2', 'BD3', 'BD4', 'BF2', 'BF3', 'BF4', 'BL1',
    'BL3', 'BL4', 'BL5', 'BW1', 'IP3', 'Ig1',
    # roof
    'IE2', 'BR1', 'BI1', 'O5', 'F11', 'M3', 'I22', 'M2',
    'F10', 'R27', 'P10', 'P11',
    # tail
    'BH1', 'BH2', 'BP3', 'BP4', 'BQ2', 'BY1', 'BZ1',
})

def centers(code,w,h,which=0,back=True):
    """Fit the factual diagram to an illustrative insert. Flip only when
    looking at the wire-entry side of that same half."""
    p=np.array([q[1:] for q in CAV[code][0][2+which]],float)
    d=np.ptp(p,axis=0); c=(np.min(p,axis=0)+np.max(p,axis=0))*.5
    xsign=-1 if back and code not in _FRAME_ENTRY else 1
    a=(p-c)*np.array([xsign,-1])*np.array([w,h])/(d+[104,127])
    sz=min(w*96/(d[0]+104),h*112/(d[1]+127))
    if len(a)>1:
        delta=np.linalg.norm(a[:,None]-a[None,:],axis=-1)
        sz=min(sz,np.min(delta+np.eye(len(a))*100))
    return a,sz

def blank(f,code,w,h,z,which=0):
    """Individual closed blanking wells. Avoid one Blender object per pin."""
    pts,pitch=centers(code,w,h,which)
    rad=min(pitch*.38,2.12)
    v=[]; fac=[]
    for x,y in pts:
        start=len(v)
        for s,t in ((rad*1.10,-.5),(rad,.12),(rad*.70,.13)):
            v.extend(f(x+sx*s,y+sy*s,z+t) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)))
        for i in range(8):
            q=start+i; end=start+4*(i//4)+(i+1)%4
            fac.append((q,end,end+4,q+4))
        fac.append(tuple(range(start+8,start+12)))
    mesh('cavity blanks '+code,v,fac,INK,G,42)

def collar(f,name,z0,z1,w,h,r,col):
    a=[f(x,y,z0) for x,y in rrect(-w/2,w/2,-h/2,h/2,r,2)]
    b=[f(x,y,z1) for x,y in rrect(-w/2,w/2,-h/2,h/2,r,2)]
    return loft(name,[a,b],col,G,sharp=40)

def axes(code):
    # EH1 attaches vertically to the hood lock support.
    X,Y,Z=np.eye(3)
    return (-Y,X,Z) if code=='EH1' else (Y,Z,X)

def hood_pair(p,l,w,h):
    u,v,d=axes('EH1')
    f=frame(p,u,v)
    for z0,z1,s,col in ((-.412,-.055,.98,BLACK),(-.105,.012,1.,INS),
                         (.012,.073,.96,SEAL),(.073,.43,.92,BLACK)):
        collar(f,'shell EH1',l*z0,l*z1,w*s,h*s,5,col)
    for sign,side in ((-1,0),(1,1)):
        face=frame(p,sign*u,v)
        collar(face,'entry',.4*l,.481*l,.84*w,.78*h,4,BLACK)
        blank(face,'EH1',.72*w,.724*h,.481*l,side)
    loft('thumb ramp',[[f(x,y,z) for x,y in ((-3,j),(3,j),(3,j+1.3),(-3,j+1.3))]
              for z,j in ((-8,8.5),(-3,8),(2,8),(6,9.8))],INS,G)
    # Short retaining foot at the lock brace.
    x,y,z=p
    box('standoff',(x+8,y-4,z-4),(-664,y+4,z+4),BLACK,G,1.)

def connector(code,p,size):
    """Coupler side walls, paired inserts, engagement seam and thumb ramp."""
    l,w,h=size
    if code=='EH1':
        hood_pair(p,l,w,h)
        return
    x,y,z=p
    # Wide dimension is normally transverse and latch uppermost.
    f=frame(p,(0,1,0),(0,0,1))
    r=2.45 if h>20 else 2.
    outside=code[0]=='E' or code.startswith(('BF','Bb','Bc','BL'))
    a,b=(LOCK,INS) if outside else (SHELL,LOCK)
    # EM0011U 2UZFEL-WG p.2. The two yellow pairs belong to the
    # front impact sensors. They are separate from charging and AHC.
    if code in ('EA1','EF1'):
        import lc_srs
        a,b=lc_srs.LOCK,lc_srs.LOCK
    elif code in ('EG1','EB3'):a,b=INS,DARK
    elif code=='EB2':a,b=BLACK,BLACK
    for d0,d1,scale,col in ((-.39,-.05,.96,a),(-.08,.015,1.,a),
                            (.014,.084,.934,SEAL),(.08,.422,.89,b)):
        collar(f,'shell '+code,d0*l,d1*l,w*scale,h*scale,r,col)
    # The two actual faces are inside. Exterior entry grids give context
    # for bundled wire ends. Position and number of assigned wires vary.
    for sign,which in ((-1,0),(1,1)):
        face=frame(p,(0,sign,0),(0,0,1))
        cap=a if sign==-1 else b
        if not outside:cap=LOCK if sign==-1 else SHELL
        collar(face,'retainer',.385*l,.481*l,.775*w,.771*h,1.1,cap)
        blank(face,code,.72*w,.724*h,.481*l,which)
        for dy in (-.362,.362):
            for xx in (.16,.31):
                tube('sleeve rib',[f(w*dy,-h*.40,sign*l*xx),f(w*dy,h*.40,sign*l*xx)],.58,a,G,6)
    for sy in (-1,1):
        box('key tang',(x-.21*l,y+sy*.43*w-1,z-.43*h),
                       (x+.19*l,y+sy*.43*w+1,z-.12*h),b,G,.5)
    for sy in (-1,1):
        box('locking ear',(x-.17*l,y+3.9*sy-1.,z+.41*h),(x+.13*l,y+3.9*sy+1.,z+.5*h+3.4),a,G,.52)
    box('release lever',(x-.29*l,y-3.5,z+.5*h+1.8),(x+.25*l,y+3.5,z+.5*h+3.4),b,G,.6)
    for dx in (-.25,-.18,-.11):
        box('grip',(x+l*dx-.44,y-3.,z+h*.5+3.1),(x+l*dx+.44,y+3.,z+h*.5+4.1),a,G)
    if code in ('EA1','EF1'):
        box('secondary retainer',(x-1.4,y-3.5,z+.5*h+3.42),
            (x+5.2,y+3.5,z+.5*h+4.82),lc_srs.CLIP,G,.43)
    if outside:
        collar(f,'dust seal',l*.062,l*.084,w*.988,h*.975,r,SEAL)

def bank(c,u,v,plugs,h,tail,harness='Dash wire'):
    """Molded connector bank, shown engaged, in terminal-table order.
    u across the bank, v up, tail at the transition to harness wrap."""
    f=frame(c,u,v)
    extent=sum(w for code,w in plugs)+2.4*(len(plugs)-1)
    left=-extent/2
    for i,(code,w) in enumerate(plugs):
        mid=left+w/2
        def loc(x,y,z):return f(mid+x,y,z)
        left+=w+2.4
        collar(loc,code+' bezel',-2,4,w,h,1.8,INS)
        collar(loc,code+' engagement',3.5,7,w*.90,h*.88,1.1,SHELL)
        collar(loc,code+' body',6.7,15,w*.94,h*.93,1.4,(LOCK,RESERV)[i%2])
        collar(loc,code+' grid',14.7,16,w*.82,h*.77,.8,SHELL)
        blank(loc,code,w*.79,h*.745,16)
        loft('lock '+code,[[loc(x,y,z) for x,y in
            ((-3.5,h*.43),(3.5,h*.43),(3.5,h*.5+d),(-3.5,h*.5+d))]
            for z,d in ((4,1.6),(13,2.3),(16,2.2))],LOCK,G)
        if tail is not None:
            # Flat split before the protective tape sleeve. Wire population
            # is described by the EWD, never inferred from cavity count.
            # These short tails form part of the harness. Keeping them
            # on a device caused the fit pass to trim them at the tape.
            # Bundles are schematic, not pin assignments.
            center=loc(0,0,20.)
            d=np.array(tail)-center
            a0=np.array(u,float)
            b0=np.array(v,float)
            n=np.cross(a0,b0)
            reach=max(0,np.dot(d,n))
            elbow=min(6,max(2,reach*.26))
            gather=center+d*.48+n*elbow
            for a,b,m in [(-.24,-.07,INS),(-.08,.07,SEAL),(.08,-.07,SEAL),(.24,.07,INS)]:
                start=loc(a*w,b*h,16.)
                path=[start,start+n*2.6,center+d*.20+n*elbow+a*a0*w*.7+b*b0*h*.87,
                      gather+a*a0*6+b*b0*7]
                obj=tube('lead group',curve(path,2.2),1.16,m,G,7,transport=True)
                obj['pid']=harness
            obj=tube('binding',curve([center+d*.445+n*elbow,gather+d*.14,
                     center+d*.83+n*elbow*.47,np.array(tail)],2.4),3.04,TAPE,G,9,transport=True)
            obj['pid']=harness

def can_joint():
    # InpaneL-P3 and JC-RH. Four two-terminal branches, not a diagnostic
    # jumper. The assignment of each socket to a side of the block is schematic.
    x,y,z=760,-712,772
    box('instrument clip',(x-10,y-11,z-16),(x+10,y-7.8,z+14),LOCK,G,1.5)
    box('bridge',(x-16,y-9,z-20),(x+16,y+9,z+14),SOCKET,G,1.65)
    box('step',(x-16.4,y-9.4,z+11),(x+16.4,y+9.4,z+14),SHELL,G,.65)
    for k,code in enumerate(('J29','J30','J31','J32')):
        u=x-11.7+k*7.8
        box('recess',(u-3.75,y-7.9,z+13.9),(u+3.75,y+7.9,z+14.5),INK,G,.3)
        box('plug '+code,(u-3.5,y-6.6,z+14.1),(u+3.5,y+6.6,z+23),SHELL,G,.55)
        box('latch',(u-2.2,y+5.9,z+14),(u+2.2,y+8.7,z+21),SHELL,G,.4)
        for j in (-1,1):
            a=y+j*2.8
            box('wire entry',(u-1.6,a-1.8,z+22.8),(u+1.6,a+1.8,z+23.2),INK,G,.1)
            tube('pair',[(u,a,z+23),(u,a,z+25),
                (x+(u-x)*.18,y+j*1.1,z+30)],1.03,INS if j<0 else LOCK,G,8)

def check():
    # D1. Relative cavity positions come from the connector drawing.
    # Dimensions are illustrative. Do not infer a contact from a well.
    x,y,z=150,-716,1020
    box('socket base',(x-22,y-14,z-15),(x+22,y+14,z+11),BLACK,G,3.1)
    box('loom entry',(x-15,y-8,z-22),(x+15,y+7,z-14),INS,G,2)
    box('retainer',(x-8,y-17,z-13),(x+9,y-13,z+5),LOCK,G,1)
    f=frame((x,y,z),(1,0,0),(0,1,0))
    pts,step=centers('D1',43,23,back=False)
    for a,b,w,h in [(-15.86,0,12.1,21),(-5.55,6.9,6.2,7.3),
                      (-5.55,-7,6.2,7.3),(2.88,0,8.65,21),(10.27,0,5.2,21),
                      (18.1,4.45,8.1,11.5),(17.6,-7.1,9.5,7.2)]:
        box('mold',(x+a-w/2,y+b-h/2,z+10),(x+a+w/2,y+b+h/2,z+15),INS,G,.66)
    for (n,_,_),(a,b) in zip(CAV['D1'][0][2],pts):
        w,h=(2.12,2.33) if n in (4,15,19) else ((1.65,1.8) if n in (22,23) else (1.39,2.04))
        a,b=float(a),float(b)
        loft('D1 terminal well',[[f(a+u*(w+s),b+v*(h+s),t)
             for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for t,s in ((14.7,.42),(17,.42),(17.18,.13),(16.75,-.09),(15,-.13))],
             DARK,G,caps=False,sharp=22)
        box('recess',(x+a-w,y+b-h,z+14.94),(x+a+w,y+b+h,z+15.16),INK,G,.2)
    # The hinge seats along the bottom of the weather skirt. A higher
    # pivot drives the rear lip through the D1 terminal wells.
    tube('hinge',[(x-24,y-8,z+8),(x-24,y+8,z+8)],1.25,LOCK,G,14)

def check_lid():
    from lc_controls import label
    x,y,z=150,-716,1020
    from lc_lib import cut
    # Draft the inside of the catch edge clear of the rear terminal
    # mold as the cap begins to swing open.
    rim=loft('D1 weather cap',[[(u+x,v+y,z+t) for u,v in
         rrect(-a,23.35 if t==8 and a<23 else a,-b,b,2.2,3)]
         for a,b,t in ((24,16,8),(24,16,21),(23.1,15.1,22),(22.6,14.6,20),(22.6,14.6,8))],
         BLACK,G,caps=False,sharp=29)
    # Open the skirt around the fixed pin, including its end faces.
    cut(tube('hinge relief',[(x-24,y-8.25,z+8),(x-24,y+8.25,z+8)],
             1.44,BLACK,G,16),[rim])
    for s in (-1,1):
        tube('knuckle',[(x-24,y+s*h,z+8) for h in (8.32,11.85)],1.55,BLACK,G,16)
    box('cover',(x-23.2,y-15.2,z+19.8),(x+23.2,y+15.2,z+22),BLACK,G,1.45)
    box('catch',(x+22.8,y-5,z+5),(x+26,y+5,z+16),DARK,G,.9)
    label('DIAGNOSIS',(x,y,z+22.07),3.45,35,LOCK,(-1,0,0),(0,1,0),G)

def dlc3():
    # D7 connector drawing 90980-11665. EM0010U places the wider edge
    # BELOW the center bar. Pin 1 is at bottom right in this orientation.
    f=frame((1001,294,808),(0,-1,0),(1,0,0))
    # u x v points up here, so negative depth is toward the mating face.
    def shell(x,y,z):
        return f(x,y,-z)
    outline=[(-19.7,-9.7),(19.7,-9.7),(21,-8.1),(17.2,8.9),
             (16.3,9.7),(-16.3,9.7),(-17.2,8.9),(-21,-8.1)]
    loft('D7 rear housing',[[shell(x*k,y*k,t) for x,y in outline] for t,k in
         ((-28,.94),(-26,1),(-9,1),(-3,.986))],SOCKET,G)
    loft('D7 shroud',[[shell(x*k,y*k,t) for x,y in outline] for t,k in
         ((-5,1.),(-1,1.),(.4,.97),(.4,.884),(-1,.863),(-4,.86))],
         SOCKET,G,closed=True,caps=False,sharp=34)
    box('recess',(993,277,810),(1009,311,811.8),INK,G)
    for y in (-23,23):
        box('panel tab',(993,294+y-4,816),(1009,294+y+4,829),SOCKET,G,1.5)
        box('catch',(995,294+y-4,813),(1007,294+y+4,817),LOCK,G,.7)
    # Individual tapered cavity walls and dark, recessed openings. These
    # show the sixteen positions, not an assertion of terminal population.
    outline=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for n,_,_ in CAV['D7'][0][2]:
        u=3.65*(3.5-(n-1)%8)
        v=(1 if n>8 else -1)*4.24
        loft('D7 cavity',[[shell(u+x*a,v+y*b,z) for x,y in outline]
              for z,a,b in ((-3,1.8,3.84),(-.62,1.8,3.84),(-.45,1.22,2.7),(-3,1.12,2.4))],
              SOCKET,G,closed=True,caps=False,sharp=27)
        box('well',(1001+v-2.49,294-u-1.18,810.3),(1001+v+2.49,294-u+1.18,811.4),INK,G)
    box('isolation rib',(1000.4,278,807.9),(1001.6,310,811),SOCKET,G,.22)
    from lc_controls import label
    for pin in (1,8,9,16):
        u=15.92 if pin in (1,9) else -15.92
        v=-4.3 if pin in (1,8) else 4.3
        label(str(pin),shell(u,v,.47),1.6,2.4,LOCK,(0,-1,0),(1,0,0),G)

def binding(seq,r,exterior):
    """Banded sleeve and split-loom ribs following the centerline.
    Locate all bands by arc length, never by the vertex density of a bend.
    """
    pts=np.asarray(seq,float)
    ds=np.linalg.norm(np.diff(pts,axis=0),axis=1)
    dist=np.r_[0,np.cumsum(ds)]
    if dist[-1]<48:return
    starts=np.arange(33.,dist[-1]-16.,183 if r>5 else 236)
    v=[];faces=[];segments=10
    # Single batched mesh per run to keep the real-time model small.
    for d in starts:
        def at(u):
            i=max(0,min(len(ds)-1,int(np.searchsorted(dist,u)-1)))
            return pts[i]+(pts[i+1]-pts[i])*((u-dist[i])/ds[i])
        a,b=at(d-6),at(d+6)
        if np.linalg.norm(b-a)<8:continue
        t=(b-a)/np.linalg.norm(b-a)
        y=np.cross(t,[0,0,1] if abs(t[2])<.93 else [0,1,0]); y/=np.linalg.norm(y)
        z=np.cross(t,y)
        rings=[(-7,r*.98),(-5.5,r+1.24),(5.5,r+1.24),(7,r*.98)]
        if exterior and r>=5:
            rings=[(-12,r*.98)]+[(x+du,r+w) for x in (-9,-3,3,9)
                for du,w in ((-2.2,.38),(-1.4,1.65),(1.4,1.65),(2.2,.38))]+[(12,r*.98)]
        u0=len(v)
        for length,rad in rings:
            for k in range(segments):
                alpha=2*math.pi*k/segments
                v.append(at(d+length)+rad*(y*math.cos(alpha)+z*math.sin(alpha)))
        for i in range(len(rings)-1):
            for k in range(segments):
                l=u0+i*segments+k; rr=u0+i*segments+(k+1)%segments
                faces.append((l,rr,rr+segments,l+segments))
    if v:mesh('ribbed conduit' if exterior else 'wrap',v,faces,INS if exterior else TAPE,G,29)
