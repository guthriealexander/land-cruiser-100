"""UZJ100 AHC torsion bars, 48162-60040 and 48161-60040.

Length 1,160 mm and nominal shank diameter 25.4 mm follow comparison
measurements on U.S. AHC parts. RM000001ADY000X, US 480625G and
482090A establish the stack. Tooth form, clocking and mounting details
are approximate. Preserve the truck's own side and index marks.
"""
import math
import numpy as np
from lc_lib import part,loft,tube,cut,box,prism
from lc_mat import mat,BLACK,DARK,STEEL,RUBBER
from lc_frame import turn,rrect
from lc_lower_arm import D,U,V,X,Y,Z,at,SHORT,LONG,plate,torque_fasteners,TAU,ring,sleeve
from lc_rig import HP,AX
from lc_points import drop
from lc_panels import fillet

G='Suspension'
A='Front suspension'
ANCHOR=HP['anc']
T=59.
L=1160.
END=T+L
TOOTH=mat('Torsion bar splines',(94,89,79),.58,.47)
BUSH=mat('Anchor bushing steel',(116,116,111),.69,.56)
PAINT=mat('Torsion bar identification',(189,187,163),.13,.59)

def splines(p,axis,socket=False):
    # A compatible replacement has 46 splines on a 47 mm outside
    # diameter. The involute is simplified, with no index implied.
    d=axis*AX
    teeth=np.arange(46*4)
    phi=(np.floor(teeth/4)+np.array([0,.34,.65,.87])[teeth%4])*TAU/46
    base=np.array([21.98,21.98,23.5,23.5])[teeth%4]
    def row(t,r):
        radii=np.ones(len(phi))*r
        return [p+t*d+a*U+b*V for a,b in zip(np.cos(phi)*radii,np.sin(phi)*radii)]
    if socket:
        stations=[(2,24.7),(2,31.6),(4.6,33.4),(39.7,33.4),(44,31.5),(44,24.5),
                  (42.7,base+.61),(3.4,base+.61)]
    else:
        stations=[(0,19.65),(1.83,base),(47.3,base),(48.6,21.7),(50.8,21.7)]
    rings=[row(t,r)for t,r in stations]
    loft('splined socket' if socket else 'splined end',
         rings+rings[:1]*socket,BLACK if socket else TOOTH,G,
         caps=not socket,mirror=True)

def spring():
    with part('Torsion bar spring',A,'estimated',15,'Loaded splines',out=(1,0,0)):
        for t,s in ((T,1),(END,-1)):
            o=at(D,t)
            splines(o,s)
            turn('shoulder',o,s*AX,[(50.1,.1),(50.1,21.7),(54.5,21.5),
                 (62,18.1),(73,13.6),(82,12.7),(82,.1)],DARK,40,True)
        sleeve('bar',D,[(T+81.4,.1),(T+81.4,12.7),(T+294,12.7),(T+569,12.7),
               (T+844,12.7),(END-81.4,12.7),(END-81.4,.1)],DARK,32)
        # RM000001ADX000X illustrates opposite letters on the rear ends.
        for s in (1,-1):
            q=[(-4,4),(-4,-7),(3,-7)] if s==1 else [
              (-4,-7),(-4,4),(1,4),(3,2),(3,0),(1,-1),(-4,-1),(-1,-1),(4,-7)]
            def ink(path):
                tube('side mark',[at(D,END-.09,-s*u,v)for u,v in path],
                     .49,PAINT,G,8,mirror='L' if s>0 else 'R',
                     squash=(1,.41),up=tuple(AX),transport=True)
            ink(q)
            ink([(13*math.cos(t),13*math.sin(t))for t in np.linspace(.56,2.6,24)])
            ink([(-11.7,10),(-11.1,6.7),(-7.4,7)])

