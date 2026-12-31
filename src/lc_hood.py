"""LHD U.S. UZJ100 hood, jamb and cowl details.

BRM080E DI-4 fixes the rear hinge-nut spacing. RM0010U 8O8000X,
BPU000X / BPT000X, 8IM001X, 8IK001X and the 2006 parts illustrations
show which fittings are on the hood or on the body. Aperture contours,
mounting heights and hidden reinforcements are estimates.
"""
import math
import numpy as np
from lc_lib import mesh, part, panel, lathe_v, tube, pipe, bolt, box, loft, fillet, smooth, resample, ccw
from lc_frame import turn
from lc_mat import BLACK,DARK,STEEL,SATIN,RUBBER,BRASS,ALLOY
from lc_engine import BOLT

HPIV=(598.,0.,1207.)
X=np.array((1.,0.,0.))
Y=np.array((0.,1.,0.))
Z=np.array((0.,0.,1.))
G='Engine bay'
def surface(x,y):
    from lc_panels import HOODF as H
    x,y=np.broadcast_arrays(x,y)
    p=np.stack([x,y],axis=-1)
    return H(H.inv(p.reshape(-1,2),(0,1))).reshape(p.shape[:-1]+(3,))

def rear(y):
    u=np.abs(y)/790.
    return 449+118*u**2

def skin():
    from lc_panels import HOODF as H, PAINT
    h=7.0
    loop=resample(ccw(fillet(np.array([(3,h),(H.U-3,h),(H.U-3,H.V-h),(3,H.V-h)],float),16)),12)
    # Ease the side transition into the rear arc, retaining the
    # corner radius and the traced shoulder on both front wings.
    yz=H(np.c_[np.full(len(loop),H.U-3),loop[:,1]])
    y=np.abs(yz[:,1])
    pull=(yz[:,0]-rear(y))*smooth(H.U-195,H.U-25,loop[:,0])
    loop[:,0]-=pull
    loop[:,0]+=5*smooth(390,490,y)*smooth(126,25,loop[:,0])
    panel('Hood',H,[loop],PAINT,'Body',flip=1,mirror=False,hem=6,r=1.55,
          spacing=16,perforations=ports(H,0,5.6))

def contour(points,r):
    # Bilateral loops are defined in physical plan view.
    from lc_panels import HOODF as H
    p=np.array(points,float)
    if p[0,1]>0 and p[-1,1]>0:
        p=np.vstack([p,p[::-1]*np.array([1,-1])])
    return H.inv(resample(ccw(fillet(p,r,6)),12),(0,1))

def ports(H,drop,radius):
    ang=np.arange(20)*math.tau/20
    out=[]
    for s in (-1,1):
        q=np.c_[392+radius*np.cos(ang),250*s+radius*np.sin(ang)]
        u=H.inv(q,(0,1))
        if drop:
            for i in range(2):u=H.inv(q+drop*H.normal(u)[:,:2],(0,1))
        out.append(u)
    return out

def deck(x,y,drop=14):
    from lc_panels import HOODF as H
    uv=H.inv([(x,y)],(0,1))
    for i in range(3):
        n=H.normal(uv)[0]
        uv=H.inv([(x+drop*n[0],y+drop*n[1])],(0,1))
    return H(uv)[0]-H.normal(uv)[0]*drop

def pressing(wall,lining):
    from lc_panels import HOODF as H, PAINT
    with part('Hood inner panel','Hood','estimated',30,out=(0,0,1)):
        a=contour([(-679,145),(-646,335),(-576,510),(-523,692),(-472,761),
             (301,769),(517,766),(523,733),(474,559),(439,345),(420,155)],29)
        holes=[]
        for x0,x1 in [(-461,-126),(-17,319)]:
            holes.append(H.inv(fillet(np.array([(x0,-162),(x1,-179),
                         (x1,179),(x0,162)],float),54,7),(0,1)))
            for s in (-1,1):
                p=np.array([(x0,250),(x1,250),(x1,633),(x0+24,597)],float)
                holes.append(H.inv(fillet(p*[1,s],55,7),(0,1)))
        panel('inner',H,[a]+holes,PAINT,G,off=14,flip=-1,spacing=23,
              hem=13.6,r=3,mirror=False,step=12,perforations=ports(H,14,6.2))
        roof_mount(wall)
        cushion_socket(wall)
        seal_lands(wall)
    with part('Hood insulator','Hood','estimated',40,out=(0,0,-1)):
        edge=contour([(-556,80),(-554,248),(-503,473),(-430,663),
           (-269,682),(264,682),(358,626),(354,352),(318,96)],48)
        panel('pad',H,[edge],lining,G,off=31,flip=-1,spacing=26,
              hem=6,r=2.5,mirror=False,step=12)
        # Ten retainer positions on the 03/2005-on insulation pad.
        # Use the webs between the six openings for the clip locations.
        xy=np.array([(x,s*y) for s in (-1,1) for x,y in
                     [(-490,390),(-70,610),(-70,231),(242,216),(330,512)]])
        uv=H.inv(xy,(0,1))
        p=H(uv)
        up=H.normal(uv)
        for a,v in zip(p,up):
            turn('clip',a,-v,[(12,.1),(13,3),(15,3.8),(16,2.3),(31,2.3),
                 (31,9),(32,11),(33.5,10),(34.5,6),(35,.1)],BLACK,18)
        def bead(coords):
            uv=H.inv(np.asarray(coords,float),(0,1))
            tube('emboss',H(uv)-H.normal(uv)*30.3,1.5,lining,G,8,transport=True)
        for s in (-1,1):
            bead([(-412,s*591),(-409,s*530),(-417,s*342),(-452,s*135)])
            bead([(313,s*571),(306,s*452),(288,s*369),(292,s*251)])
        bead([(286,-83),(158,-83),(124,-64),(124,86),(146,112),
              (205,112),(216,86),(216,42),(283,39)])

