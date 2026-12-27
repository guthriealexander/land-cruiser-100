"""Windshield outlet, side glass ducts and dash-top sensors.

RM0010U RM000001ATV001X (panel components), RM000001ATX001X,
RM0000018PM000X and RM000001BL7000X. A18 and A31 have different
functions and are on opposite sides, per EM0011U InpaneL-P1. The
slot width, webs, branch bends and wire lengths are illustrative.
"""
import math
import numpy as np
from lc_lib import part,loft,mesh,triangulate,smooth,tube,box,lathe_v
from lc_mat import mat,BLACK,DARK,RUBBER,SATIN
from lc_frame import rrect
G='Cabin'
AIR='Air conditioning'
PAD='Instrument panel'
BODY=mat('Defroster housing',(42,39,35),0,.64)
FOAM=mat('Air duct foam seals',(23,22,20),0,.95)
WELL=mat('Defroster throat',(13,13,13),0,.92)
GLASS=mat('Light sensor lens',(33,28,39),.18,.19)
RIM=mat('Sensor flange',(33,31,30),.07,.35)
SPAN=502.
TOP=17.2
SOL='Solar sensor'
ALC='Automatic light control sensor'

def x0(y):
    return 683+37*(np.asarray(y)/SPAN)**2

def top(x,y):
    """Meet rows one and two of the safety pad without a flat patch."""
    y0=np.abs(np.asarray(y))/.945
    a=(y0/762)**2
    t=smooth(236,176,y0)
    xx=np.maximum(640.,600+72*a)
    x1=640+120*(1-.05*(y0/762)**3)
    return 1234+4*t-14*a+(12+2*t)*(x-xx)/(x1-xx)

def locate(s):
    y=580. if s>0 else -550.
    x=float(x0(y))
    return np.array([x,y,float(top(x,y))])

def lead_end(s):
    return tuple(locate(s)-[0,0,44.5])

def slot(d):
    # Nearly square ends with small corner fillets. The outlet follows
    # the sweep of the windshield in plan and the crown across the dash.
    path=rrect(-TOP/2-d,TOP/2+d,-SPAN-d,SPAN+d,5.4+d,6)
    pts=[]
    for a,b in zip(path,path[1:]+path[:1]):
        n=max(1,math.ceil(math.dist(a,b)/13.))
        pts.extend((np.array(a)*(1-j/n)+np.array(b)*(j/n)) for j in range(n))
    u=np.asarray(pts)
    u[:,0]+=x0(u[:,1])
    return u

def shape(path,d=0):
    x,y=np.transpose(path)
    return np.stack((x,y,top(x,y)+d),-1)

def roof(rows,finish):
    """Return the triangulated pad with the through-slot and two apertures."""
    a,b=rows[0],rows[-1]
    bound=[r[1] for r in rows]+[r[2] for r in rows[::-1]]
    border=np.array([q[:2] for q in bound])
    # The thin triangular returns of the windshield stay on the original
    # grid. Restrict the retriangulated section to the vent footprint.
    angles=np.linspace(0,2*math.pi,36,endpoint=False)
    circle=np.stack((np.cos(angles),np.sin(angles)),-1)
    holes=[locate(s)[:2]+circle*10.65 for s in (1,-1)]
    u,faces=triangulate([border,slot(0),*holes],11.2)
    vertices=shape(u)
    for v in bound:
        d=np.linalg.norm(u-v[:2],axis=1)
        i=d.argmin()
        if d[i]<.003:vertices[i]=v
    rim=[shape(slot(0)),shape(slot(-.61),-.29),shape(slot(-.93),-1.08),
         shape(slot(-.9),-3.32),shape(slot(-.54),-4.25)]
    loft('windshield outlet lip',rim,finish,G,caps=False,sharp=51)
    for y in np.linspace(-489,489,68):
        # Rounded webs form a molded grille across the open duct.
        rings=[]
        for x in np.linspace(-8.15,8.15,6):
            path=[(x0(y+dy)+x,y+dy,z) for dy,z in
                  ((-1.1,-3.65),(-1.13,-1.1),(-.92,-.56),(-.51,-.36),
                   (.47,-.36),(.96,-.55),(1.09,-1.14),(1.1,-3.65))]
            rings.append([(xx,yy,top(xx,yy)+z) for xx,yy,z in path])
        loft('outlet divider',rings,finish,G,sharp=52)
    for q in holes:
        loft('flange rebate',[shape(q),shape(q,-5.8)],finish,G,caps=False)
    return vertices,faces

