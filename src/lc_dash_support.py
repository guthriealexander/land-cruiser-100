"""Reinforcement and removable center braces, 2006 US UZJ100.

RM000001ATV001X plates 1 and 6, RM0000018PM000X and U.S. figure 55-01.
No.1 sits to the left of the radio. No.2 in the heater drawing is the
instrument panel to floor brace. End stampings, tube sections, spacing,
stud projections and body-side supports are layout estimates.
"""
import numpy as np
from lc_lib import part, loft, curve, tube, box, mesh
from lc_mat import mat, STEEL, DARK, SATIN
from lc_frame import rrect, turn
from lc_rack import drill, flats

G='Cabin'
A='Instrument panel'
BAR='Instrument panel reinforcement'
LH='No.1 instrument panel brace'
RH='Instrument panel to floor brace'
LOW='Instrument panel brace mounting bracket'
ZINC=mat('Plated support',(133,130,115),.58,.45)
PRESS=mat('Pressed steel',(134,141,144),.45,.55)
WELD=mat('Support weld',(101,99,87),.45,.63)
X,Y,Z=np.eye(3)

def pt(*a):
    return np.asarray(a,float)

def tab(c,width,height,depth,rad,color=PRESS,r=4):
    # Rearward-facing flange. The center of the bore is at c.
    profile=rrect(-width/2,width/2,-height/2,height/2,r,5)
    plate=loft('formed end',[[c+X*t+u*Y+v*Z for u,v in profile]
                           for t in (-depth,0)],color,G)
    if rad:drill(c,X,rad,-depth-1,1,plate)
    return plate

def threaded(c,d,r,beg,end):
    # Unresolved thread pitch. Only show the rolled end and its chamfer.
    turn('threaded end',c,d,[(beg,.05),(beg,r),(end-.66,r),
                             (end,r-.66),(end,.05)],STEEL,20)

def head(c,r,nut=False):
    turn('washer',c,X,[(.04,r*1.062),(.04,r*2.28),(.9,r*2.28),
                       (1.32,r*2.08),(1.32,r*1.062)],SATIN,20)
    flats('nut' if nut else 'head',c,X,1.26,1.26+r*1.48,r*1.065 if nut else .1,r*1.89,ZINC)
    if not nut:
        threaded(c,X,r,-2.7,1.55)
        turn('bolt face',c,X,[(r*1.48+1.16,.1),(r*1.48+1.16,r*1.12),
                           (r*1.48+1.46,r*.89),(r*1.48+1.46,.1)],SATIN,12)

def rail(name,stations,color=PRESS):
    # Tapered return flanges on the upper cowl arms, open below.
    def section(x,y,z,w,h):
        return [pt(x,y+u,z+v) for u,v in
           [(-w,0),(-w,-h),(-w+1.8,-h),(-w+1.8,-2.2),(w-1.8,-2.2),
            (w-1.8,-h),(w,-h),(w,0)]]
    loft(name,[section(*s) for s in stations],color,G,sharp=42)

# x at body seat, center of flange, top and bottom fastener, side pressing
ENDS=((758,681,1056,984,697),(853,-683,1091,1036,-694))
def body_supports():
    # The short cowl returns belong to the body when the bar lifts off.
    for x,y,h,l,u in ENDS:
        sign=np.sign(y)
        for z0 in (h,l):
            if sign<0 or z0==l:
                threaded(pt(x,y,z0),X,3 if sign<0 else 4,-4,14)
        # Inboard of the A-pillar lead on the driver's side. The lower
        # edge rises at the firewall to clear the washer line.
        def section(a,b,t):
            return [pt(a,u+sign*v,w) for v,w in
                ((-5,b), (4,b), (4,t),(-5,t),(-5,t-1.7),(2,t-1.7),(2,b+1.7),(-5,b+1.7))]
        loft('side support',[section(612.45,l+(24 if sign>0 else -8),h+5),
              section(657,l+(24 if sign>0 else -8),h+5),
              section(720,l-8,h+6),section(x-.55,l-8,h+6)],PRESS,G,sharp=42)
        plate=tab(pt(x,y+4*sign,(h+l)*.5),31,h-l+21,3.4,0,r=7)
        if sign>0:
            drill(pt(x,y,h),X,4.47,-4.1,1,plate)
            turn('weld nut',pt(x,y,h),X,[(-10,4.28),(-10,7.33),(-3.25,7.33),(-3.25,4.28)],STEEL,18)