# Approximate anchor positions. Fixed and moving ball centres are shared
# by both pieces of each support. The open span is checked against two
# independent replacement catalogs, not a dimensioned Toyota drawing.
BODY_BALL=np.array([425.,732.,1130.])
HOOD_BALL=np.array([130.,732.,1180.])

def shoulder(rows):
    """Form the shallow step around the measured rear hinge nut."""
    out=[]
    for a,b in zip(rows,rows[1:]):
        out.append(a)
        for x in (533,538,546,551,557,570,582,589):
            if a[0][0]<x<b[0][0]:
                t=(x-a[0][0])/(b[0][0]-a[0][0])
                out.append((np.array(a)*(1-t)+np.array(b)*t).tolist())
    out.append(rows[-1])
    from lc_points import SIDE
    zh=SIDE['b'][2]
    for row in out:
        x=row[-1][0]
        if x<530:continue
        d=float(smooth(536,551,x)*(1-smooth(579,599,x)))
        top=row[-3][2];fall=(top-zh)*d
        for i in range(len(row)-4,len(row)):
            px,py,pz=row[i]
            row[i]=(px,py+(6*d if i>=len(row)-2 else 0),pz-fall)
    return out

def body_pads(wall,p):
    # The rear nut is the b/B datum, not the nearby M6 fender nut C.
    for a in (p,(495.,776.,1179.1)):
        lathe_v('weld collar',a,[(4.1,-6),(7.7,-6),(8.4,-4.7),(8.4,.2),(4.1,.2)],wall,G,18,True)
    turn('mount pad',BODY_BALL,Y,[(15.5,4.25),(15.5,9.7),(21.8,9.7),(21.8,4.25)],wall,20,True)

def hinge(wall,p):
    zh=p[2]
    pivot=np.array(HPIV)+Y*778
    # Crimped pivot and dropped rear mounting pad. The pin is fixed,
    # the bush turns with the leaf, and the pressed offset clears the
    # end of the plenum when the hood is raised.
    with part('Hood hinge','Hood','estimated',24,out=(0,0,1)):
        zf=1179.1
        loft('foot',[[(x,y+v,z+t) for v,t in
                [(-11,.5),(-11,3.5),(-7,4.5),(7,4.5),(11,3.5),(11,.5)]]
              for x,y,z in [(484,776,zf),(504,776,zf),(519,771,1180.3),
                (530,771,1181.3),(540,775,1180.5),(553,790,zh),
                (569,795,zh),(576,795,zh)]],wall,G,mirror=True)
        for a in (np.array([495,776,zf]),np.array(p)):
            lathe_v('pad',a,[(4.3,.08),(10,.08),(10,.6),(4.3,.6)],BRASS,G,20,True)
            lathe_v('washer',a,[(4.15,4.4),(9,4.4),(9,5.45),(4.15,5.45)],SATIN,G,18,True)
            bolt(a+Z*5.4,8,'z',1,G,BOLT,mirror=True)
        loft('standing rib',[[(x,y+t,z+v) for t,v in
            [(-2.5,-5),(-2.5,5),(1.4,5),(2.6,3),(2.6,-4)]]
            for x,y,z in [(548,786,1177),(565,785,1172),(578,785,1179),
             (584,785,1191),(598,785,1207)]],wall,G,mirror=True)
        turn('fixed eye',pivot,Y,[(4.6,3.4),(4.6,8.3),(8.4,8.3),(8.4,3.4)],wall,20,True)
        turn('pin',pivot,Y,[(-7,.1),(-7,6.6),(-4.9,6.6),(-4.9,3.5),
             (8.6,3.5),(8.6,5.9),(10,5.9),(10,.1)],STEEL,18,True)
    with part('Hood hinge leaf','Hood','estimated',32,out=(0,0,-1)):
        # A rib runs up the inboard edge of the moving channel.
        loft('arm',[[(x,y+t,z+v) for t,v in
                [(-2.3,-4.9),(-2.3,5),(1,5),(2.4,3),(2.4,-4.9)]]
                for x,y,z in [(591,778,1207),(577,778,1209),(551,778,1213),
               (537,769,1215),(517,756,1214),(488,746,1216)]],
             wall,G,mirror=True)
        turn('moving eye',pivot,Y,[(-4.4,3.8),(-4.4,8.8),(4.2,8.8),(4.2,3.8)],wall,24,True)
        def plane(x,y):
            return 1221.6+.079*(x-449)-.16*(y-743)
        loft('flange',[[(x,y,plane(x,y)+t) for y,t in [(728,-3),(728,0),
               (757,0),(757,-3),(754,-3),(754,-6),(750,-6),(750,-3)]]
             for x in (414,434,490,514)],wall,G,mirror=True)
        for x in (429,493):
            a=np.array([x,741,plane(x,741)-3])
            lathe_v('washer',a,[(4.1,0),(10,0),(10,-1.5),(4.1,-1.5)],SATIN,G,20,True)
            bolt(a-Z*1.5,8,'z',-1,G,BOLT,mirror=True)

