"""Front hub, spindle and drive shaft, US 2006. RM0010U 8RQ, 8RR, 8RS, 8RT, 8RP.
Drive shaft details use 8RG, 8RI and 8RJ. The shaft is grouped by the
three different axes of rotation, with the outer joint and shaft serviced as one.

JTEKT JLM506849/10 and HI-CAPLM102949/10 give the cone IDs, cup ODs
and overall, cup and cone widths. Profiles, roller spacing, nut indexing,
seal section, small clearances and fit to the knuckle are illustrative.
Do not derive installation dimensions or thread sizes from these meshes.
"""
import math
import numpy as np
from lc_lib import part,box,cut,loft
from lc_frame import turn
from lc_mat import mat,STEEL,RUBBER,DARK
from lc_brakes import (Yv,lathe_,studs,split_cone,at,ring,slab,sec,CAST,YF,HUB)

G='Brakes'
A='Wheels'
OUT=(0,1,0)
IN=(0,-1,0)
TAU=math.tau
CUP=mat('Hub bearing cup',(165,163,155),.79,.33)
CONE=mat('Hub inner race',(130,136,138),.68,.38)
ROLLER=mat('Hub bearing rollers',(201,200,190),.78,.27)
CAGE=mat('Hub bearing cage',(100,104,107),.7,.48)
LOCK=mat('Hub locking washer',(177,177,162),.66,.46)
PHOS=mat('Fibre hub gasket',(92,82,68),.12,.77)
NUT=mat('Spindle nut finish',(164,159,138),.69,.39)
FLANGE=mat('Flange phosphate',(57,58,59),.48,.48)
STUDS=tuple(at(0,42.54,15+i*60) for i in range(6))
DOWELS=tuple(at(0,42.54,a) for a in (45,225))
BAND=mat('CV boot clamp',(164,147,81),.62,.34)
OIL=mat('Hub dust lip',(52,50,45),.01,.56)

def spindle_core():
    # Thread relief and axial slot line up with the two washer tangs.
    stem=lathe_('spindle',[(20.17,744),(32.95,744),(32.95,755.9),
        (34.86,756.13),(34.86,766.4),(32.4,766.98),(27.36,766.98),
        (27.36,790),(22.47,797),(22.47,857.85),(20.82,858.3),
        (20.82,877.15),(20.0,878.1),(17.2,878.1),(17.2,759.82),
        (20.17,759.82),(20.17,744)],DARK,0,seg=80)
    for proj in box('keyway',(-2.65,857.85,HUB+18.45),(2.65,880,HUB+23),DARK,G,.12,True,1):
        cut(proj,stem)

def hub():
    with part('Front axle hub',A,'estimated',10,out=OUT):
        # Separate the wheel and rotor seating faces just enough to
        # preserve both through the fitted and compressed models.
        lathe_('hub',[(47.2,756.22),(50.5,756.22),(52.4,758.1),
             (52.4,788),(50.8,792),(49,796),(45,806),(45,822),
             (56.7,826),(57.1,839.7),(83,839.7),(83,849),(61,852),
             (60,856),(88,858),(89,859),(89,YF-.09),(54.5,YF-.09),
             (54.5,879),(53,880),(37.12,880),(36.90,878.8),
             (36.90,838.56),(33.4,838.56),(33.4,830),
             (35.8,812),(40.7,796),(40.7,790.32),
             (45.21,790.32),(45.21,764.88),(47.2,764.88),(47.2,756.22)],
             CAST,0,seg=80)
        studs(0,854,913)
        # Six threaded studs and two independent locating dowels.
        for x,z in STUDS:
            turn('flange stud',(x,853.1,z),Yv(),[(0,.1),(0,4.3),
                 (1.2,4.83),(21,4.83),(21,4.3),(25,4.3),(25,4.83),
                 (44.5,4.83),(45.5,4.1),(45.5,.1)],STEEL,20,True)
        for x,z in DOWELS:
            turn('locating pin',(x,868.6,z),Yv(),[(0,.1),(0,4.9),
                 (18,4.9),(18.7,4.4),(18.7,.1)],CONE,24,True)