def torque_arm():
    with part('Torsion bar torque arm',A,'estimated',15,
              'Two nuts and long bolt. Short bolt retained in arm.','225',out=(1,0,0)):
        splines(at(D,T),1,True)
        # Cast relief alongside each nut leaves room for the flange
        # and a socket while keeping the splined bore intact.
        for o in (SHORT,LONG):
            for t in tube('access relief',[at(D,i,*o)for i in (65.55,108)],
                          17.1,DARK,G,32,True):
                cut(t)
        for s,(u,v) in [(1,LONG),(-1,SHORT)]:
            outline=[(u+s*i,v+j) for i,j in
                ((-16,-9),(-11,-17),(6,-16),(15,-8),(16,5),
                 (11,13),(-5,17),(-16,9))]
            plate('fixing eye',D,fillet(np.array(outline),3.4,4),
                  38.96,65.43,[(u,v,8.56)],DARK)
            arc=[(s*i,j) for i,j in
                 ((25.4,14),(33,4),(36,v+10),(33,v-12),(28,v-10),(25.4,-15))]
            plate('gusset',D,fillet(np.array(arc),2,3),58,63,[],DARK)
        torque_fasteners()

# The anchor arm bears on the curved lower seat. The upper, threaded
# swivel engages both side walls of the saddle. RM000001ADZ000X step 3.
P=ANCHOR[0]
ADJ=404.
ROOT=376.
SW=431.
BUSH_C=np.array([P,462.,452.])
DOWN=(0,0,-1)

def sidewall(name,yz,x0,x1,col=BLACK,raw=False,mirror=True):
    return loft(name,[[(x,y,z+(drop(x) if raw else 0))for y,z in yz]
                for x in (x0,x1)],col,G,mirror=mirror)

def arc(r,n=24):
    return [(r*math.cos(a),r*math.sin(a))for a in np.linspace(0,math.pi,n+1)]

def saddle(name,h,R,width,wheel=False):
    # Grooved ends index in the openings in the front and rear webs.
    rows=[(-width,R-1.2),(-width+1.2,R)]
    if wheel:rows.extend([(-40.3,R),(-39.6,R-1.8),(-32.6,R-1.8),(-31.5,R)])
    rows+= [(-d,r)for d,r in rows[::-1]]
    heads=loft(name,[[(P+x,ADJ+y,h+z) for y,z in arc(r)]for x,r in rows],
               BUSH if wheel else STEEL,G,mirror=True)
    for tool in tube('center clearance',[(P,ADJ,h-3),(P,ADJ,h+R+5)],
                     9.14 if wheel else 10.7,STEEL,G,28,True):
        cut(tool,targets=heads)

def anchor():
    with part('Torsion bar anchor arm',A,'estimated',16,
              'Splines, seat and swivel. Mark and unload first.',out=(1,0,0)):
        splines(at(D,END),-1,True)
        face=fillet(np.array([(379,382),(379,405),(383,411),(417,419),
                       (453,427),(468,429),(466,392),(449,384),(430,381)]),2.9,4)
        arm=sidewall('anchor lever',face,P-22,P+22,DARK)
        for tool in tube('saddle clearance',[(P-28,ADJ,ROOT),(P+28,ADJ,ROOT)],
                         21.95,DARK,G,36,True):
            cut(tool,targets=arm)
        for tool in tube('adjuster opening',[(P,ADJ,ROOT-3),(P,ADJ,SW+7)],
                         12.6,DARK,G,28,True,squash=(1,1.16)):
            cut(tool,targets=arm)
        for x in (-1,1):
            ridge=[(417,417),(454,424),(467,424),(465,430),(440,428)]
            sidewall('shoulder',ridge,P+x*16,P+x*21,BLACK)
    with part('Torsion bar adjusting seat',A,'estimated',16,
              'Curved face locates under arm.',out=DOWN):
        saddle('rocker',ROOT,21.46,26)
    with part('Torsion bar anchor swivel',A,'estimated',16,
              'Threaded swivel in bracket.',out=(1,0,0)):
        saddle('swivel',SW,21.,48,True)
        q=[(-30,-2.8),(-24,-2.8),(-24,-5.6),(-16,0),
           (-24,5.6),(-24,2.8),(-30,2.8),(-30,-2.8)]
        tube('arrow',[(P+x,ADJ+y,SW+math.sqrt(441-y*y)+.06)for x,y in q],.35,
             STEEL,G,6,True)
    with part('Torsion bar adjusting bolt',A,'estimated',16,
              'Adjust by measurement. Stored spring energy.',out=DOWN):
        foot=np.array([P,ADJ,ROOT-.32])
        turn('bolt',foot,Z,[(-12.7,.1),(-12.7,15.05),(-11.2,17.33),
             (-1.4,17.33),(-.4,16),(-.4,.1)],STEEL,6,True)
        turn('shank',foot,Z,[(-1.15,.1),(-1.15,14.7),(0,14.7),
             (0,8.93),(37.,8.93),(39.,8.52),(144.,8.52),
             (145.7,7.28),(145.7,.1)],STEEL,26,True)
        # Stylized threads only. Do not derive pitch or engagement.
        for t in np.arange(40.,143.,2.05):
            if not 54.8<t<76:
                turn('thread',foot,Z,[(t-.6,8.44),(t+.12,9),(t+.76,8.44)],STEEL,18,True)

