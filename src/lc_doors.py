"""2006 US door details.
RM0010U RM0000018PD000X / RM0000018PH000X identify the separate service
cover, control cables, front tweeter, lower speakers and trim. EM0011U
BodyL-G / InpaneL-G give the door wire junctions. Shapes, fastener sites,
cable runs and the flexible section at the hinge are visual estimates.
"""
import math
import numpy as np
from lc_lib import box,fillet,loft,mesh,tube,lathe,part,pipe,curve,prism,smooth
from lc_mat import mat, BLACK,DASH,STEEL,SATIN,RUBBER,RED,LEATHER,CHROME
import lc_door_looms as loom
G='Cabin'
LINING=mat('Door card finish',(174,154,130),0,.7)
EDGE=mat('Door surround',(112,96,84),.02,.51)
SHADE=mat('Door lining',(104,84,68),0,.8)
PAPER=mat('Loudspeaker cone',(59,59,58),0,.9)
GRILL=mat('Perforated trim',(141,123,103),0,.8)
WEAVE=mat('Tweeter shadow',(104,84,68),0,.8)
MESH=mat('Grille shadow',(69,58,51),0,.83)
MEMBRANE=mat('Water shield',(152,153,142),0,.33,0,0,1.35,None,.56)
LENS=mat('Door lens',(233,218,179),.10,.4)
TRIM=mat('Door accents',(184,162,134),0,.54)
RING=mat('Lock witness',(209,51,27),0,.35)

def speaker(cx,yy,z,r,grille,tweet=False):
    # Acoustic grille stays on the trim when exposing the door speaker.
    if grille:
        n=40 if not tweet else 24
        def sample(u,v,d):
            k=math.hypot(u,v)
            return (cx+u*r*(1 if tweet else 1.20+.13*u),yy-d+(.08*v*r if tweet else 0),z+v*r*(1 if tweet else 1-.27*u))
        loop=lambda rad,d: [sample(math.cos(a)*rad,math.sin(a)*rad,d) for a in np.linspace(0,math.tau,n,endpoint=False)]
        loft('speaker bezel',[loop(1.02,0),loop(1.02,7),loop(.99,10),loop(.964,10),loop(.953,8)],EDGE if tweet else TRIM,G,mirror=True,sharp=50)
        loft('speaker fabric',[loop(.948,8),loop(.94,9),loop(.91,10)],BLACK if tweet else GRILL,G,mirror=True)
        vs=[]; fs=[]
        # Recesses in the acoustic cloth. One small face each, no mesh cylinders.
        for j in range(-26,27):
            for i in range(-25,26):
                u=(i+.5*(j%2))*(.070 if not tweet else .115)
                v=j*(.060 if not tweet else .098)
                if u*u+v*v>.875**2:continue
                ri=.021 if not tweet else .034
                k=len(vs)
                vs.extend([sample(u+ri*du,v+ri*dv,10.38) for du,dv in ((-1,-.45),(0,-1),(1,-.45),(1,.45),(0,1),(-1,.45))])
                fs.append(tuple(range(k,k+6)))
        mesh('perforations',vs,fs,MESH if not tweet else WEAVE,G,0,True)
        return
    c=(cx,yy,z)
    def revolve(n,shape,m):
        lathe(n,[(r*a,r*b) for a,b in shape],m,c,G,32,True)
    revolve('chassis',[(.38,.42),(.51,.30),(.75,.14),(.98,.03),(1,-.025),(.89,-.045),(.76,.01)],STEEL)
    revolve('magnet',[(.01,.61),(.38,.61),(.40,.59),(.40,.35),(.01,.35)],BLACK)
    revolve('cone',[(0,.18),(.18,.19),(.25,.26),(.30,.27),(.76,.02),(.81,-.01)],PAPER)
    revolve('surround',[(.79,0),(.815,-.045),(.845,-.066),(.88,-.069),(.91,-.025),(.96,-.02)],RUBBER)
    if not tweet:
        # The molded flange bears on a pressed mounting land and seals
        # the opening around the cone. The magnet is inside the door.
        depth=(829.6 if cx>1200 else 824.8)-yy
        lathe('basket adapter',[(r*.93,1.1),(r+2,1.1),(r+2,depth-1.2),(r*.93,depth-1.2)],
              BLACK,c,G,32,True)
        lathe('foam ring',[(r*.952,depth-1.2),(r+1,depth-1.2),(r+1,depth-.1),(r*.952,depth-.1)],
              RUBBER,c,G,32,True)
        for a in np.linspace(math.pi/2,math.pi*2.5,3,endpoint=False):
            x=cx+.957*r*math.cos(a); h=z+.957*r*math.sin(a)
            lathe('screw',[(.1,-6),(4,-6),(5,-5),(5,-1),(.1,0)],SATIN,(x,yy,h),G,12,True)
            for k in (0,1):
                u=1 if k else 0
                box('drive',(x-.6-u*2,yy-6.5,h-2.6+u*2),(x+.6+u*2,yy-6,h+2.6-u*2),BLACK,G,0,True)
    if tweet:
        loom.device('Ftweeter')
    else:
        loom.device('Fspeaker' if cx<1200 else 'Rspeaker')

