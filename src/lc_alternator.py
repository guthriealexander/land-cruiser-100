"""U.S. 2006 UZJ100 charging assembly, 2005 build.

Toyota RM0010U, generator plates, overhaul and installation, EM0011U
CS and 2UZFEL-WG. The component groups follow the Toyota service cuts.
Castings, internal details and coordinates are estimates checked against
photos of 27060-50360, DENSO 210-0607 and cross-referenced components.
See the model notes for the scope and dimensions used.
"""
import math

import numpy as np

from lc_lib import REG, bolt, curve, cut, lathe_x, loft, mesh, part, tube
from lc_mat import BLACK, BRASS, DARK, RUBBER, SATIN, STEEL, mat
from lc_engine import ALU, BOLT, BY, BZ, CAST, EX, HOSE
import lc_connectors as plugs

G = 'Engine'
ASM = 'Charging'
X, Y, Z = np.eye(3)
DEG = math.pi/180
ARM = tuple(60 + 90*i for i in range(4))
FEET = ((43, 76.8, 10), (-18, 81, 8), (-89, 76.8, 10))
CAP_NUTS = (24, 132, 298)
SOCKET = 98
POST = 137
ALT = (-276,-290,674)
# Inboard stator lamination pack, lacquered copper, coated rectifier guard,
# insulated terminal block and the regulator plug.
LAM = mat('Alternator laminations',(48,48,51),.48,.65)
COPPER = mat('Enamelled winding',(176,79,36),.70,.29)
GUARD = mat('Alternator cover',(35,34,35),.1,.41)
BRUSH = mat('Brush carrier',(123,85,67),.05,.53)
LINER = mat('Bearing seal',(56,58,55),0,.73)
PORCELAIN = mat('Brush guide',(210,204,189),.1,.45)
BLUE = mat('W-L tracer',(49,80,129),0,.45)


def ray(a):
    return math.cos(a*DEG)*Y + math.sin(a*DEG)*Z


def ring(c, name, x0, x1, ri, ro, col, n=32):
    return lathe_x(name,c,[(ri,x0),(ro,x0),(ro,x1),(ri,x1),(ri,x0)],col,G,n)


def sleeve(q, name, angle, lo, hi, bore, outer, col, n=16):
    """Tubular part coaxial with the radial B+ terminal."""
    u,v = ray(angle),ray(angle+90)
    seq = [(bore,lo),(outer,lo),(outer,hi),(bore,hi),(bore,lo)]
    loft(name,[[q+t*u+r*(X*math.cos(a)+v*math.sin(a))
         for a in np.linspace(0,math.tau,n,endpoint=False)] for r,t in seq],
         col,G,caps=False,sharp=30)


def sector(c, name, a, b, profile, col, n=None):
    """A solid angular span, profile as (radius, axial station)."""
    if b-a >= 359.99:
        return lathe_x(name,c,[*profile,profile[0]],col,G,56)
    count = n or max(1, math.ceil((b-a)/6))
    loft(name, [[c+x*X+r*ray(t) for r,x in profile]
          for t in np.linspace(a,b,count+1)], col, G, sharp=29)


def span(c, name, angle, a, b, width, x0, x1, col):
    u,v = ray(angle),ray(angle+90)
    loft(name, [[c+d*u+s*v+x*X for d,s in ((a,-width/2),(b,-width/2),
          (b,width/2),(a,width/2))] for x in (x0,x1)], col, G, sharp=24)


def crosshead(c, d):
    lathe_x('screw', c, [(.03,0),(.86*d,0),(.90*d,.21*d),(.62*d,.5*d),(.03,.5*d)], BOLT,G,12)
    for a in (31,121):
        span(c,'drive recess',a,-.55*d,.55*d,.23*d,.49*d,.51*d,DARK)


def pulley(c, w):
    with part('Alternator pulley',ASM,'traced',30,'pulley nut with holding tool',
              '111',(-1,0,0),'Alternator'):
        # Six grooves, a dished front, and a short raised rear land.
        p = [(8.6,-9.3),(18.7,-9.3),(20,-10.8),(20,-w+2),
             (21.5,-w),(30.2,-w),(30.8,-w+.55),(30.8,-w+1.4)]
        pitch = (w-4.2)/6
        for j in range(6):
            d = -w+2.1+j*pitch
            p += [(28,d),(26.1,d+pitch*.47),(26.1,d+pitch*.53)]
        p += [(28,-2.1),(30.8,-1.35),(30.8,-.4),(30.1,0),
              (19,0),(16,2),(14,2),(12.5,4.8),(8.6,4.8),p[0]]
        lathe_x('multi-rib pulley',c,p,BLACK,G,48)
        ring(c,'machined hub',-9.85,-9.3,8.6,16,SATIN)
        ring(c,'nut',-19.5,-9.85,8.3,12.7,BOLT,6)