def ends():
    for x,y,h,l,u in ENDS:
        sign=np.sign(y)
        face=x+3.57
        center=(l+h)*.5
        plate=tab(pt(face,y,center),34,h-l+23,3.18,0,ZINC,10)
        for z in (h,l):
            c=pt(face,y,z)
            rad=4 if y>0 else 3
            drill(c,X,rad+.51,-4.3,1,plate)
            is_nut=y<0 or z==l
            head(c,rad,is_nut)
        # Transition from the round tube end into its two-point flange.
        end=785 if y>0 else 873
        r=23.8 if y>0 else 18.2
        loft('formed saddle',[[pt(a,y+v,center+w) for v,w in rrect(-b,b,-d,d,f,4)]
                for a,b,d,f in [(face-.3,14,23,5),(end+6,14.2,r*.85,9)]],PRESS,G)
        for s in (1,-1):
            loft('gusset',[[pt(a,y+b,center+s*d) for a,d in
                    ((face,12),(face,23.5),(end+6,r*.64))]
                           for b in (-7.6,-5.4)],WELD,G)

def column():
    from lc_steering import WC,WA
    v=np.cross(WA,Y)
    def p(d,y,h):return WC+WA*d+Y*y+v*h
    # Four captive studs on a raked saddle, with a narrow U section at
    # the front. The nuts and mating bores are part of the column.
    profile=rrect(-329.6,-272,-58,58,7,6)
    loft('column seat',[[p(a,y,h) for a,y in profile] for h in (33.32,36.28)],PRESS,G)
    for y in (-50,50):
        for d in (-318,-284):
            c=p(d,y,33)
            threaded(c,-v,5,-1.6,18)
            turn('stud head',c,v,[(2.96,.1),(2.96,7.06),(4.03,7.06),
                   (4.42,6.56),(4.42,.1)],ZINC,20)
    for y in (-19,21):
        rail('column stay',[(812,370+y,1040,12,21),(870,370+y,1031,10,25),
           (913,370+y,1024,10,18),(929,370+y,1012,10,3.15),(961,370+y,1025.6,10,3.4)])
    box('column tie',(862,339,1026),(875,401,1029),PRESS,G,1)
    for y in (338,457,531):
        from lc_underhood import wall_x
        x=wall_x(y)+.74
        z=1086 if y!=531 else 1068
        c=pt(x+3,y,z)
        tab(c,31,34,2.85,4.46,ZINC,r=7)
        nut=y==531
        if nut:threaded(c,X,4,-2.86,12)
        head(c,4,nut)
        end=(811 if y<400 else 800)
        rail('support to cowl',[(x+2.7,y,z+14,15,15),(678,y,z+12,12,18),
                (751,y,z+7,15,16),(end,y,1044 if y<400 else 1034,18,21)])

def crossbar():
    points=[(873,-683,1063),(873,-653,1063),(881,-592,1069),(888,-560,1073),
            (895,-540,1074),(920,-518,1076),(928,-499,1077),(931,-461,1078),
            (934,-300,1078),(934,60,1078),(926,154,1073),(911,205,1061),
            (864,260,1046),(829,299,1036),(811,349,1028),(799,536,1019),
            (787,651,1019),(785,683,1019)]
    path=curve(points,9)
    rad=np.interp(path[:,1],[-680,-572,-539,-486,36,195,316,650,681],
                            [18,18,17.34,20.5,20.5,22,24.5,24.5,23.8])
    bar=tube('reinforcement',path,rad,PRESS,G,22,transport=True)
    for y in LOWER:
        drill(pt(956.3,y,1067),X,4.48,-12,1,bar)
    for pos in (-492,198,323,440,566):
        i=np.argmin(abs(pos-path[:,1]))
        turn('joint seam',path[i],path[i+1]-path[i-1],
             [(-2,rad[i]-.5),(-.56,rad[i]+.83),(.51,rad[i]+.94),(2,rad[i]-.5)],WELD,22)
    ends()
    airbag_seats()
    equipment_tabs()
    column()