def sail(hx,Y):
    # Lower frame-bracket garnish carries the dark, tapered fabric.
    # The round speaker and its bracket stay on the door.
    if hx>1200:return
    with part('Front door frame bracket garnish, lower','Front door','estimated',30,'retainers','',(0,-1,0)):
        v=fillet(np.array([(734,1159),(755,1201),(773,1233),(796,1248),
                (820,1265),(827,1264),(830,1245),(838,1206),
                (847.8,1161),(803,1156.9),(756,1157.5)],float),4,5)
        center=(798,1222)
        def contour(loop,f,y):
            return [(center[0]+(x-center[0])*f,y,center[1]+(z-center[1])*f)for x,z in loop]
        shroud=loft('mirror sail',[contour(v,k,d) for k,d in
                ((.981,753),(.996,756),(1,757),(.998,751),(.989,747),(.961,745.3),(.93,744.8))],
                BLACK,G,mirror=True)
        loom.open_pair(shroud,(800,753,1220),(24.1,24.1),13)
        loom.open_pair(shroud,(787,758,1186),(6.2,6.2),6)
        lathe('speaker seal',[(20.3,-3.7),(22.8,-3.7),(23.2,-.5),(21.4,.1),
              (20.3,-.4),(20.3,-3.7)],RUBBER,(800,752.18,1220),G,26,True)
        # Narrow returns sit around the mounting bolt heads and wires,
        # with a soft retainer against the pressed backing.
        def wing(path):
            loft('garnish return',[[(x,755,z),(x,d-2,z),
                   (x+1,d,z),(x+2,d+.2,z)]for x,d,z in path],
                 BLACK,G,closed=False,caps=False,mirror=True,sharp=45)
        wing([(739,783,1168),(755,792,1197),(770,786,1225),(783,791,1235),
              (802,780,1249),(823,782,1262)])
        wing([(825,775,1262),(827,777,1253),(830,777,1247),
              (834,783,1220),(839,788,1196),(846,789,1167)])
        for x,d,z,e in ((766,792,1201,808.6),(804,786,1246,793.45)):
            tube('garnish clip',[(x,757,z),(x,d-2,z),(x,d,z),(x,e,z)],
                 [3.8,4.2,4.8,4.2],BLACK,G,10,True)
        # The grille sits over the cone aperture. Shape the edge and
        # dimples from the same tilted section so the mesh reads as cloth.
        def sample(u,w,d=0):
            x=797+28*u*(1-.42*w)+14*w
            z=1209+40*w
            y=739+.87*u*u+2.1*w*w+2.2*w-.62*u+d
            return (x,y,z)
        def rim(r,d):
            return [sample(math.copysign(abs(math.cos(a))**.64,math.cos(a))*r,
                      math.copysign(abs(math.sin(a))**.64,math.sin(a))*r,d)
                   for a in np.linspace(0,math.tau,36,endpoint=False)]
        loft('acoustic bezel',[rim(1.01,6),rim(1,2.6),rim(.975,1),rim(.941,.12),rim(.9,.34)],
             BLACK,G,mirror=True,sharp=53,caps=False)
        cloth=mat('Sail grille',(49,46,44),.05,.72)
        loft('speaker grille',[rim(k,0) for k in (.905,.83,.65,.45,.22,.06)],cloth,G,mirror=True)
        v=[];f=[]
        for i in range(-10,11):
            for j in range(-16,17):
                u,w=(i+.5*(j%2))*.0925,j*.055
                if abs(u)**3+abs(w)**3>.846**3:continue
                k=len(v)
                v.extend(sample(u+s*.017,w+t*.012,-.34)for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)))
                f.append((k,k+1,k+2,k+3))
        mesh('speaker perforation',v,f,MESH,G,0,True)