def frame(c):
    # Four radial bridges and open windows on the drive face. Front and
    # rear wrap-around ribs continue over the end turns of the stator.
    lathe_x('drive end',c,[(14,2.8),(23,2.8),(27,5),(27,19.1),
            (23.65,19.1),(23.65,5),(14,5),(14,2.8)],ALU,G,44)
    lathe_x('face',c,[(43.5,6.5),(54,6.5),(59,9.8),(59,13.2),
            (43.5,13.2),(42,11.2),(42,8.5),(43.5,6.5)],ALU,G,56)
    ring(c,'front rim',32.6,36.55,61.8,66.8,ALU,56)
    for a in ARM:
        u,v = ray(a),ray(a+90)
        loft('bearing bridge', [[c+d*u+s*v+x*X for d,s in
             ((24,-9),(52,-7.2),(64,-5),(64,5),(52,7.2),(24,9))]
             for x in (4.2,18.9)], ALU,G)
        for r,d in ((46,4),(40,1.8)):
            ring(c+r*u,'casting dimple',3.8,4.4,.03,d,STEEL if r<41 else SATIN,12)
        # Four through bolts, with their heads at the rectifier end.
        q = c+68*u
        ring(q,'drive boss',5,36.55,2.75,5.3,ALU,16)
        ring(q,'thread end',4.7,8.1,.03,2.4,STEEL,12)
        sector(c,'diagonal web',a-6,a+6,[(54,5),(68,5),(68,35),(62.1,35),
              (62.1,17),(54,12)],ALU,2)
        for j in range(1,9):
            t = a+10*j
            sector(c,'front vent rib',t-1.6,t+1.6,[(53,6.6),(58,6.6),(64,9.7),
                  (66.8,15),(66.8,33),(62,33),(62,16),(53,12)],ALU)
    # Upper nut A, smaller side nut B and bottom bolt. Retain the
    # asymmetry and cast-in gussets visible in the installation view.
    for i,(a,r,d) in enumerate(FEET):
        p = c+r*ray(a)
        hole = d/2+.7
        outer = 11.6 if d==10 else 10.4
        x = 11.2 if i==0 else 9.5
        ring(p,'mounting ear',x,48,hole,outer,ALU,24)
        ring(p,'machined land',x-.7,x,hole,outer-.4,SATIN,24)
        for s in (-1,1):
            u,v = ray(a),s*ray(a+90)
            loft('lug brace', [[c+t*u+l*v+xj*X for t,l in
                 ((ri,11),(r-4,5),(r+5,outer-2),(ri+2,23))]
                 for xj,ri in ((x+.7,54),(20.5,54),(26,62.7),(36.4,64))],ALU,G)
        if i<2:
            ring(p,'nut mounting',x-.82*d,x-.7,hole,1.11*d,BOLT,6)
            ring(p,'stud',x-d-.5,63.25 if d==10 else 48,.03,.49*d,STEEL,16)
        else:
            bolt(p+(x-.7)*X,d,'x',-1,G,BOLT)
            ring(p,'shank',x-.7,63.25,.03,.49*d,STEEL,16)


def bearing(c):
    with part('Alternator drive bearing',ASM,'estimated',30,
              '4 retainer screws','2.3',(1,0,0),'Alternator rotor'):
        # 2005 production drive-end bearing, 17 x 47 x 14 mm.
        ring(c,'outer race',5.1,19.1,20.2,23.5,SATIN)
        ring(c,'inner race',5.1,19.1,8.5,11.7,SATIN)
        ring(c,'seals',5.5,18.75,11.6,20.3,LINER)
        ring(c,'retainer',19.2,20.9,15.2,24.3,STEEL)
        for a in ARM:
            p = c+28.5*ray(a)
            span(c,'retainer wing',a,22,28.5,8,19.2,20.9,STEEL)
            ring(p,'ear',19.2,20.9,1.8,4,STEEL,12)
            crosshead(p+20.9*X,3.6)