def bearing(inner):
    label='Front hub '+('inner' if inner else 'outer')+' bearing'
    y0,sg=(767.18,1) if inner else (858.25,-1)
    ri,ro,T,B,C=(27.5,45.,23.,23.,18.50) if inner else (22.621,36.7155,19.558,19.812,15.748)
    # Coordinates measured from the wide end of the cone toward
    # the hub centre. The tapers oppose one another across the hub.
    large=T-C
    r0,r1,slope,dr,number=(32.64,4.54,.112,.044,21) if inner else (26.95,3.28,.105,.03,23)
    def race(t):return r0-slope*(t-large)
    def radius(t):return r1-dr*(t-large)
    def center(t):return race(t)+radius(t)+.19
    def cup(t):return center(t)+radius(t)+.20
    def Y(t):return y0+sg*t
    def section(name,points,m,seg=80):
        lathe_(name,[(a,Y(t)) for t,a in points+[points[0]]],m,0,seg=seg)
    out=IN if inner else OUT
    with part(label+' cup',A,'estimated',7,out=out,move=label+'; Front axle hub'):
        section('outer race',[(large,ro-.48),(large+.45,ro),(T-.5,ro),
             (T,ro-.5),(T,cup(T)+.42),(T-.38,cup(T-.38)),
             (large+.41,cup(large+.41)),(large,cup(large)+.46)],CUP)
    access='Front hub oil seal' if inner else 'Front hub claw washer'
    with part(label,A,'estimated',7,out=out,move=access):
        section('inner race',[(0,ri+1.1),(0,r0+1.92),(.68,r0+2.4),
             (large-1.04,r0+2.4),(large-.78,race(large-.78)),
             (B-1.48,race(B-1.48)),(B-1.16,race(B-1.16)+1.2),
             (B-.27,race(B-.27)+1.2),(B,ri+.56),(B-.55,ri),(1.06,ri)],CONE)
        lo,hi=large+.57,B-2.52
        # Visible steel cage with an end ring on each side of the rollers.
        for a,b in ((large-1.2,lo-.15),(hi+.14,B-1.05)):
            section('cage band',[(a,center(a)-.34),(a,center(a)+.45),
                    (b,center(b)+.45),(b,center(b)-.34)],CAGE,64)
        for j in range(number):
            a=TAU*j/number
            def p(t,w):return np.array([center(t)*math.cos(w),Y(t),HUB+center(t)*math.sin(w)])
            x=p(lo,a)
            v=p(hi,a)-x
            w=np.linalg.norm(v)
            r,s=radius(lo),radius(hi)
            turn('roller',x,v/w,[(0,.1),(0,r-.38),(.38,r),
                    (w-.38,s),(w,s-.38),(w,.1)],ROLLER,12,True)
            def web(t):
                ang=a+math.pi/number
                return [p(t,ang)+np.array((u*math.cos(ang)-h*math.sin(ang),0,
                        u*math.sin(ang)+h*math.cos(ang)))
                        for u,h in ((-.34,-.48),(-.34,.48),(.46,.48),(.46,-.48))]
            loft('cage pocket',[web(lo-.46),web(hi+.44)],CAGE,G,mirror=True)

def oil_seal():
    with part('Front hub oil seal',A,'estimated',7,out=IN,
              move='Front axle hub'):
        # 90311-70011. Outer shell and dust and sealing lips.
        lathe_('shell',[(40.8,756.65),(46.45,756.65),(47,757.2),
            (47,764.15),(46.6,764.65),(44.65,764.65),(44.65,758.9),
            (39.6,758.9),(40.8,756.65)],RUBBER,0,seg=80)
        lathe_('lips',[(35.05,756.52),(36.1,756.56),(38.8,757.5),
            (42.5,756.65),(44.5,759),(40.9,760.2),
            (38.2,763.4),(37.7,766.5),(36.8,766.5),(35.02,763.4),
            (36.6,762.4),(37.6,759),(35.05,756.52)],OIL,0,seg=80)
        lathe_('garter spring',[(38.34+.65*math.cos(t),764.2+.65*math.sin(t))
               for t in np.linspace(0,TAU,9)],STEEL,0,seg=72)

def hexagon(name,x,z,start,end,flat,bore,m,angle=90):
    # Across-flats size stays independent of the round stud bore.
    radius=flat/math.sqrt(3.)
    points=np.array([[x+radius*math.cos(a),z+radius*math.sin(a)]
        for a in np.arange(6)*TAU/6+math.radians(angle-30)])
    slab(name,points,[ring((x,z),bore,48 if flat>18 else 22)],
         start,end,m,.27 if flat>18 else .16)