def ring(x,z,w,h):
    return [(x+w*math.cos(a),z+h*math.sin(a)) for a in np.linspace(0,math.tau,18,endpoint=False)]

def stamping(rear,sx):
    # Toyota RM0000018PD000X and RM0000018PH000X. No dimensions given.
    holes=[]
    if rear:
        holes += [[(2141,793),(2196,757),(2311,807),(2394,894),(2398,976),(2284,977),(2143,879)],
                  [(2115,1013),(2357,994),(2449,1010),(2525,1022),(2566,1044),(2563,1083),(2449,1096),(2144,1108)]]
    else:
        holes += [[(1089,742),(1305,746),(1434,802),(1461,874),(1154,896),(1061,848)],
                  [(1207,1001),(1273,981),(1525,969),(1542,1006),(1603,1016),(1631,1044),(1620,1092),(1266,1096),(1216,1082)]]
    if not rear:holes.append(ring(1064,987,22,20))
    return holes


def cable_seat(rear):
    # Barrel centers on the passenger side of the lock stamping.
    return (2559,870) if rear else (1635,834)

def service(nm,hx,Y,side_panel):
    rear=nm=='Rear'; asm=nm+' door'; trim=asm+' trim board'
    sx=1914 if rear else 922; y=Y(sx,770)
    with part(asm+' speaker','Audio','estimated',36,'3 screws','',(0,-1,0),trim):
        speaker(sx,y+9,770,67 if rear else 79,False)
    if not rear:
        from lc_door_keys import tweeter_mount
        with part('Front door tweeter','Audio','estimated',40,'1 screw','',(0,-1,0),'Front door frame bracket garnish, lower; Front door trim board'):
            tweeter_mount()
            speaker(800,Y(hx,995)-54,1220,22.8,False,True)
    with part(asm+' service hole cover',asm,'estimated',38,'sealant','',(0,-1,0),trim):
        # The rear film stays about 30 mm inside the curved edge of the trim.
        edge=[(hx+78,729),(hx+(377 if rear else 510),729),*([(hx+418,795)] if rear else []),
              (hx+(480 if rear else 574),861),
              (hx+(528 if rear else 594),967),(hx+(664 if rear else 658),1027),
              (hx+(669 if rear else 650),1118),(hx+68,1131),(hx+68,1035),(hx-64,1018),(hx-63,906),(hx+58,875)]
        pass_x=2384 if rear else 1497
        branch=ring(2268,940,25,25) if rear else ring(1064,985,24,25)
        holes=[ring(pass_x,1041,24,27),branch]
        film=side_panel('shield',edge,MEMBRANE,-104,holes=holes,r=15,hem=1,spacing=18)
        from lc_window import service_seats
        service_seats(film,rear,True)
        if rear:
            for ob in film:
                for v in ob.data.vertices:
                    y,x,z=v.co*1000
                    k=(1-smooth(1938,1976,x))*smooth(842,876,z)*(1-smooth(929,955,z))
                    v.co.x-=math.copysign(k*min(14,max(0,abs(y)-807.7))*.001,y)
                ob.data.update()
        for hole in holes:
            xz=np.array(hole)
            g=[(x,Y(float(x),float(z))+8,z-(1 if rear else 4)) for x,z in xz]
            tube('rolled seal',g+[g[0]],1.8,BLACK,G,7,True,transport=True)
        from lc_panels import CAB
        p=fillet(np.array(edge),22,4)
        k=CAB(CAB.inv(p,(0,2),(0,CAB.uk[17])))
        def profile(x,z):
            if rear:
                return -11.2*(1-smooth(1935,1983,x))*smooth(847,873,z)*(1-smooth(929,955,z))
            # Keep the butyl bead against the stamping behind the two
            # Bowden cables and the high branch to the tweeter.
            return 4.8*(1-smooth(1081,1113,x))*smooth(990,1015,z)*(1-smooth(1101,1122,z))
        pts=[(x,abs(v)-109+profile(x,z),z) for x,v,z in k]
        tube('sealing bead',pts+[pts[0]],2.2,RUBBER,G,7,True)
    # A separate corrugated sleeve flexes from pillar to door.
    with part(asm+' wire','Wiring','estimated',65,'panel clips','',(0,-1,0),trim):
        loom.wire(nm)
    with part(asm+' latch cables',asm,'estimated',55,'two control cables','',(0,-1,0),trim+'; '+asm+' inside handle'):
        if rear:
            # Rear Door step 16(a). This carrier screw is separate from
            # the three precoated T30 screws through the trailing edge.
            cross_head(2492,823.8,1000)
            lathe('mount plate',[(0,-.05),(7,-.05),(7,1.3),(0,1.3)],STEEL,(2492,824,1000),G,14,True)
            tube('spacer',[(2492,825,1000),(2492,845,1000)],3.6,STEEL,G,12,True)
            box('conduit retainer',(2487,844,992),(2497,855,1003),TRIM,G,1.4,True)
        for s in (-1,1):
            z0=1088+8*s
            x,seat_y=cable_seat(rear)
            u=2384 if rear else 1497
            # Cable/sheath enters the service opening near the latch.
            # The two handle barrels are independently retained.
            def tucked(p,h,lift):
                return (p,Y(p,h)+lift,h)
            path=[(hx+37,Y(hx,1087)-(24 if rear else 11),z0),
                  tucked(hx+48,z0+3,-4.2 if rear or s<0 else -1.8),tucked(hx+83,z0+3,-4.55 if rear or s<0 else -1.95),
                  tucked(hx+173,z0-10,1.2),
                  tucked(u-124,1050+10*s,1.6),tucked(u-40,1040+10*s,1.8),
                  tucked(u-17,1038+10*s,1.9),
                  (u-4,817,1038+10*s),(u+5,835,1038+10*s),(u+21,849,1037+10*s),
                  (x-60,850,1007+11*s),(x-33,855 if rear else 849,(998 if rear else 974)+11*s),
                  (x-20,861 if rear else 847,(988 if rear else 954)+11*s),
                  (x-9,867 if rear else 834,(981 if rear else 943)+11*s),
                  (x,seat_y,(974 if rear else 934)+11*s)]
            tip=np.array(path[-1])
            end=np.array(path[-2])
            jacket=end*.86+tip*.14
            tube('bowden cable',curve(path[:-1]+[jacket],7),2.9,RUBBER,G,9,True,transport=True)
            tube('inner wire',[jacket,tip],1.24,SATIN,G,8,True)
            lathe('latch barrel',[(0,-3.6),(2.71,-3.6),(2.88,-3.25),
                 (2.88,3.25),(2.71,3.6),(0,3.6)],SATIN,tip,G,14,True)
            tube('ferrule',path[:2],4.4,TRIM if s==1 else STEEL,G,8,True)
            tube('sheath end',[end,jacket],4.26,TRIM,G,8,True)
            tube('anchor sleeve',path[7:10],4.8,EDGE,G,9,True,transport=True)
            v=path[0]
            lathe('barrel',[(0,-4),(3.9,-4),(3.9,4),(0,4)],STEEL,v,G,12,True)