def rotor(c):
    with part('Alternator rotor',ASM,'estimated',30,
              'shaft washer and rear bearing','',(1,0,0),'Alternator coil'):
        lathe_x('shaft',c,[(.04,-22.5),(6.6,-22.5),(7,-22.1),(7,-8.5),
                (8.46,-8.2),(8.46,23),(11,24),(11,81),(7.44,82),
                (7.44,101),(4.6,102),(4.6,124),(.04,124)],STEEL,G,24)
        ring(c,'socket',-22.56,-22.48,.02,3,DARK,6)
        for i in range(2):
            ring(c,'thread',-21.9+1.25*i,-21.45+1.25*i,6.85,7.4,SATIN,16)
        ring(c,'field core',29,75,10.9,25,LAM)
        ring(c,'field winding',34.4,70.6,24.9,34.3,COPPER,40)
        for i in range(6):
            ring(c,'varnish',36+6*i,37+6*i,34.1,34.6,BRASS,40)
        # Two interleaving sets of eight tapered poles. The tips have
        # clearance to both the field and the 50 mm stator bore radius.
        for j,start in enumerate((31,74)):
            s = 1-2*j
            d = start+s*4.2
            ring(c,'pole root',min(d,start),max(d,start),10.7,42,STEEL,40)
            for k in range(8):
                a = 45*k+22.5*j
                bands = []
                for dx,w,r in ((0,14,47.7),(3,13.5,49.6),(38,6.3,49.6),(40,5,48)):
                    bands.append([c+(start+s*dx)*X+rr*ray(t+a)
                                  for rr,t in ((37,-w),(r,-w),(r,0),(r,w),(37,w),(37,0))])
                loft('claw pole',bands,STEEL,G,sharp=28)
            # Pressed tabs form the fan on each end of the rotor.
            for k in range(12):
                a = 30*k+11*j
                u,v = ray(a),ray(a+90)
                loft('cooling blade',[[c+(start-s*dx)*X+r*u+q*v
                     for r,q in ((33,-2),(45,1),(48,3.3),(47.2,4),(44.8,2),(33,-.85))]
                     for dx in (-.1,8.3)],SATIN,G)
        ring(c,'bearing land',79,83.3,7.35,10.8,STEEL)
        ring(c,'rear bearing',83.3,97.3,7.5,17.5,SATIN)
        ring(c,'rear seal',97.3,97.5,9.5,15.9,LINER)
        # The oblong washer between rotor and coil follows the back bearing.
        ring(c,'wave washer',97.8,98.8,9.5,16,STEEL,20)
        ring(c,'slip ring former',99,123.5,4.55,6.35,GUARD,20)
        for x in (108.1,116.5):
            ring(c,'slip ring',x,x+6,6.3,7.15,COPPER,24)


def stator(c):
    ring(c,'laminations',36.6,64.3,59.2,64.6,LAM,64)
    # Formed conductor ends turn back into offset slots. The rotor, slots
    # and cover windows are open geometry, visible through each other.
    for k in range(96):
        a = k*3.75
        sector(c,'stator tooth',a-1.2,a+1.2,[(50.2,36.6),(59.4,36.6),
               (59.4,64.3),(50.2,64.3)],CAST)
        for j,x in enumerate((36.7,64.2)):
            s = 2*j-1
            bands = []
            for t,d,r in ((0,0,56),(2,5,56),(9,12,57),(12,12,59),
                           (19,5,60),(22,0,60)):
                bands.append([c+(x+s*d)*X+(r+dr)*ray(a+t+dt)
                              for dr,dt in ((-1,-.9),(1,-.9),(1,.9),(-1,.9))])
            loft('end turn',bands,COPPER if j else BRASS,G,sharp=45)


def coil_frame(c):
    ring(c,'stator seat',64.4,69.4,62.1,66.8,ALU,56)
    lathe_x('rear rim',c,[(62,87),(66.8,87),(66.8,92),(62.6,96),(57,96),
            (57,92),(62,87)],ALU,G,56)
    ring(c,'bearing bore',82.8,98.9,17.7,21.6,ALU)
    for a in ARM:
        p = c+68*ray(a)
        ring(p,'boss',64.5,91.3,2.75,5.3,ALU,16)
        ring(p,'tie rod',36.7,91.4,.02,2.4,BOLT,12)
        bolt(p+91.4*X,5,'x',1,G,BOLT)
        # A bridge to the bearing carrier leaves four air passages.
        span(c,'support',a,20,63,13,86,94,ALU)
        sector(c,'bridge',a-6,a+6,[(62.1,65),(68,65),(68,91),(62.1,91)],ALU)
        for j in range(1,9):
            t = a+10*j
            sector(c,'rear vent rib',t-1.6,t+1.6,[(62,68),(66.8,68),(66.8,87),
                   (64.5,93),(61,96),(56,96),(56,91),(62,86)],ALU)
    for a,r,d in FEET:
        if d==8:continue
        p = c+r*ray(a)
        ring(p,'rear boss',49.3,62,5.7,10.5,ALU,18)
        ring(p,'bush',48.2,63.3,5.2,7.1,SATIN,16)
        sector(c,'support gusset',a-6,a+6,[(65,55),(70,53),(70,60),(66.9,63.2),
               (66.8,84),(63.8,84),(63.8,65.4),(65,65)],ALU)