def sensors():
    from lc_engine_plugs import connector
    import lc_connectors as plugs
    for s,code,sensor,asm in [(1,'A18',SOL,AIR),(-1,'A31',ALC,'Instrument panel')]:
        c=locate(s)
        label='Connector '+code
        with part(sensor,asm,'traced',32,out=(0,0,1)):
            def face(r,offset,follow=1):
                t=np.linspace(0,math.tau,36,endpoint=False)
                x,y=c[0]+r*np.cos(t),c[1]+r*np.sin(t)
                return np.stack([x,y,c[2]+offset+follow*(top(x,y)-c[2])],axis=-1)
            loft('sensor bezel',[face(9.78,-13,0),face(9.78,-2),
                face(9.98,-.71),face(10.09,.18),face(12.19,.22),
                face(12.23,1.33),face(11.8,1.96),face(11.13,2.24),
                face(8.26,2.22),face(8.1,1.83)],RIM,G)
            loft('photoelectric lens',[face(r,v) for r,v in
                [(8.06,1.85),(7.91,2.85),(7.1,3.73),(5.21,4.84),(2.87,5.37),(.25,5.77)]],GLASS,G)
            for sign in (-1,1):
                x,y,z=c
                box('side spring',(x-2.75,y+sign*9.4-.6,z-12.7),
                    (x+2.75,y+sign*9.4+.6,z-5.9),DARK,G,.41)
            # SB both leads on the sensor side of No.3 J/B (AC-FRO).
            # The other sensor has a 6-position plug. Show only the three
            # leads the ALC sheet identifies. Keep separate terminal wells.
            connector(code,label,c-[0,0,21],np.array([0.,1.,0.]),np.array([1.,0.,0.]),
                lead_end(s),14 if s>0 else 11,9 if s>0 else 14,
                {1:'SB',2:'SB'} if s>0 else {3:'R',4:'Y',6:'BR'},
                depth=9,wire_radius=.79,insert_color=plugs.SHELL if s>0 else BLACK,wells=True)

def screw(x,y,z):
    lathe_v('screw G',(x,y,z),[(.16,-2.4),(2.96,-2.4),(3.95,-1.48),
            (4.4,-.75),(4.4,0),(.16,0)],SATIN,G,14)
    # The visible drive slots distinguish these from hex-head bolts.
    for a,b in ((2.05,.39),(.39,2.05)):
        box('cross recess',(x-a,y-b,z-2.51),(x+a,y+b,z-2.31),DARK,G)

def nozzle():
    with part('Defroster nozzle',PAD,'traced',35,out=(0,0,-1),
              move='Instrument panel; Side defroster duct No.1; Side defroster duct No.2'):
        # Five G screws from the underside. Leave a continuous airway down
        # to the lower nozzle. Cap only the ends outside the feed.
        loft('foam lip',[shape(slot(r),z) for r,z in
            [(-.3,-4.56),(3.32,-4.66),(3.32,-6.71),(-.3,-6.7),(-.3,-4.56)]],
            FOAM,G,caps=False)
        loft('upper neck',[shape(slot(r),z) for r,z in
             [(4.13,-6.84),(3.55,-9.21),(2.6,-14.1),(.34,-14.1),
              (.32,-8.8),(-.37,-6.84),(4.13,-6.84)]],BODY,G,caps=False)
        for s in (-1,1):
            # The transverse plenum narrows under the outside ends.
            rings=[]
            lengths=[0,24,48,72,96,117,*np.linspace(134,503,25)]
            for u in lengths:
                y=s*u
                h=top(x0(y),y)
                floor=1174+42*smooth(98,497,u)
                w=29-16*smooth(110,500,u)
                rings.append([(x0(y)+dx,y,z) for dx,z in [
                    (-11.1,h-13.82),(-w,floor+5),(-w+2,floor+1),
                    (w-1,floor),(w+2,floor+2),(12,h-13.92)]])
            # Keep the lower feed open between the two inner returns.
            loft('manifold lip', [r[:3] for r in rings[:6]],BODY,G,closed=False,caps=False)
            loft('manifold lip', [r[3:5] for r in rings[:6]],BODY,G,closed=False,caps=False)
            # Open the plenum where each nozzle duct sockets into the wall.
            # Align top and lower edges to the adjacent contour rings.
            outline=[(v[4][1]*s,v[4][2]) for v in rings[:7]]+[
                (v[5][1]*s,v[5][2]) for v in rings[:7][::-1]]
            hole=rrect(87.3,126.7,1187.55,1210.45,3.,4)
            hole=np.array(hole)
            uv,fs=triangulate([outline,hole],7.3)
            def skin(p):
                y,z=np.transpose(p)
                bottom=[np.interp(y,lengths,[r[4][j] for r in rings]) for j in (0,2)]
                top_=[np.interp(y,lengths,[r[5][j] for r in rings]) for j in (0,2)]
                x=bottom[0]+(top_[0]-bottom[0])*(z-bottom[1])/(top_[1]-bottom[1])
                return np.stack((x,s*y,z),-1)
            mesh('side glass takeoff',skin(uv),fs,BODY,G)
            rim=skin(hole)
            end=rim.copy()
            end[:,0]=725.1
            loft('side glass socket',[rim,end],BODY,G,caps=False)
            loft('glass manifold',[r[:5] for r in rings[5:]],BODY,G,closed=False,caps=False,sharp=46)
            loft('manifold return',[r[4:] for r in rings[6:]],BODY,G,closed=False,caps=False,sharp=46)
            mesh('end return',rings[-1],[tuple(range(len(rings[-1])))],BODY,G)
        for y in (-482,-242,0,242,482):
            x=x0(y)+20
            z=top(x,y)
            box('mounting ear',(x-10,y-8,z-9),(x+7,y+8,z-6.9),BODY,G,.64)
            lathe_v('spacer',(x,y,z),[(1.8,-7),(5.5,-7),(5.5,-1.4),(2.1,-1.4),(1.8,-7)],BODY,G,14)
            screw(x,y,z-9.)