def floor_brackets(zfloor):
    # 58193 side mounts in the tunnel shoulder, under the carpet.
    # The turned-up ears remain in place with both braces removed.
    with part(LOW,'Floor','estimated',30,'welded','',(0,0,1),'Front floor carpet'):
        for s in (-1,1):
            cx=918
            def lift(x,y):return zfloor(x,y)-13.1
            loft('tunnel foot',[[pt(x,y*s,lift(x,y*s)+d)
                 for y,d in ((87,0),(113,0),(113,2.1),(87,2.1))]
                 for x in (904,933)],PRESS,G)
            loft('support flange',[[pt(x,s*y,z) for x,y in rrect(a,b,c,d,3,3)]
               for a,b,c,d,z in [(905,931,88,112,778.8),(905,931,88,112,795),
                           (906,931,112,147,801),(920,931,114,148,804)]],PRESS,G)
            c=pt(931,132*s,813)
            tab(c,32,34,3,3.54,r=7)
            turn('weld nut',c,X,[(-8,3.28),(-8,6.15),(-3,6.15),(-3,3.28)],STEEL,18)

            if s>0:
                c=pt(916.52,183,844)
                tab(c,23,23,3.1,3.53,r=6)
                loft('flange',[[pt(x,y,z) for x,z in q] for y,q in [
                    (134,[(912,802),(922,802),(923,817),(912,815)]),
                    (148,[(910,810),(917,810),(918,820),(911,831)]),
                    (180,[(908,837),(914,837),(914,848),(910,849)])]],PRESS,G)

def carpet_relief(faces,Y,X):
    # Punched carpet around the welded pads. The floor pan stays intact.
    m=len(Y)
    def covers(f):
        i,j=divmod(f[0],m)
        return 900<=X[i]<936 and 84<=abs((Y[j]+Y[j+1])*.5)<=120
    return [q for q in faces if not covers(q)]

def brace_mounts():
    for s in (-1,1):
        c=pt(934,142*s,1036)
        tab(c,29,37,3.3,0,ZINC,r=7)
        threaded(c,X,3,-4,13)
        for l in (-1,1):
            loft('brace seat',[[pt(x,142*s+y,lift) for x,lift in
               ((930,1030),(933.6,1041),(933.9,1054),(942,1068),(922,1070),(921,1050))]
               for y in (l*11,l*13)],ZINC,G)

def brace(s):
    # Keep the ears flat around the two through holes. The deep drawn
    # returns taper into them rather than running through the hardware.
    name=LH if s>0 else RH
    with part(name,A,'estimated',35,'upper and lower attachments','',
              (1,0,0),'Instrument panel'):
        stations=[(801,132,12,0.78),(805,132,14,1.2),(820,132,14,1.2),
                  (842,131,13,6),(862,130,10,10),(995,141,10,10),
                  (1017,142,13,6),(1028,142,14,1.5),(1043,142,14,1.5),(1049,142,10,.74)]
        def flange(z,y,w,d):
            x=931.42+np.interp(z,[813,1027],[0,3])
            return [pt(x+t,s*(y+u),z) for u,t in ((-w,d+1.92),(-w,0),(w,0),(w,d+1.92),
                     (w-1.6,d+1.92),(w-1.6,1.92),(-w+1.6,1.92),(-w+1.6,d+1.92))]
        rail=loft('pressed brace',[flange(*a) for a in stations],PRESS,G,sharp=38)
        for z,y,x in ((813,132,933.36),(1036,142,936.34)):
            c=pt(x,y*s,z)
            drill(c,X,3.48,-5.6,2,rail)
            head(c,3,z>900)
        if s>0:
            # Lower side lug and its separately oriented attachment.
            loft('side support',[[pt(x,u,z) for x,z in q]
                 for u,q in [(142,[(932,849),(941,849),(941,865),(932,865)]),
                              (163,[(927,841),(935,841),(935,860),(927,860)]),
                              (178,[(917,835),(920,835),(920,855),(917,855)])]],PRESS,G)
            c=pt(920,183,844)
            tab(c,23,24,3,3.5,r=6)
            head(c,3)
        else:
            box('trim support',(936,-163,913),(946,-141,925),ZINC,G,1.2)
            lug=box('tab',(943,-166,907),(960,-163,934),ZINC,G,1.2)
            drill(pt(951,-164,921),Y,3.4,-5,5,lug)