def rectifier(c):
    # The diode pack and regulator remain on the coil assembly in RM0010U.
    a,b = SOCKET+24,SOCKET+336
    for inner,outer,x,w,col in ((22,57,96.5,2.8,SATIN),(24,54,103,4,GUARD),
                                (25,55,109,3,SATIN)):
        sector(c,'heat sink',a,b,[(inner,x),(outer,x),(outer,x+w),(inner,x+w)],col)
    for t in np.linspace(a+13,b-13,12):
        for r in (37,49):
            q = c+r*ray(t)
            ring(q,'contact',97.5,113,.01,3.55,BRASS,10)
            ring(q,'diode',112.5,115,.01,2.85,LAM,10)
        span(c,'bridge',t+7,32,51,2.6,112,115,ALU)
    for t in CAP_NUTS:
        q = c+31.7*ray(t)
        ring(q,'insulated standoff',98.5,123.9,2.7,6.5,GUARD,16)
        ring(q,'stud',105,135,.02,2.4,STEEL,12)
    u,v = ray(SOCKET),ray(SOCKET-90)
    span(c,'control',SOCKET,26.8,55,29,99,109,GUARD)
    for j in range(8):
        span(c+(j-3.5)*3.35*v,'regulator fin',SOCKET,28,46,1.4,109,115,SATIN)
    # G1 opens aft. Its exposed blades match the wire-entry face of the
    # mated plug. The terminal locator shows the opposite face.
    f = plugs.frame(c+48*u+110*X,v,u)
    plugs.collar(f,'regulator outlet',-1,10,20,19,4,BRUSH)
    plugs.collar(f,'regulator bezel',10,15,21,20,4.5,BRUSH)
    plugs.collar(f,'G1 recess',14.8,15.1,16,15,3,DARK)
    sockets,_ = plugs.centers('G1',13,13)
    for y,z in sockets:
        loft('blade',[[f(y+j,z+k,x) for j,k in ((-1,-.35),(1,-.35),(1,.35),(-1,.35))]
             for x in (15.1,17.7)],BRASS,G)
    # The insulated output post is radial and separate from G1.
    q = c+107*X
    span(q,'bus bar',POST,40,57,9,-1.5,1.5,BRASS)
    tube('threaded post',[q+d*ray(POST) for d in (53,80)],3,BOLT,G,14)


def brushes(c):
    with part('Alternator brush holder',ASM,'traced',30,'2 screws','1.8',
              (1,0,0),'Alternator rear end cover'):
        u,v = ray(SOCKET),ray(SOCKET+90)
        # Guide is open on the brush side. The contacts sit on two
        # separate 14.3 mm slip rings, with a retaining pin hole above.
        sector(c,'carrier',SOCKET+31,SOCKET+329,[(8.7,101),(12,101),
               (12,122),(8.7,122)],BRUSH)
        sector(c,'sleeve',SOCKET+31,SOCKET+329,[(7.5,101),(9.1,101),
               (9.1,123.4),(7.5,123.4)],PORCELAIN)
        span(c,'guide',SOCKET,11,26,14,107,122,BRUSH)
        for s in (-1,1):
            span(c+s*v*6.2,'rail',SOCKET,8.3,16,3,103,121,BRUSH)
            p = c+15.3*u+10.6*s*v
            ring(p,'screw eye',103,108,1.95,4.9,BRASS,12)
            crosshead(p+108*X,3.5)
        for x in (111.1,119.5):
            span(c,'brush',SOCKET,7.2,17.7,5,x-2,x+2,DARK)
        p = c+11.4*u
        ring(p,'pin guide',121.5,123.5,.62,1.9,PORCELAIN,12)
        ring(p,'pin recess',122,122.2,.01,.66,DARK,10)