def roof_mount(wall):
    # Pressed reinforcement on the inner hood for each upper stud.
    for side in (-1,1):
        a=HOOD_BALL*np.array([1,side,1])
        turn('threaded land',a,Y*side,[(15.5,4.3),(15.5,9.7),(20.2,9.7),(20.2,4.3)],wall,22)
        for sign in (-1,1):
            loft('rib',[[(a[0]+sign*u,a[1]+side*v,z) for u,v in
                [(6,16),(10,16),(11,21),(11,28),(7,28),(7,20),(6,20)]]
                for z in (1176,1187,1194)],wall,G)
        box('foot',(110,754*side-7,1190.5),(150,754*side+7,1193.7),wall,G,1.2)

def support():
    a,b=BODY_BALL,HOOD_BALL
    w=(b-a)/np.linalg.norm(b-a)
    def ball(q,d):
        turn('socket',q,d,[(-7,.14),(-7,4),(-5,6),(0,8),(7,7.7),
             (12,5),(15,5),(15,.2)],BLACK,20,True)
        turn('neck',q,Y,[(-6,.2),(-6,6.9),(-3,7.5),(4,7.5),(6,6),
             (6,3.25),(11,3.25),(11,.2)],DARK,20,True)
        turn('mounting bolt',q,Y,[(10,3.2),(10,6.9),(14.5,6.9),(14.5,3.2)],STEEL,6,True)
        turn('seat',q,Y,[(14.4,3.2),(14.4,9.4),(15.6,9.4),(15.6,3.2)],STEEL,20,True)
        turn('thread',q,Y,[(14,.2),(14,4),(25,4),(27,3.3),(27,.2)],STEEL,16,True)
    # The viewer translates the rigid rod inside the cylinder.
    # The complete support, including both ends, is a service assembly.
    for n,q,d in [('Hood support',b,-w),('Hood support rod',a,w)]:
        with part(n,'Hood','estimated',47,out=(0,-1,0),strut=[a.tolist(),b.tolist()]):
            ball(q,d)
            if n=='Hood support':
                turn('cylinder',q,d,[(13,.2),(13,5),(17,8.5),(22,9.7),
                     (235,9.7),(239,9),(240,7.5),(240,5),(25,5),(25,.2)],BLACK,20,True)
                for t in (24,232):
                    turn('crimp',q,d,[(t,9.5),(t,10.1),(t+2,10.1),(t+2,9.5)],DARK,20,True)
                turn('seal',q,d,[(237,4.25),(237,6),(242,6),(242,4.25)],RUBBER,22,True)
            else:
                turn('rod',q,d,[(12,.1),(12,4),(219,4),(219,.1)],SATIN,18,True)

# WSF runs across the car in u. Use its metric v from the bottom glass
# edge, so that the rubber meets the curvature right out to either tip.
def glass(y,gap=0.,height=0.):
    from lc_panels import WSF as WS
    y,gap,height=np.broadcast_arrays(y,gap,height)
    v=44.+gap.ravel()
    # WSF.g rows follow v, columns follow u. Recover the lateral value
    # by interpolation along a representative lower-glass section.
    u=np.interp(y.ravel(),WS.g[8,:,1],WS.uu)
    uv=np.c_[u,v]
    for _ in range(2):
        uv[:,0]+=y.ravel()-WS(uv)[:,1]
    p=WS(uv)+(height.ravel()[:,None]-3)*WS.normal(uv)
    return p.reshape(y.shape+(3,))

def tray(u,y):
    # The two louver halves sit below the rubber at the rear of the hood
    # and fade into the glass. Width is measured in local plan view.
    u,y=np.broadcast_arrays(u,y)
    s=u/76.
    x=rear(y)-16.
    a=surface(x,y)
    b=glass(y,-3,2.2)
    z0=a[...,2]-20+5*smooth(520,720,np.abs(y))
    z=z0+(b[...,2]-z0)*s+3.7*np.sin(s*math.pi)
    return np.stack([x+s*(b[...,0]-x),y,z],axis=-1)