def speaker_land(parts,rear):
    """Pressed bearing surface and return around each door speaker."""
    x,z=(1914,770) if rear else (922,770)
    y,r=(829.6,60.) if rear else (824.8,72.)
    for ob in parts:
        for v in ob.data.vertices:
            b,a,c=v.co*1000
            t=math.hypot(a-x,c-z)
            if t>=r+55:continue
            k=1-smooth(r+31,r+55,t)
            v.co.x+=k*(math.copysign(y,b)-b)*.001
        ob.data.update()
    loom.open_pair(parts,(x,y,z),(r,r),20)
    lathe('speaker return',[(r-1,5),(r-1,1),(r+.1,0),(r+2,0)],STEEL,(x,y,z),G,36,True)

def cross_head(x,y,z,side=True,normal=2):
    # The head, drive recess and captive cup share one marker.
    if normal==2:
        lathe('cross screw',[(0,-2.7),(3.8,-2.7),(5,-1.7),(5,0),(0,0)],STEEL,(x,y,z),G,14,side)
        for k in (0,1):
            box('recess',(x-.55-k*2,y-3,z-2.55+k*2),(x+.55+k*2,y-2.7,z+2.55-k*2),BLACK,G,0,side)
    else:
        tube('cross screw',[(x,y,z),(x,y,z+2.4)],5,STEEL,G,14,side)
        for k in (0,1):
            box('recess',(x-.55-k*2,y-2.55+k*2,z+2.4),(x+.55+k*2,y+2.55-k*2,z+2.65),BLACK,G,0,side)