def cover(c):
    with part('Alternator rear end cover',ASM,'traced',30,
              '3 nuts and keyed terminal insulator','4.6',(1,0,0),'Alternator'):
        # Black guard, open to G1 on the back and the post at the edge.
        def skin(ri,ro,start,end):
            if ri>=28 and ro<=37:
                for t in CAP_NUTS:
                    if start<t-5 and end>t+5:
                        skin(ri,ro,start,t-5)
                        skin(ri,ro,t+5,end)
                        return
            x = lambda r: 128.2-.001*r*r
            sector(c,'grille',start,end,[(ri,x(ri)),(ro,x(ro)),(ro,x(ro)+2),
                   (ri,x(ri)+2)],GUARD)
        sector(c,'return',POST+12,POST+348,[(61.7,98.9),(63.75,98.9),
               (63.75,119.6),(61.7,119.6)],GUARD)
        sector(c,'outer corner',SOCKET+16,SOCKET+344,[(61.7,119.6),
               (63.75,119.6),(62.2,124),(56,127.1),(56,125.1),(60.5,122)],GUARD)
        ring(c,'outer bead',98.4,100.8,61.6,64.1,GUARD,56)
        span(c,'terminal key',POST,54,61,15,115.5,120,GUARD)
        sector(c,'terminal cowl',POST-12,POST+12,[(61.7,116.5),(63.75,116.5),
               (63.75,119.6),(61.7,119.6)],GUARD)
        skin(.1,19,0,360)
        # The regulator opening starts beyond the middle row.
        # Staggered rings of air slots. The webs surround three fastener
        # wells and extend to the receding edge of the pressed cover.
        for j,ri in enumerate((19,28,37,46)):
            sectors = [(17,34),(50,55),(72,80),(115,144),
                       (174,180),(211,216),(249,254),(284,311),(343,349)]
            if j<2:
                sectors[2]=(72,144)
                del sectors[3]
                skin(ri,ri+4.7,0,360)
            else:
                skin(ri,ri+4.7,SOCKET+16,SOCKET+344)
                if j==3: sectors.extend([(82,82.2),(153,165)])
            for a,b in sectors:
                skin(ri+4.7,ri+9,a,b)
        skin(55,56.3,SOCKET+16,SOCKET+344)
        for a in CAP_NUTS:
            p = c+31.7*ray(a)
            ring(p,'nut seat',124,129.2,2.7,8.2,GUARD,20)
            ring(p,'flange',129.2,130.2,2.64,5.5,SATIN,16)
            ring(p,'nut',130.2,134.2,2.9,4.76,BOLT,6)
        # The terminal insulator is separate from the protective wire cap.
        u = ray(POST)
        q = c+107*X
        sleeve(q,'insulator',POST,57.3,65.8,3.15,7.8,GUARD,18)
        sleeve(q,'insulator lip',POST,65.7,67.3,3.15,10.8,GUARD,22)
        span(q,'index tab',POST,57,64,8,7,10,GUARD)


def lead_paths(c):
    """Centerlines from the shared clip to the outlet of each cable."""
    p=np.array(ALT)
    q=c+107*X
    u=ray(POST)
    join=c+48*ray(SOCKET)+159.1*X
    power=curve([p,p+X*10+Z*18,q-79*Y+30*Z,
                 q-70*Y+42*Z,q+72*u+10*ray(POST+90)],5)
    signal=curve([p,p+X*20+Z*6,c+129*X-88*Y+21*Z,
                  c+125*X-72*Y+47*Z,c+127*X-53*Y+55*Z,c+158*X-40*Y+51*Z,
                  join+10*X-9*Y,join+7*X,join],4.5)
    return signal,power


def terminal_routes():
    # Same accessory datum as lc_engine.front. Only the schematic
    # centerlines continue through the actual individual G1 leads
    # or to the G2 eye inside the protective cap.
    c=np.array([EX(232),BY(2015),BZ(470)])
    signal,power=lead_paths(c)
    return {'AG1':(3.9,np.vstack((signal,c+48*ray(SOCKET)+129.1*X))),
            'AG2':(5.6,np.vstack((power,c+107*X+68.35*ray(POST))))}