def support():
    from lc_lower_arm import fastener
    from lc_frame import XF,K,hy,sect
    # US 482090A shows one 48680 support, two 48177 bushes and
    # two bolts. Only the bushes and the attachment lugs are mirrored.
    with part('Torsion bar anchor bracket',A,'estimated',24,
              'Two bolts and nuts. Unload both sides before removal.',out=DOWN):
        top=[(0,479),(112,478),(176,473),(247,473),(318,482),(376,485),
             (416,482),(454,479),(499,470),(537,465)]
        bottom=[(0,405),(158,405),(216,400),(269,395),(312,384),(336,379),
                (354,374),(403,365),(423,369),(435,402),(447,427),(462,433),
                (492,448),(528,450)]
        wall=[(-y,z)for y,z in top[:0:-1]]+top+bottom[::-1]+[(-y,z)for y,z in bottom[1:]]
        wall=fillet(np.array(wall),8.2,4)
        plates=[sidewall('stamped web',wall,P+x,P+x+4.7,BLACK,mirror=False)
                for x in (-38.7,34.)]
        def hole(y,z,r):
            cut(tube('opening',[(P-45,y,z),(P+45,y,z)],r,BLACK,G,32),targets=plates)
        hole(0,437,7)
        for side in (-1,1):
            hole(side*84,440,12)
            hole(side*361,447,12.1)
            hole(side*BUSH_C[1],BUSH_C[2],17.82)
            # The curved top bears on the swivel grooves. The lower
            # relief lets an unloaded swivel clear the two side plates.
            path=[(side*(ADJ+y),SW+z)for y,z in arc(19.66)[5:-5]]
            path.extend([(side*(ADJ+dy),SW+z)for dy,z in
                         [(-21.6,5),(-22.3,-2),(-22.3,-8.2),
                          (22.3,-8.2),(22.3,-2),(21.6,5)]])
            cut(sidewall('swivel opening',path,P-45,P+45,mirror=False),targets=plates)
        crown=loft('top wall',[[(P+x,y,z+dz)for x,dz in
                  [(-38.7,-4.3),(-38.7,-1.7),(-37.2,0),(37.2,0),(38.7,-1.7),(38.7,-4.3)]]
                  for y,z in [(-a,b)for a,b in top[:0:-1]]+top],BLACK,G)
        for side in (-1,1):
            cut(tube('adjuster access',[(P,side*ADJ,466),(P,side*ADJ,495)],16.,BLACK,G,28),
                targets=[crown])
    with part('Torsion bar anchor bracket bolt',A,'estimated',24,
              'Support bolt and nut. Unload both sides first.',out=-X):
        fastener(BUSH_C,X,-50.12,50.12,7.81,23.)
    with part('Torsion bar anchor bushing',A,'estimated',24,'Bracket bush',out=X):
        turn('bush',BUSH_C,X,[(-42.85,8.33),(-42.85,17.45),(-35,17.45),
             (-32,15.7),(32,15.7),(35,17.45),(42.85,17.45),(42.85,8.33)],BUSH,32,True)
    with part('Torsion bar anchor lug','Frame','estimated',25,'Welded'):
        for x0 in (P-49.78,P+43.22):
            x1=x0+6.56
            rail=hy(sect(1260+(x0-XF)/K)[1])-.46
            path=[(443,443),(443,465),(450,472),(490,475),(rail,474),
                  (rail,426),(537,429),(534,436),(522,449),(503,452),
                  (487,447),(472,436),(456,434)]
            pads=sidewall('saddle ear',fillet(np.array(path),5.5,3),x0,x1,BLACK,raw=True)
            q=BUSH_C
            for tool in tube('passage',[(j,q[1],q[2]+drop(j))for j in (x0-2,x1+2)],
                            8.51,BLACK,G,32,True):
                cut(tool,targets=pads)