WIP_Y=(624.,22.)
def station(y):
    return 56. if y>300 else 46.

def cowl():
    from lc_lib import triangulate
    move='Hood to cowl top seal'
    with part('Cowl top ventilator louver','Front body','estimated',32,out=(0,0,1),move=move):
        for y0,y1 in ((-746.,-42.),(-41.,746.)):
            rim=fillet(np.array([(0,y0),(76,y0),(76,y1),(0,y1)],float),6,5)
            edge=resample(ccw(rim),10)
            holes=[]
            for y in WIP_Y:
                if y0<y<y1:
                    a=np.arange(28)*math.tau/28
                    holes.append(np.c_[station(y)+16*np.cos(a),y+15*np.sin(a)])
            for y in np.arange(y0+17,y1-13,14.):
                if abs(y-22)<42 or abs(y-624)<46:continue
                if -510<y<-313 or 225<y<400:continue
                q=np.array([(15,y-3.8),(60,y-3.8),(60,y+3.8),(15,y+3.8)])
                q[:,1]+=(q[:,0]-37)*.105
                holes.append(fillet(q,2.6,3))
            points,faces=triangulate([edge]+holes,15)
            p=tray(points[:,0],points[:,1])
            count=len(p)
            # Close only the boundary loops. The vents remain open.
            exposed={}
            for f in faces:
                for i,j in zip(f,f[1:]+f[:1]):
                    if (j,i) in exposed:del exposed[j,i]
                    else:exposed[i,j]=1
            fs=list(faces)+[tuple(i+count for i in f[::-1]) for f in faces]
            fs+=[(j,i,i+count,j+count) for i,j in exposed]
            mesh('louver',np.vstack([p,p-Z*2.3]),fs,BLACK,G,42,False,True)
            # Fine raised ribs stiffen the narrow sections across the
            # screen. The front flange recedes under the weather strip.
            y=np.linspace(y0+6,y1-6,54)
            for u in (7,73):
                tube('rib',tray(u,y)+.32*Z,1.35,DARK,G,8)
            loft('return',np.stack([tray(u,y)-dz*Z for u,dz in
               [(0,1.5),(0,9.5),(2.4,9.5),(2.4,1.5)]],axis=1),BLACK,G)
    with part('Hood to cowl top seal','Front body','estimated',36,out=(0,0,1),
              move='Front wiper, driver; Front wiper, passenger'):
        y=np.linspace(-730,730,113)
        base=tray(3.,y)
        height=surface(rear(y)-11,y)[:,2]-base[:,2]-2.5
        def section(a,b):
            return base+a*X+np.c_[np.zeros((len(y),2)),height*b]
        loft('seal',np.stack([section(u,d) for u,d in
             [(-4,0),(-4,.17),(-1,.24),(-3,.54),(-3,.88),(-1,.99),
              (2,1),(5,.87),(6,.73),(4,.72),(3,.82),(0,.85),(-.4,.56),
              (2,.3),(4,.17),(4,0)]],axis=1),RUBBER,G,sharp=38)
        for p in tray(3,np.linspace(-700,700,10)):
            lathe_v('clip',p,[(.1,-4),(2.9,-4),(2.9,1),(4.6,1),(4.6,3),(.1,3)],BLACK,G,12)