def leads(c):
    # Leave both disconnected ends with the harness when the alternator
    # moves. Preserve metadata if the wiring section already ran.
    name = 'Alternator wire'
    prior = REG.get(name)
    with part(name,'Wiring','estimated',65,'G2 terminal nut','9.8'):
        u,v = ray(SOCKET),ray(SOCKET-90)
        outlet = c+48*u+128.1*X
        f = plugs.frame(outlet,v,u)
        plugs.collar(f,'G1 seal',0,2,18,18,4,plugs.SEAL)
        plugs.collar(f,'G1 plug',2,15,20,19,4,BLACK)
        plugs.collar(f,'G1 grid',14,16,16,15,3,plugs.INS)
        plugs.blank(f,'G1',13,13,16)
        span(outlet,'catch',SOCKET,8,12,7,4,12,GUARD)
        span(outlet,'tab',SOCKET,11,13,9,1,17,GUARD)
        for i in (9,11,13):
            span(outlet,'grip',SOCKET,12.8,13.5,8,i,i+.9,GUARD)
        # EM0011U CS. G1-3 is empty on the U.S. Land Cruiser.
        pts,_ = plugs.centers('G1',13,13)
        join = f(0,0,31)
        for pin,col,stripe in ((1,PORCELAIN,BLUE),(2,BLACK,PORCELAIN),(4,BLACK,None)):
            y,z = pts[pin-1]
            path = curve([f(y,z,16),f(y,z,21),f(y*.72,z*.73,26),
                          join+.35*(y*v+z*u)],2.7)
            tube('G1 wire',path,1.3,col,G,8,transport=True)
            if stripe:
                tube('tracer',np.array(path)+np.sign(z)*1.15*u,.27,stripe,G,5,transport=True)
        q = c+107*X
        u = ray(POST)
        sleeve(q,'G2 eye',POST,67.4,69.3,3.2,7.4,BRASS,20)
        sleeve(q,'nut G2',POST,69.4,75.3,3.6,6,BOLT,6)
        sleeve(q,'terminal cap',POST,67.8,81.1,8.4,11.3,RUBBER,20)
        tube('cap outer',[q+r*u for r in (81,82,83)],[11.1,10.1,7],RUBBER,G,20)
        # Short breakout from the cord clip on the rectifier end frame.
        p = np.array(ALT)
        signal,power=lead_paths(c)
        tube('G2 battery lead',power,5.6,HOSE,G,12,transport=True)
        tube('G1 sheathing',signal,3.9,HOSE,G,10,transport=True)
        tube('clamp band',[p-4*Z,p+4*Z],9.1,GUARD,G,14)
        span(p,'lock',0,6,9.7,10,-6,6,GUARD)
    if prior is not None:REG[name]=prior


def build(y,z,x0,x1):
    c = np.array([x1,y,z])
    with part('Alternator',ASM,'traced',40,'bolt, 2 nuts',
              'bolt and nut A 39, nut B 16',(-.5,-1,0),'Drive belt'):
        frame(c)
    pulley(c,x1-x0)
    bearing(c)
    rotor(c)
    with part('Alternator coil',ASM,'traced',30,'4 bolts','5.8',(1,0,0),
              'Alternator brush holder; Alternator pulley'):
        stator(c)
        coil_frame(c)
        rectifier(c)
        p = np.array(ALT)
        span(p,'support',0,10.5,18,8,-5,5,ALU)
        span(p,'clip',0,9.8,13,10,-6,6,GUARD)
    brushes(c)
    cover(c)
    leads(c)

def front_relief():
    """Call in the engine block context after the bore tool passes.

    Limit this pocket to the forward outer wall. Even before allowing for
    the axial offset, the tool stays over 17 mm outside the nearest bore
    in the bank section and over 50 mm beyond the crankcase opening.
    """
    c = np.array([EX(232),BY(2015),BZ(470)])
    axis = -c[1] - (c[2]-BZ(492))
    assert axis/math.sqrt(2)-65.2 > 47.3+17
    cut(lathe_x('cutter',c,[(.02,100),(65.2,100),(65.2,124.5),
                (63,127.4),(56.8,130.5),(.02,130.5)],CAST,G,56))
    for a,r,d in FEET:
        q = c+r*ray(a)
        x = 63.45 if d==10 else 48.16
        ring(q,'charging mount',x,111,.5*d+.22,9.5,CAST,20)
        ring(q,'land',x,x+.92,.5*d+.26,9.6,ALU,20)
    # Rib to the block skirt, below the lower edge of the covered rotor.
    loft('lower charging pad',[[c+x*X+y*Y+z*Z for y,z in
         ((1,-80),(5,-84),(87,-84),(87,-72),(23,-72),(5,-73))]
         for x in (89,111)],CAST,G)