def center_member():
    # Frame No.5, welded arch 51205C in 510401-D. The crown is over
    # the propeller shaft in BRM080E DI-9. The separate 48680 saddle
    # sits forward and below it. Clearance holes and folds estimated.
    from lc_frame import XF,K,hy,sect
    stations=[(0,1421,1484,550,623),(74,1421,1484,552,622),
              (127,1421,1484,564,617),(166,1421,1484,571,606),
              (183,1421,1484,571,598),(204,1421,1484,562,586),
              (219,1421,1484,547,581),(235,1421,1484,528,577),
              (282,1421,1484,492,568),(338,1421,1484,485,553),
              (359,1430,1484,472,549),(404,1433,1484,431,536),
              (441,1459,1484,401,526),(480,1459,1484,386,509),
              (519,1459,1484,376,504),(550,1459,1484,365,504),
              (568,1431,1484,360,506)]
    # The rear shaft is offset to the right. Keep the DI-9 plan outline,
    # rail attachments and fitted bores, but form a separate bend over
    # the slip yoke on this side. Heights of the return are estimated.
    right=[(-y,x,t,z,h) for y,x,t,z,h in stations[:0:-1] if y>=235]
    right.extend([(y,1421,1484,z,h) for y,z,h in (
          (-226,552,579),(-219,565,582),(-212,572,587),(-204,577,591),
          (-195,579,598),(-183,580,604),(-166,576,610),(-127,564,617),
          (-74,552,622))])
    stations=right+stations
    def shape(y,x,t,z,h,d=0):
        if abs(y)>567:y=np.sign(y)*(hy(sect(1260+(x-XF)/K)[1])-.72)
        return [(i,y,j+drop(i))for i,j in rrect(x+d,t-d,z+d,h-d,6-d*.58,3)]
    beam=loft('arched rail',[shape(*st)for st in stations],BLACK,'Frame')
    cut(loft('hollow',[shape(*st,3.85)for st in stations],BLACK,'Frame'),targets=[beam])
    for y,z,r in ((0,589,10),(82,589,13),(259,538,13),(319,526,15),
                 (392,496,16),(477,449,21)):
        for s in ((1,-1)if y else (1,)):
            cut(tube('piercing',[(j,s*y,z+drop(j))for j in (1410,1494)],r,
                     BLACK,'Frame',28),targets=[beam])
    # Flared flanges reach ahead along the rails. Keep the welded lug
    # pair clear, as well as the brake-tube clips on the left rail.
    for height,lead in [(365,1313),(499,1313)]:
        for side in (-1,1):
            rows=[]
            for x,y in [(lead,546),(lead+11,516),(lead+82,506),(1464,496)]:
                stop=hy(sect(1260+(x-XF)/K)[1])-.42
                rows.append([(x,side*j,height+v+drop(x))for j,v in rrect(y,stop,-3,3,2)])
            loft('flange',rows,BLACK,'Frame')