def tang(y0,y1,outer,m):
    bore=ring((0,HUB),21.22,64)
    slab('washer',ring((0,HUB),outer,64),[bore],y0,y1,m,.16)
    box('claw',(-2.29,y0,HUB+18.78),(2.29,y1,HUB+22.54),m,G,.14,True,1)

def locks():
    with part('Front hub claw washer',A,'estimated',4,out=OUT,
              move='Front hub adjusting nut'):
        tang(858.4,861.12,28.9,STEEL)
    with part('Front hub adjusting nut',A,'estimated',4,out=OUT,
              move='Front hub lock washer'):
        hexagon('nut',0,HUB,861.25,868.12,54.,21.22,NUT)
    with part('Front hub lock washer',A,'estimated',4,out=OUT,
              move='Front hub lock nut'):
        a,b=868.3,869.58
        tang(a,b,25.65,LOCK)
        # The five teeth are offset from the six flats. Show a pair
        # folded against respective flats on opposite faces.
        for i in range(5):
            theta=90+72*i
            if i not in (0,2):
                slab('tab',sec(0,25.1,31.6,theta-12,theta+12),[],a,b,LOCK,.14)
                continue
            s=-1 if i==0 else 1
            t=math.radians(theta)
            def bend(x):
                return [(r*math.cos(t)-x*math.sin(t),(a+b)*.5+h*s,
                        HUB+r*math.sin(t)+x*math.cos(t))
                        for r,h in [(24.2,-.64),(27.4,-.64),(28.56,.45),
                             (28.56,5.12),(27.28,5.12),(27.28,1.04),
                             (26.83,.64),(24.2,.64)]]
            loft('locked tab',[bend(-5.2),bend(5.2)],LOCK,G,mirror=True,sharp=38)
    with part('Front hub lock nut',A,'estimated',4,out=OUT,
              move='Front drive flange'):
        hexagon('nut',0,HUB,869.72,876.49,54.,21.22,NUT,234)

def flange():
    def profile(scale):
        # Six broad lobes, two capped dowel bosses. Outline and spacing
        # follow the 43421-60060 service flange and 43422-60070 gasket.
        vertices=[]
        for a in np.arange(0.,360.,3.):
            b=((a-45+90)%180)-90
            c=((a-15+30)%60)-30
            r=46.48+5.72*math.exp(-((c/14.3)**4))
            r=max(r,50.45-1.85*(b/18)**2)
            vertices.append(at(0,r*scale,a))
        return np.array(vertices)
    with part('Front drive flange',A,'estimated',10,out=OUT,
              move='Front drive shaft snap ring'):
        bores=[ring(q,5.18,26) for q in DOWELS]
        slab('gasket',profile(.994),[ring((0,HUB),35.5,72)]
             +[ring(q,5.18,24) for q in STUDS]+bores,880.08,880.32,PHOS)
        slab('flange',profile(1),[ring((0,HUB),14.7,60)]
             +[ring(q,7.96,28) for q in STUDS]+bores,880.4,887,FLANGE,.45)
        lathe_('pilot',[(14.7,887),(33.8,887),(30,888.4),(28,890.6),
             (26,895.8),(24.6,896.8),(18.1,896.8),(14.7,896.8),
             (14.7,887)],FLANGE,0,seg=72)
        lathe_('machined face',[(14.7,896.64),(24.45,896.64),(24.45,897),
             (18.1,897),(17.95,897.47),(14.7,897.47),(14.7,896.64)],
             CONE,0,seg=72)
        for x,z in DOWELS:
            # The dowel bores are blind on the outer face.
            turn('blind dowel boss',(x,886.9,z),Yv(),[(0,5.18),(0,7.5),
                 (3.6,7.3),(4.65,6.6),(4.9,5.9),(7.74,4.4),
                 (9.1,2.3),(9.3,.1),(1.3,.1),(1.3,5.18),
                 (0,5.18)],FLANGE,28,True)
            u=np.array([x,0,z-HUB])/42.54
            v=np.cross(u,[0,1,0])
            face=np.array([x,886.9,z])
            loft('boss rib',[[face-r*u+j*v+np.array((0,k,0)) for j,k in
                  ((-6,0),(-5.4,4),(-4.9,4.9),(4.9,4.9),(5.4,4),(6,0))]
                  for r in (5.9,18.4)],FLANGE,G,mirror=True)
        # Mating 30-tooth drive spline. Keep a small space between
        # the two profiles when the two axes animate in the viewer.
        def tooth(i,y):
            return [(r*math.sin(t),y,HUB+r*math.cos(t))
                    for a,r in ((.25,14.9),(.343,13.73),(.657,13.73),(.75,14.9))
                    for t in ((i+a)*TAU/30,)]
        for i in range(30):
            loft('flange spline',[tooth(i,880.62),tooth(i,897.35)],STEEL,G,mirror=True)
        for x,z in STUDS:
            turn('cone seat',(x,880.4,z),Yv(),[(0,5.22),(0,8.14),(6.6,8.14),
                 (6.6,7.82),(2.4,6.12),(2.4,5.22),(0,5.22)],FLANGE,32,True)
            split_cone(x,882.9,z)
            turn('flat washer',(x,888,z),Yv(),[(0,5.2),(0,8.35),
                 (1.5,8.35),(1.5,5.2),(0,5.2)],STEEL,30,True)
            hexagon('nut',x,z,889.56,896.8,14.,5.15,NUT)
    with part('Front drive shaft snap ring','Wheels','estimated',2,
              'External snap ring in shaft groove','',OUT,'Front drive flange cap'):
        slab('snap ring',sec(0,13.32,16.2,99,441,88),[],897.6,899.4,STEEL)
        for a in (99,81):
            c=at(0,16.05,a)
            slab('pliers eye',ring(c,1.72,22),[ring(c,.76,16)],897.6,899.4,STEEL)
    with part('Front drive flange cap',A,'estimated',3,
              'Pressed into flange. Renew on removal.','',OUT,'Front wheel center cap'):
        lathe_('grease cap',[(18.4,897.15),(20,897.15),(20,899.7),(19.6,903.2),
             (17.0,905),(.1,905),(.1,903.7),(16.6,903.7),(18.4,902.3),
             (18.4,897.15)],STEEL,0,seg=48)