def lower():
    def ring(x,y,dx,dy,z,off):
        return np.array([(x+u*dx+off*np.sign(u),y+v*dy+off*np.sign(v),z)
           for u,v in ((-1,-.89),(-.87,-1),(.87,-1),(1,-.89),
                       (1,.89),(.87,1),(-.87,1),(-1,.89))])
    with part('Air duct (defroster)',AIR,'traced',35,out=(0,0,1),move=PAD):
        # The heater-core service slot sits to the right of this bell.
        spec=[(714,60,37.7,59,1120.3),(714,60,37.7,59,1132),
            (714,58,37,62,1140),(711,44,34,75,1152),
            (696,17,29,102,1164),(688,0,27.6,119,1169),
            (685,0,27.6,119,1173.7)]
        skins=[ring(*k,0) for k in spec]+[ring(*k,-1.7) for k in spec[::-1]]
        loft('lower nozzle',skins+[skins[0]],BODY,G,caps=False,sharp=54)
        for spec_ in (spec[:2],spec[-2:]):
            a,b=spec_
            # Narrow sealing strips outside each mouth.
            rings=[ring(*p,d) for p,d in ((a,.2),(a,2.9),(b,2.9),(b,.2),(a,.2))]
            loft('bell seal',rings,FOAM,G,caps=False)

def side_ducts():
    from lc_registers import xform
    for s,n in [(1,1),(-1,2)]:
        tag='Side defroster duct No.'+str(n)
        with part(tag,PAD,'traced',36,out=(0,0,-1),move=PAD):
            # Two bends in plan turn the narrow branch to meet the upper
            # part of the corresponding end register. The passenger side
            # crosses above the airbag case and below the pad.
            path=[(725.35,107,1199,20,12,90),(751,107,1199,20,12,90),
                  (790,133,1202,18,11,32),(810,201,1206,17,11,0),
                  (807,340,1209,17,10,0),(797,456,1208,17,9,0),
                  (798,531,1206,17,9,14),(841,580,1192,18,10,55),
                  (915,610,1193,24,9,75),(969,630,1192,34,8,75),
                  (997,641,1156,40,6.6,86)]
            def mouth(p,off=0):
                x,y,z,w,h,a=p
                a=math.radians(a)
                return [[x+dx*(w+off)*math.cos(a),s*(y-dx*(w+off)*math.sin(a)),
                         z+dz*(h+off)] for dx,dz in
                         ((-1,-.72),(-.84,-1),(.84,-1),(1,-.72),
                          (1,.72),(.84,1),(-.84,1),(-1,.72))]
            def last(d=0):
                return [xform(s*(646-dx*(44+d)),1152.8+dz*(5.7+d),-17.58)
                        for dx,dz in ((-1,-.72),(-.94,-1),(.94,-1),(1,-.72),
                            (1,.72),(.94,1),(-.94,1),(-1,.72))]
            rings=[mouth(p) for p in path]+[last(),last(-1.34)]+[
                mouth(p,-1.34) for p in path[::-1]]
            loft('side demister',rings+[rings[0]],BODY,G,caps=False,sharp=53)
            for p in (0,-1):
                ring=np.array(mouth(path[p],1.12))
                q=np.array(mouth(path[p],.13))
                d=np.array([4.1,0,0])
                loft('gasket',[ring,ring+d,q+d,q,ring],FOAM,G,caps=False)