def plenum(mark,wall):
    from lc_lib import triangulate
    # Keep DI-3 datum D at the vehicle centre line. The RH service
    # opening admits the short motor crank through the return sheet.
    datum,_,z0=mark
    # D is on the visible return, forward of the vertical inner wall.
    # The wall carries the cowl loom at 552 and the motor sits behind it.
    x0=datum+104.
    def crest(y):return z0-10*(y/770.)**2
    yy=np.linspace(-770.,770.,57)
    front=np.array([[(552.,y,1186.),(552.,y,1200.-8*(y/770.)**2),
                     (x0,y,crest(y))] for y in yy])
    loft('wall',front,wall,G,closed=False,caps=False)
    rim=np.vstack([np.c_[np.full(len(yy),612.),yy],
                   np.c_[np.full(len(yy),x0),yy[::-1]]])
    opening=fillet(np.array([(585,-437),(610,-437),(610,-397),(585,-397)],float),7,5)
    p,faces=triangulate([rim,opening],22)
    def project(p):
        x,y=p.T
        return np.c_[x,y,crest(y)+(1192.-crest(y))*((x-x0)/(612.-x0))]
    mesh('return',project(p),faces,wall,G,42)
    tube('rolled opening',project(np.vstack([opening,opening[0]])),1.1,wall,G,8)
    # Pressed return under the wiper bridge. Leave room for the wire
    # carrier, clips and the moving link above it. Fade back at the ends.
    def flange(y):
        u=smooth(128.,345.,abs(y))
        edge=datum-18.+u*(x0-datum+13.)
        top=crest(y)
        return [(x0,y,top),(edge+9,y,top),(edge+3,y,top-1.),
                (edge,y,top-4.),(edge,y,top-10.),(edge+2,y,top-10.),
                (edge+2,y,top-4.8),(edge+4,y,top-2.8),(edge+9,y,top-2.),
                (x0,y,top-2.)]
    loft('cowl forward flange',[flange(y) for y in np.linspace(-345.,345.,65)],wall,G,sharp=27)
    lathe_v('mark',(datum,0,z0+.5),[(.1,0),(5,0),(5,1),(.1,1)],DARK,G,12)
    # Spot welded pedestals below the two spindle housings. The drive
    # links pass between them, below the fastening ears.
    for i,y in enumerate(WIP_Y):
        x=tray(station(y),y)[0]
        z=1239. if i==0 else 1269.
        for dx,dy in ((0,22),(0,-22),(-22,0)):
            a=x+dx
            b=y+dy
            lathe_v('stand',(a,b,z-5.05),[(3.25,-3.8),(8,-3.8),(8,0),(3.25,0)],wall,G,18)
            start=a if i==0 else a+6
            end=x0+4 if i==0 else x0-.3
            c=crest(b)-(1192.-crest(b))*(-4)/(612.-x0) if i==0 else crest(b)-3
            bypass=0 if i==0 or dy else -32
            seq=[(a,b-4,z-7.)]
            if bypass:seq.append((a,b+bypass,z-7.5))
            seq.extend([(end+(start-end)*.67,b+bypass,z-8),(end,b+bypass,z-9),
                 (end,b+bypass,c)])
            tube('rib',seq,3.2,wall,G,10,False,squash=(1,.4),transport=True)

def link(arm):
    # LH tower beside the pillar, RH tower just to the left of centre.
    # The motor is the original four-bolt unit on the dash panel.
    ends=[]
    for i,y in enumerate(WIP_Y):
        p=tray(station(y),y)
        z=1239. if i==0 else 1269.
        x,_,h=p
        level=1228. if i==0 else 1249.
        lathe_v('pivot',(x,y,z),[(.1,level-z-2),(6,level-z-2),(6,-7),(10,-5),
                (11,4),(10,h-z-6),(8,h-z-5),(8,h-z+6),(5,h-z+7),
                (5,h-z+23),(.1,h-z+23)],arm,G,24)
        lathe_v('grommet',p,[(7.9,-5),(18,-5),(18,-4),(13.3,-3),
                (13.3,1.7),(17,2),(17,3),(12,5),(8,5)],BLACK,G,24)
        for dx,dy in ((0,22),(0,-22),(-22,0)):
            tube('web',[(x,y,z),(x+dx,y+dy,z)],7,arm,G,12,squash=(1,.40))
            lathe_v('ear',(x+dx,y+dy,z),[(3,-5),(8,-5),(8,3),(3,3)],ALLOY,G,16)
            bolt((x+dx,y+dy,z+3),6,'z',1,G,BOLT)
        tube('crank',[(x,y,level),(x+17,y+3,level),(x+41,y+10,level)],8,
             arm,G,10,squash=(1,.32))
        ends.append(np.array([x+41,y+10,level]))
    a,b=ends
    joint=np.array([576.,-418.,1203.])
    drive=np.array([614.,-416.,1228.])
    for p in (a,b,joint,drive):
        lathe_v('ball joint',p,[(.1,-6),(7,-6),(9,-4),(9,4),(6,6),(.1,6)],BLACK,G,15)
    pipe('tie rod',[a,(602,584,1234),(570,306,1248),b],4.8,arm,G,12,False,23)
    pipe('crank arm',[joint,(610,-418,1202),drive],5.1,STEEL,G,10,False,9)
    pipe('drag link',[drive,(587,-301,1244),(561,-141,1244),b],4.9,arm,G,12,False,20)