# The safety pad carries three captive studs. The two lower mounting
# bolts connect the bag to the crossbar, separately from those studs.
PAD_STUD=((800,-270),(800,-500),(989,-392))
LOWER=(-426,-366)
def pad_support():
    def section(x1,x2,y,z,h):
        return [pt(x1,y,z),pt(x2,y,z),pt(x2,y,h),pt(x1,y,h)]
    # The molded frame returns below the panel behind the glass duct.
    for y in (-504,-278):
        h=1233 if y<-400 else 1238
        loft('pad leg',[section(839,959,y+d,1190.46,h-26) for d in (-2.7,2.7)],DARK,G)
        loft('pad seam',[[pt(x,y+d,z) for x,z in ((839,h-25),(839,h+2),(900,h-2),(957,h-16),(959,h-24))]
                        for d in (-2.7,2.7)],DARK,G)
    for x,y in PAD_STUD:
        # Ears on the pad pass under the passenger defroster branch.
        first=x==800
        a,b=(787,850) if first else (945,1001)
        z=1192 if first else 1194
        if first:
            box('captive seat',(a,y-11,1183),(807.45,y+11,z),DARK,G,1.3)
        else:
            box('captive seat',(981.55,y-11,1183),(b,y+11,z),DARK,G,1.3)
        box('captive rail',(a,y-11,1190.46),(b,y+11,z),DARK,G,.62)
        if not first:
            box('back rail',(947,-507,1190.48),(955,-276,1207),DARK,G,1.9)
        threaded(pt(x,y,1184),-Z,3,-1,15.5)

def airbag_seats():
    # Two lower seats in the beam drawing. Keep the threaded bushes
    # on the bar and the apertures on the removable module.
    for y in LOWER:
        c=pt(956.3,y,1067)
        tab(c,26,32,3.5,4.49,PRESS,5)
        turn('tapped boss',c,X,[(-7.8,4.28),(-7.8,7.5),(-3.2,7.5),(-3.2,4.28)],ZINC,24)
        for s in (-1,1):
            loft('ear',[[pt(a,y+u,z) for a,z in ((935,1060),(943,1056),(954,1057),
                         (954,1080),(946,1084),(934,1074))]
                         for u in (s*9,s*11)],PRESS,G)

def bag_brackets():
    from lc_lib import bolt
    for y in LOWER:
        c=pt(959.3,y,1067)
        tab(c,24,30,2.54,4.46,ZINC,6)
        loft('stay',[[pt(x,y+d,z) for x,z in
                  ((956.76,1079),(959.25,1079),(959.25,1103),(929,1124),
                   (920,1124),(956.76,1100))] for d in (-11,11)],ZINC,G)
        for d in (-11.5,10.2):
            loft('stay return',[[pt(x,y+q,z) for x,z in
               ((956.76,1089),(956.76,1102),(931,1122),(905,1122),(905,1116),(932,1110))]
               for q in (d,d+1.4)],STEEL,G)
        bolt(c,8,'x',1,G,STEEL)
        threaded(c,X,3.97,-10.1,.7)
    for x,y in PAD_STUD:
        first=x==800
        a,b=(787.6,833) if first else (963,1001)
        plate=box('ear',(a,y-11,1180),(b,y+11,1182.61),ZINC,G,1)
        c=pt(x,y,1180)
        drill(c,Z,3.54,-1,4,plate)
        turn('flange',c,-Z,[(.08,3.21),(.08,6.83),(1.12,6.83),(1.26,3.21)],SATIN,20)
        flats('nut',c,-Z,1.26,6.14,3.19,5.84)
        if first:
            box('tang',(826,y-9,1172),(842,y+9,1181),ZINC,G,1.3)

def equipment_tabs():
    # Service-location estimates for the two equipment stays beneath
    # the driver end of the beam. No illustrated torque is inferred.
    for y in (472,531):
        box('shelf',(777,y-5,990.46),(820,y+5,992.8),ZINC,G,.8)
        for x in (788,811):
            box('return',(x-1.25,y-5,992.33),(x+1.25,y+5,1004),ZINC,G,.72)
    box('seat',(850,270.46,1002),(881,274,1006.8),ZINC,G,.82)
    for x in (854,871):
        box('ear',(x-1,270.37,1004),(x+1,274.25,1037),ZINC,G,.6)

def build():
    with part(BAR,A,'estimated',40,'studs, nuts and bolts','',(1,0,0),
           'Instrument panel; Steering column; '+LH+'; '+RH):
        crossbar()
        brace_mounts()
    brace(1)
    brace(-1)