def assembly():
    hub()
    bearing(True)
    bearing(False)
    oil_seal()
    locks()
    flange()


def drive_shaft():
    # Front shaft details 8RG, 8RI, 8RJ. Six-ball inboard cage,
    # retaining rings, four bands and 48 rotor teeth (RM0010U A5T).
    # The installed length and spline profiles are illustrative.
    G='Driveline'
    def subpart(n,d=IN,m=''):
        return part('Front drive shaft '+n,'Front suspension','estimated',30,
                  out=d,move='Front drive shaft'+(' '+m if m else '')+' #')
    with part('Front drive shaft inboard joint','Front suspension','estimated',30,
              out=IN,move='Front drive shaft tulip snap ring #'):
        def radial(y,z,r,w):
            return (r*math.sin(w),y,z+r*math.cos(w))
        def teeth(name,z,a,b,n,lo,hi):
            angles=[TAU*(i+t)/n for i in range(n) for t in (-.31,-.22,.22,.31)]
            radii=(lo,hi,hi,lo)*n
            bands=[[radial(y,z,r,w) for w,r in zip(angles,radii)] for y in (a,b)]
            if name=='speed sensor rotor':
                bands+=[[radial(y,z,47.8,w) for w in angles] for y in (b,a)]
                bands.append(bands[0])
                loft(name,bands,STEEL,G,mirror=True,sharp=20,caps=False)
            else:
                loft(name,bands,STEEL,G,mirror=True,sharp=20)
        def band(y,z,r):
            # Zinc finish and locking styles per the 42345-60050,
            # -60060 and -60070 photos. Use 8RJ for the actual setup.
            turn('boot clamp',(0,y,z),(0,1,0),
                 [(0,r+.09),(0,r+.89),(6,r+.89),(6,r+.09)],BAND,64,True)
            if z==382:
                # Folded pinch ear on the service outboard clamps.
                ear=[(-3.4,.94),(-1.35,.94),(-1.32,1.7),(-2.4,2.59),
                     (-2.4,3.96),(2.4,3.96),(2.4,2.59),(1.32,1.7),
                     (1.35,.94),(3.4,.94),(3.4,1.45),(1.89,1.45),
                     (3.03,2.32),(3.03,4.59),(-3.03,4.59),(-3.03,2.32),
                     (-1.89,1.45),(-3.4,1.45)]
                loft('pinched ear',[[(x,y+b,z+r+h) for x,h in ear]
                       for b in (.24,5.76)],BAND,G,mirror=True)
            else:
                # Folded tail and two locking tabs at the tulip end.
                def layer(t,x1,x2,b1,b2,lo,hi):
                    def edge(x,b,h):
                        return (x,y+b,z+math.sqrt((r+h)**2-x*x))
                    loft(t,[[edge(x,b1,lo),edge(x,b2,lo),edge(x,b2,hi),edge(x,b1,hi)]
                         for x in np.linspace(x1,x2,7)],BAND,G,mirror=True)
                layer('folded tail',-4.1,8.3,.74,5.26,1.,1.62)
                layer('tab',-.4,4.5,.2,2.72,1.69,2.24)
                layer('tab',-.4,4.5,3.28,5.8,1.69,2.24)
                for b in (.2,5.4): layer('tab edge',-.4,4.5,b,b+.4,.94,1.65)
        def circlip(y,r,gap):
            w=1.05
            loft('snap ring',[[radial(y+w*math.sin(a),384,r+w*math.cos(a),q)
                  for a in np.linspace(0,TAU,8,endpoint=False)]
                  for q in np.linspace(-math.pi+gap,math.pi-gap,36)],STEEL,G,mirror=True)
        def axle(name,pr,m=STEEL,z=384,seg=32):
            turn(name,(0,0,z),(0,1,0),pr,m,seg,True)
        axle('inboard stub',[(202,.1),(202,13.6),(203.4,15.3),(206,15.3),(206,14.2),
             (208.7,14.2),(208.7,15.3),(255,15.3),(261,16.8),(287,16.8),
             (291.5,23.4),(310,23.4),(310,.1)])
        teeth('inner spline',384,209,255,30,15.2,16.8)
        # Allow the inner race to travel along the tulip. The tips
        # seen here are at installed length. Dimension A in 8RJ is a
        # bench setting for the boots, before closing the inner bands.
        axle('inboard joint tulip',[(309.4,.1),(309.4,34),(315,45.6),
             (319,46.8),(413,46.8),(417,46),(429,46),(429,40.8),
             (420,40.8),(420,42.05),(417.7,42.05),(417.7,40.8),
             (323,40.8),(318,37),(315.2,29),(315.2,.1)],DARK,seg=48)
        for i in range(6):
            q=TAU*i/6
            def land(y,h):
                return [radial(y,384,r,q+t) for r,t in
                        ((46.35,-.16),(h,-.13),(h,.13),(46.35,.16))]
            loft('race shoulder',[land(323,47.15),land(337,48.4),
                 land(391,48.4),land(405,47.15)],DARK,G,mirror=True)
    with subpart('setting ring'):
        circlip(207.3,15.5,.12)
    with subpart('dust cover',IN,'inboard joint'):
        axle('joint dust cover',[(308.2,23.5),(308.2,44.4),(307.8,46.7),(303.7,47.2),
             (303.5,48.3),(307.4,48.1),(309.2,44.6),(309.2,23.5)])
    with subpart('tulip snap ring',OUT,'inboard boot'):
        circlip(418.86,40.83,.14)
    with subpart('inboard boot',IN):
        # Convolutions, small-end lands and band locks.
        folds=[(433+7.*i,44-21*i/10+(4 if i%2 else -2.6)) for i in range(11)]
        axle('inboard boot',[(417,46.32),(417,49),(429,49),(431,47)]+folds+
             [(509,19.24),(522,19.24),(522,16.12),(509,16.12)]+
             [(y,r-2.4) for y,r in folds[::-1]]+[(429,46.32)],RUBBER,seg=40)
        band(420,384,49)
        band(513,384,19.24)
    with subpart('inner race',IN,'inner race snap ring'):
        # Inner race and cage plunge inside the fixed tulip.
        axle('inner race',[(327.1,15.68),(327.1,21.5),(332.8,23.75),
             (352.2,23.75),(358,21.7),(358,15.68),(327.1,15.68)])
    with subpart('cage',IN,'balls'):
        # Smaller cage bore toward the fixed outboard joint, 8RJ step 5.
        axle('ball cage',[(330,26),(330,34.5),(333,35),(333,26)],CAGE)
        axle('ball cage',[(352,24.1),(352,35),(355,34.5),(355,24.1)],CAGE)
        for i in range(6):
            q=TAU*i/6
            loft('cage web',[[radial(y,384,r,q+a) for r,a in
                 ((25,.36),(34,.36),(34,.68),(25,.68))] for y in (332.8,352.2)],
                 CAGE,G,mirror=True)
    with subpart('balls',IN,'inboard joint'):
        for i in range(6):
            q=TAU*i/6
            turn('drive ball',radial(342.5,384,32,q),(0,1,0),
                 [(8.1*math.cos(a),8.1*math.sin(a)) for a in np.linspace(0,math.pi,12)],
                 STEEL,14,True)
    with subpart('inner race snap ring',IN,'balls'):
        circlip(325.7,16,.1)
    with part('Front drive shaft','Front suspension','estimated',30,
              'Inboard setting ring, outer snap ring',out=OUT):
        # The centre shaft rotates about the line between CV centres.
        # This visual split does not permit outer joint disassembly.
        u=np.array([0,355.5,-2.])
        u/=np.linalg.norm(u)
        turn('shaft',(0,342.5,384),u,
             [(-19.5,.1),(-19.5,13.9),(-18.1,15.22),(-18.08,14.48),
              (-15.5,14.48),(-15.48,15.22),(16,15.22),(19,15.08),
              (157,15.08),(159,15.9),(164,15.9),(165,14.9),
              (181,14.9),(182,15.8),(186,15.8),(187,15.16),
              (219,15.16),(220,15.75),(223,15.75),(224,14.96),
              (239,14.96),(240,15.7),(242,15.7),(248,15),(355.5,15)]+
             [(355.5+15*math.sin(t),15*math.cos(t))
              for t in np.linspace(.15,1.564,11)],
              STEEL,36,True)
    with subpart('outboard boot',IN,'inboard boot'):
        folds=[(583+7.48*i,r) for i,r in enumerate(
               (20.8,29.5,25,34.1,29.7,39.7,36.1,45.6,41.4,49.8,46.7))]
        axle('outboard boot',[(567,16.02),(567,19.3),(580,19.3)]+folds+
             [(662,48.8),(675,48.8),(675,46.3),(664,46.3)]+
             [(y,r-2.3) for y,r in folds[::-1]]+[(580,16.02)],RUBBER,382,40)
        band(571,382,19.3)
        band(666,382,48.8)
    with part('Front drive shaft outboard joint','Front suspension','estimated',26,
              out=OUT,move='Front drive shaft #'):
        # Toyota does not show the interior of this fixed joint for
        # service. Keep its housing and shaft as a single repair unit.
        turn('outer joint',(0,664,382),(0,1,0),
             [(0,42.75),(0,46),(52.4,46),(52.65,45.5),(53.1,34.41),
              (69.35,34.41),(69.82,27.34),(70.35,27.34),(70.35,17.14),
              (70.87,16.62),(96.2,16.62),(97.28,14.4),(97.28,.1)]+
             [(34+15.72*math.sin(t),15.72*math.cos(t))
              for t in np.linspace(1.566,.612,11)]+[(0,42.75)],DARK,64,True)
        turn('stub',(0,761.24,382),(0,1,0),
             [(0,.1),(0,14.4),(85.76,14.4),(85.76,13.35),(136.26,13.35),
              (136.26,13.2),(138.26,13.2),(138.26,14.4),(139.16,14.4),
              (139.76,13.8),(139.76,.1)],STEEL,32,True)
        teeth('outer spline',382,847,897.45,30,13.3,14.4)
        axle('rotor base',[(703,46.2),(703,48.2),(717,48.2),(717,46.2)],STEEL,382,52)
        teeth('speed sensor rotor',382,703,717,48,48.1,51)
    with subpart('hub dust seal',OUT):
        # Pressed dust shield ahead of the steering knuckle oil seal.
        axle('hub dust seal',[(717.22,34.49),(717.22,42.76),
             (718.92,44.2),(719.02,43.1),(718.12,40.2),(718.12,36.18),
             (732.65,36.18),(733.26,35.68),(733.26,34.49),(717.22,34.49)],
             STEEL,382,72)