def blades():
    for i,name in enumerate(('driver','passenger')):
        with part('Front wiper, '+name,'Wipers','estimated',46,out=(0,0,1)):
            root=tray(station(WIP_Y[i]),WIP_Y[i])
            turn('socket',root,Z,[(5,5.1),(5,12.4),(10,12.4),(14,10.4),(14,5.1)],BLACK,22)
            turn('nut',root,Z,[(14,5),(14,9.4),(15,9.4),(15,8),(21.5,8),(21.5,5)],STEEL,6)
            turn('cap',root,Z,[(13,10.1),(13,11.3),(20,11.3),(23,10),(25,7),(25,.1),
                 (23,.1),(23,8.8),(20,10.1)],BLACK,24)
            # These are nominal blade lengths measured along the glass.
            # Park A and B are the two blade tips indicated
            # on RM0010U RM0000019ZZ000X step 6, from the glass edge.
            length=(600.,550.)[i]
            start=(-85.,-698.)[i]
            t=np.linspace(0.,1.,53)
            gaps=(22+24*t if i==0 else 40-14*t)
            def track(span,height):
                return glass(start+span*t,gaps,height)
            span=length
            for _ in range(3):
                line=track(span,.045)
                span*=length/np.linalg.norm(np.diff(line,axis=0),axis=1).sum()
            rootpoint=track(span,.045)
            up=track(span,1.045)-rootpoint
            width=np.cross(up,np.gradient(rootpoint,axis=0))
            width/=np.linalg.norm(width,axis=1)[:,None]
            profile=[(-.55,0),(.55,0),(.8,3),(3,4),(3.4,6),
                     (-3.4,6),(-3,4),(-.8,3)]
            loft('rubber',np.stack([rootpoint+up*z+width*w for w,z in profile],axis=1),RUBBER,G)
            for sign in (-1,1):
                tube('backing strip',rootpoint+up*6.3+width*(2.9*sign),1.05,STEEL,G,7)
            for lo,hi in [(1,13),(13,25),(27,39),(39,51),(7,19),(33,45),(13,39)]:
                p=(10 if hi-lo>12 else 8 if lo in (7,33) else 6)
                q=np.arange(lo,hi+1)
                lift=p+np.sin(np.linspace(0,math.pi,len(q)))*(5 if hi-lo>12 else 3.2)
                C=rootpoint[q]+up[q]*lift[:,None]
                loft('bridge',np.stack([C+width[q]*w+up[q]*z for w,z in
                     [(-4.2,-1.4),(4.2,-1.4),(4.2,1.4),(-4.2,1.4)]],axis=1),BLACK,G)
            finger=rootpoint[26]+up[26]*17
            tube('adapter',[finger+[0,-18,0],finger+[0,18,0]],5.2,DARK,G,14)
            p=root+Z*11
            q=p+np.array([-8. if i==0 else 12.,-86.,24. if i==0 else 12.])
            tube('arm heel',[p,q],8,BLACK,G,10,squash=(1,.62))
            P=track(span,24)
            path=np.vstack([q,(q+P[46])*.5+Z*8,P[46],P[38],P[29],finger])
            tube('channel',path,7,BLACK,G,10,squash=(1,.49),transport=True)
            pipe('hook',[finger,finger+[0,-7,0],finger+[1,-11,-3],finger+[3,-9,-4]],2,STEEL,G,8,False,4)
            tube('pin',[q+[0,0,-6],q+[0,0,6]],3.3,STEEL,G,14)

def tie(wall,rh):
    xh,_,zh=rh
    # Forward step in the lower radiator support. BRM080E DI-3 sets
    # the M6 landing on centre. The return profile is estimated around
    # the lower condenser bank, behind the ambient-temperature lead.
    rows=[(-662,29,zh,1),(-662,112,zh+2,1),(-662,284,zh+2,1),
          (-666,325,zh,.55),(-667,337,zh,.5),(-667,381,zh,.5),
          (-667,390,zh,.6),(-661,400,zh,1),(-634,410,zh+4,1),
          (-630,418,zh+9,1),(-630,431,705,1),(-630,438,707,1)]
    def cross(x,y,z,s):
        return [(x+s*d,y,z+k) for d,k in ((0,-13),(4,-13),(6,-10),
            (6,-7),(3,-5),(3,5),(6,7),(6,10),(4,13),(0,13))]
    for side in (-1,1):
        loft('return',[cross(x,y*side,z,s) for x,y,z,s in rows],wall,G,sharp=25)
    # Form the captive eye as a true through-hole at H.
    rim=np.array([(-29,-13),(29,-13),(29,13),(-29,13)],float)
    a=np.arange(24)*math.tau/24
    punched('front pad',rh,2.5,rim,np.c_[3.3*np.cos(a),3.3*np.sin(a)],wall)
    turn('captive seat',rh,X,[(2.5,3.2),(2.5,7),(6,6),(6,3.2)],STEEL,8)
def punched(label,p,thick,rim,opening,mat):
    from lc_lib import triangulate
    pt,fs=triangulate([rim,opening],9)
    # Connect both faces around the inner and outer edges.
    n=len(pt)
    v=np.vstack([np.c_[np.full(n,d),pt]+np.array(p) for d in (0,thick)])
    f=list(fs)+[tuple(i+n for i in t[::-1]) for t in fs]
    for loop in (rim,opening):
        r=[np.argmin(np.linalg.norm(pt-u,axis=1)) for u in loop]
        f.extend((a,b,b+n,a+n) for a,b in zip(r,r[1:]+r[:1]))
    mesh(label,v,f,mat,G,sharp=28,recalc=True)


def lock_brace(rh):
    # The two upper bolts and lower nut belong to the receiver.
    # The thin support terminates in its own separate M6 mounting eye.
    with part('Hood lock support','Front body','estimated',30,out=(-1,0,0)):
        xh,_,zh=rh
        def profile(a,w,d,z):
            return [(a+x,y,z) for x,y in ((0,-w),(2,-w),(2,-w+2),(d+2,-w+6),
                    (d+2,w-6),(2,w-2),(2,w),(0,w),(0,w-3),(d,w-7),(d,-w+7),(0,-w+3))]
        loft('channel',[profile(x,w,d,z) for x,w,d,z in [
             (-665,16,.75,zh+11),(-665,16,.75,zh+14),(-665,19,4.6,zh+24),
             (-665,18,5,750),(-665,15,5,785),(-665,16,5,860),(-665,19,5,931),
             (-665,20,4,947),(-665,21,1,951)]],BLACK,G,sharp=29)
        a=np.arange(24)*math.tau/24
        punched('eye',(xh-2,0,zh),2,
                np.array([(-12,-10),(12,-10),(16,-6),(16,12),(-16,12),(-16,-6)],float),
                np.c_[3.3*np.cos(a),3.3*np.sin(a)],BLACK)
        # Flared pressed head and relieved triangular gusset, 53209-60091.
        rim=np.array([(-20,-35),(20,-35),(22,-27),(29,11),(31,32),
                     (-25,32),(-24,-1)],float)
        punched('web',(-665,0,985),2,rim,fillet(np.array([
                (-10,-13),(11,-13),(15,13),(-10,13)],float),4,5),BLACK)
        for y in (-1,1):
            tube('swage',[(-663,16*y,945),(-661,16*y,961),(-661,19*y,983),
                 (-661,22*y,997),(-663,25*y,1013)],2.1,BLACK,G,9)
        loft('upper mounting ear',[[(x,y,z) for y,z in [(-40,1045),(-52,1052),
             (-51,1062),(-43,1065),(43,1065),(51,1062),(52,1052),
             (40,1045),(25,1015),(-24,1015)]] for x in (-665,-662)],BLACK,G,sharp=22)
        bolt((xh-2,0,zh),6,'x',-1,G,BOLT)
        turn('thread',(xh,0,zh),X,[(-2,.1),(-2,2.95),(6.2,2.95),(6.5,.1)],STEEL,14)

def return_lip(wall):
    # Continue the fender hem to the upper apron rail. The flange and
    # stop locations are estimates from the installed LHD engine bay.
    from lc_body import FRW
    from lc_bay import nutz,nuty
    uv=np.c_[np.linspace(FRW.uk[6]+2,FRW.U,240),np.full(240,FRW.V-2.1)]
    edge=FRW(uv)-FRW.normal(uv)*13.2
    def section(x):
        y=np.interp(x,edge[:,0],edge[:,1])
        z=np.interp(x,edge[:,0],edge[:,2])
        h=nutz(x)-1.9
        u=nuty(x)+10.
        return [(x,w,a) for w,a in [(y-.4,z),(y,z+.25),(y+1,z),
                (u+1.3,h+5),(u,h+1.3),(u-4,h),(u-4,h+1.2),(u-1.3,h+2.3),(u-.2,h+5)]]
    loft('Front fender return',[section(x) for x in np.linspace(-512,449,81)],
         wall,'Body',mirror=True,sharp=26)
    with part('Fender to hood bumper','Front body','estimated',36,out=(0,-1,0)):
        # Register the top of the rubber stop under the closed hood.
        # The wedge wraps over the turned edge. Preserve its two open
        # reliefs and stepped face as seen from the engine compartment.
        def section(x):
            h=nutz(x)-3.7
            return [(x,y,h+z) for y,z in [
                (792.3,20),(791.5,29),(790,36.6),(781,38),(777,35),
                (773,36),(770,35),(768,30),(764,26),(760,25),
                (760,23),(764,22),(770,21),(776,15),(779,5),
                (791.6,4),(792.2,9),(792.2,14),(783,14),
                (781,12),(786,11),(786,8),(782,8),(780,15),(776,21),
                (771,24),(768,24),(772,28),(777,30),(782,27),(780,23),
                (783,20)]]
        loft('buffer',[section(x) for x in (-167,-136)],RUBBER,G,sharp=33,mirror=True)
        for x in (-162,-156,-150,-144):
            h=nutz(x)-3.7
            tube('tread',[(x,765,h+27),(x,767,h+29),(x,769,h+33)],
                 .8,RUBBER,G,7,True)
        turn('lug',(-151,791,nutz(-151)+14.8),Y,
             [(-4,.1),(-4,5),(0,6),(1.8,5),(2,2.6),(2.6,.1)],RUBBER,15,True)

CUSHION=(-554.,690.,1056.45)

def cushion_socket(wall):
    # A dished and ribbed return carries each adjustable front cushion.
    for side in (-1,1):
        a=np.array(CUSHION)*[1,side,1]
        lathe_v('socket',a,[(15.1,20),(18,20),(20,21),(22,26),
            (24,38),(26,43),(25,45),(23,40),(20,27),(18,23),(15.1,23),(15.1,20)],wall,G,28)
        loft('corner mount',[[(x,side*y,z+k) for y,k in [
             (670,1),(673,-2),(700,-2),(703,1),(703,4),(701,4),
             (701,1),(699,0),(675,0),(672,2),(672,4),(670,4)]]
             for x,z in [(-538,1086),(-534,1092),(-524,1103),
                         (-515,1111),(-506,1117)]],wall,G,sharp=23)

def cushions():
    with part('Hood cushion','Hood','estimated',30,out=(0,0,-1)):
        a=CUSHION
        # Ribbed adjustment thread and flat rubber landing. No torque.
        lathe_v('stop',a,[(.1,.7),(11,.7),(14,1.4),(15,3),
            (15,12),(14.5,14),(13.7,15),(13.7,29),(12.7,30),
            (9,30),(8,28),(8,23),(3,21),(.1,20)],RUBBER,G,30,True)
        t=np.linspace(0,8*math.pi,129)
        tube('rib',np.c_[14.3*np.cos(t),14.3*np.sin(t),15+13*t/t[-1]]+a,
             1.1,RUBBER,G,8,True,transport=True)

def strip_line(y,outer):
    from lc_body import _hl
    a=np.abs(y)
    if outer:
        x=_hl(a)+18+7*smooth(387,478,a)
        foot=np.interp(a,[0,343,410,437,471,518,609,687,729,743],
                      [1091,1090,1087.7,1086,1076,1064.8,1063.6,1064,1065,1066])
        return x,surface(x,y)[:,2]-6.8,foot
    x=-617+90*(a/650)**2+5*smooth(430,555,a)
    pad=1077-26*(a/640)**2
    foot=pad+1.3+smooth(420,457,a)*(1066-14*(a-455)/350-pad)
    # Relief on the passenger side above the compressor discharge union.
    foot+=47*smooth(301,347,-y)*smooth(433,388,-y)
    return x,foot+18,foot

def seal_lands(wall):
    # Folded front edge and transverse inner reinforcement. The two
    # weatherstrips sit on different lands. See 530604F and the
    # underside photo in IH8MUD 1359792, attachment 3889091.
    y=np.linspace(-752,752,137)
    x,h,_=strip_line(y,True)
    # Roll the hem into the upper edge then return to the inner skin.
    a=np.abs(y)
    rear_edge=np.interp(a,[0,145,335,510,692,752],[-676,-676,-643,-573,-519,-481])
    def point(dx,d):
        return np.c_[x+dx,y,surface(x+dx,y)[:,2]-d]
    p=[point(-9,.9),point(-8,2.8),point(-7,5.4),point(7,6.1)]
    for u in (.32,.55,.74,.91,1.):
        p.append(point((rear_edge-x)*u,6+8*u))
    loft('hem return',np.stack(p,axis=1),wall,G,closed=False,caps=False,sharp=22)
    y=np.linspace(-619,619,133)
    x,h,_=strip_line(y,False)
    front=x-12+5*(1-smooth(54,108,np.abs(y)))
    back=x+27
    def at(m,z):return np.c_[m,y,z]
    def upper(m):return at(m,surface(m,y)[:,2]-14.6)
    rows=[upper(front-3),upper(front),at(x-7,h+6),at(x-6,h+2),
          at(x-3,h),at(x+9,h),at(x+13,h+2),at(back,np.minimum(h+17,surface(back,y)[:,2]-20)),
          upper(back+6),upper(back+10)]
    loft('tie channel',np.stack(rows,axis=1),wall,G,closed=False,caps=False,sharp=28)
def front_seals():
    for outer,label,width,count in [(True,'Headlamp cover to hood seal',725,14),
                                    (False,'Hood to radiator support seal',610,11)]:
        with part(label,'Hood','estimated',31,out=(0,0,-1)):
            y=np.linspace(-width,width,141)
            x,h,b=strip_line(y,outer)
            sections=[]
            for d,u in [(-4,.03),(5,.03),(5,.17),(1,.2),(.8,.38),
                    (-.6,.69),(-.5,.87),(2,.95),(4,.95),(4,1),
                    (1.8,1),(-2,.91),(-2.5,.73),(-1,.35),(-1,.2),(-4,.16)]:
                top=h+.45*d if outer else h
                sections.append(np.c_[x+d,y,top+(b-top)*u])
            loft('weatherstrip',np.stack(sections,axis=1),RUBBER,G,sharp=32)
            y=np.linspace(-width+16,width-16,count)
            x,h,b=strip_line(y,outer)
            for a,u,z in zip(x,y,h):
                lathe_v('clip',(a,u,z),[(.1,-4.2),(3.5,-4.2),(4.3,-3.2),
                    (4.3,-2.6),(1.8,-2.5),(1.8,1.5),(2.5,1.9),
                    (1.5,3.5),(.1,3.5)],BLACK,G,14)
