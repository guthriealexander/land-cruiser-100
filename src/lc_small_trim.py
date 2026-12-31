"""Serviceable lower dash pieces for U.S. UZJ100L.

Toyota 55-51 sheets 1/2 and 2/2, 74-56, 84-01, OM60B63U pp.206-207
and RM0010U RM000001ATV/W/U001X. Part boundaries and fixing counts
follow the RM. Profiles, mounting positions and travel are approximate.
Axes are mm rearward, left and up. The driver faces in the -X direction.
"""
import math
import numpy as np
from lc_lib import part, mesh, cut, fillet, loft, box, bolt, tube, lathe_x
from lc_mat import mat, BLACK, DARK, DASH, STEEL, SATIN, BRASS
from lc_frame import rrect, turn
import lc_controls as ctl

A,G='Instrument panel','Cabin'
X,Y,Z=np.eye(3)
FASCIA='Center lower cluster finish panel'
TRAY='Front ash receptacle box'
CARRIER='Front ash receptacle retainer'
LIGHTER='Cigarette lighter socket'
KNOB='Lighter knob and element'
RING='Cigarette lighter illumination'
LAMP='Ashtray illumination'
OUTLET='Front power outlet'
LID='Front power outlet cover'
KNEE='LH lower instrument panel'
BEZEL='Ignition key trim ring'
SURFACE=mat('Center lower bezel',(47,46,44),0,.46)
LIP=mat('Lower panel edge',(62,61,57),0,.47)
INSIDE=mat('Retainer liner',(37,37,36),0,.69)
SPRING=mat('Zinc spring',(154,149,131),.62,.43)
TRIMCLIP=mat('Trim snap',(207,200,172),0,.46)
CAP=mat('Socket lid',(53,53,52),0,.66)
MARKS=mat('Lid lettering',(200,199,185),0,.6)
GREEN=mat('Lighter diffuser',(87,136,107),.05,.36)
GLOW=mat('Ashtray lens',(173,186,140),0,.36)
PRESSED=mat('Knee plate',(117,120,118),.52,.49)
# Inclined tracks clear the console. The travel is an illustration, not a
# specified factory stroke. Apply the same inclination to both guide faces.
SLOPE=.151
PULL=47
ZC=883
PL,PO=-17,-88

def screw(p,d=X,r=3.8,mirror=False):
    """Flanged cross drive. Only the head is counted in the fixing view."""
    d=np.asarray(d,float)
    d/=np.linalg.norm(d)
    p=np.asarray(p,float)
    u=Y if abs(d[1])<.9 else X
    v=np.cross(d,u)
    turn('screw',p,d,[(-.25,.05),(-.25,r),(1,r),(2.12,.78*r),(2.35,.5*r),(2.36,.08)],STEEL,14,mirror)
    for t in (u,v):
        tube('cross drive',[p+d*2.29-i*t*.55*r for i in (-1,1)],.39,BLACK,G,6,mirror)

def spring(p,d=X,u=Y,mirror=False):
    """Captive sprung nylon retainer on the back of a trim molding."""
    p=np.asarray(p,float); v=np.cross(d,u)
    loft('clip',[[p+t*d+a*u+b*v for a,b in rrect(-w,w,-h,h,.62,1)]
         for t,w,h in ((.4,5.1,2.8),(-3,5.1,2.8),(-4,3.7,1.4),
             (-7,4.2,2.7),(-10,4.2,2.4),(-14,3.2,.76))],TRIMCLIP,G,mirror=mirror,sharp=33)
    for s in (-1,1):
        loft('keeper',[[p+t*d+x*u+(b*s+k)*v for x,k in ((-2,0),(2,0),(2,.48),(-2,.48))]
             for t,b in ((-5,3.45),(-7,3.6),(-10,2.77),(-13,1.12))],SPRING,G,mirror=mirror,sharp=44)

def knee(xl):
    # 55313 is behind 55433C No.2. It is unrelated to the three-screw
    # finish panel above the glove box. Leave the column and DLC free.
    import lc_footwell
    lc_footwell.driver_finish(xl,DASH)
    def p(y,z,a=0):
        return np.array((xl(z)-36+a,y,z))
    with part(KNEE,A,'traced',30,'3 bolts','',(1,0,-.24),'Lower No.1 panel'):
        rim=fillet([(263,856),(317,854),(365,849),(512,850),(564,862),
                    (568,894),(542,921),(520,966),(503,975),(474,968),
                    (460,918),(445,895),(420,882),(330,882),(315,894),
                    (302,947),(284,960),(264,951),(271,920),(269,881)],5,3)
        plate=loft('stamping',[[p(y,z,a) for y,z in rim] for a in (-2,0)],PRESSED,G)
        # Stiffened margins around the U-cutout. A hem, ribs and a
        # pierced window keep the other components visible in isolation.
        cut(loft('inspection aperture',[[p(y,z,a) for y,z in rrect(451,506,862,882,5,3)]
             for a in (-4,2)],PRESSED,G),[plate])
        for path in (((282,934),(293,897),(319,871),(365,869),(430,869)),
                     ((480,907),(493,931),(497,947)),((496,894),(526,897),(542,883)),
                     ((305,862),(356,856),(440,856))):
            tube('draw bead',[p(y,z,-.1) for y,z in path],1.85,SATIN,G,8)
        for y,z in ((280,941),(487,955),(550,873)):
            c=p(y,z)
            cut(tube('seat',[c-X*5,c+X*6],3.58,STEEL,G,16),[plate])
            lathe_x('seat rim',c,[(3.4,-1.2),(9,-1.2),(9.2,1.9),(7.6,2.45),(3.4,2.45)],PRESSED,G,16)
            bolt(c+X*2.42,6,'x',1,G,SATIN)
            tube('shank',[c-X*11,c+X*2.5],2.92,STEEL,G,8)
        # Bent mounting ear next to the release controls.
        loft('flange',[[p(y,z,t) for y,t in ((554,0),(565,0),(566,-1),(566,-9),
            (564,-9),(564,-2),(554,-2))] for z in (867,890)],PRESSED,G)
    with part(BEZEL,A,'traced',20,'retaining lip','',(1,0,0),'Lower No.1 panel'):
        lathe_x('key bezel',(1085,258,1012),[(20,-14),(23,-14),(32,-10),(34,0),
            (32,11),(25,15),(20,14),(20,-14)],DASH,G,36)
        lathe_x('inside shadow',(1085,258,1012),[(20,10),(20.8,13.7),(20.9,14.4),(20,14.35)],DARK,G,32)
    # The metal plate has three bolts. The separate knee finish panel
    # has only one screw and five clips, RM000001ATW001X steps 19-20.
    for y,z in ((234,912),(282,1025),(478,1022),(555,916),(675,954)):
        c=(xl(z)-18-(y-208)*.018,y,z)
        spring(c)
        box('snap pad',(c[0]-2,y-7,z-4),(c[0]+5,y+7,z+4),DASH,G,1)
    p0=np.array((xl(904),674,904))
    lathe_x('recess',p0,[(.1,0),(6.5,0),(6,.8),(4.6,1.3),(.1,1.3)],DARK,G,18)
    screw(p0+X*1.21)

def panel(face,xf):
    from lc_accessory_wire import socket
    with part(FASCIA,A,'traced',22,'5 clips and electrical connectors','',(1,0,0)):
        corners=[(-112,862),(111,862),(129,902),(-129,902)]
        fascia=face('molded face',corners,-6.3,-.25,SURFACE,6,1.3)
        cut(box('tray throat',(1094,4,873.4),(1120,110,899),BLACK,G,3.1),[fascia])
        for y,r in ((PL,13.2),(PO,13.45)):
            cut(tube('barrel hole',[(1092,y,ZC),(1120,y,ZC)],r,BLACK,G,32),[fascia])
        # Return to the scan-fitted center stack above the fixed socket
        # bank. Keep the tray opening and all five clip seats untouched.
        loft('upper fascia return', [[(x,s*w,h) for x,h,w in
              ((1103,902.15,128.7),(1106,902.15,128.7),(1107.5,903.6,128.7),
               (1107.6,924,128.7),(1107.6,928.5,123.8),(1106.4,929.97,122.3),
               (1103.1,929.97,122.3),(1103,924,128.7))] for s in (-1,1)],
             SURFACE,G,sharp=48)
        # The back is open. Folded returns locate the part in the dash.
        for s in (-1,1):
            loft('side cheek',[[(xf(z)+d,s*(y+b),z) for b,d in
                 ((-1,-6),(1,-6),(1,-12),(3,-22),(1,-22),(-1,-12))]
                 for z,y in ((866,112),(884,120),(897,125))],SURFACE,G)
        for y,z in ((-108,892),(-58,870),(-38,895),(1,870),(115,876)):
            x=xf(z)-6
            box('snap perch',(x-9,y-5,z-3),(x+1,y+5,z+3),SURFACE,G,.85)
            spring((x-8,y,z))
        for z in (864,900.4):
            x=xf(z)
            box('rear lip',(x-13,-108,z-.98),(x-5.75,109,z+.98),SURFACE,G,.56)
        # Socket label pad between the two round openings.
        face('notice panel',[(-69,870),(-38,870),(-36,895),(-69,895)],-.92,.16,INSIDE,1.5,.26)
        for text,z in (('12V',887),('120W',881),('TOTAL',875)):
            ctl.label(text,(xf(z)+.43,-53,z),3.55,26,MARKS,up=(-.13,0,1))
    with part(TRAY,A,'traced',22,'lock spring plate','',(1,0,SLOPE)):
        # A tapered open bin with a turned-over rim. Rearward movement
        # takes the bin up over the leading edge of the console plate.
        lip=[[(x,y,z) for x,y in rrect(1028+d,1106-d,12+d,102-d,r,4)]
             for d,z,r in ((4,870,7),(.8,875,5),(0,894,5),(.65,895,5),
                           (2.1,895,5),(2.4,894,4),(3.2,875.6,4),(6,872,6))]
        loft('bin',lip,INSIDE,G,caps=False,sharp=47)
        mesh('bin floor',lip[0]+lip[-1],[tuple(reversed(range(len(lip[0])))),
             tuple(range(len(lip[0]),len(lip[0])*2))],INSIDE,G)
        # Circular stamping in the base, extinguishing bridge, lock spring.
        turn('dish',(1069,57,872),Z,[(.06,30),(.55,30),(.7,27),(.11,26),(.11,.08)],STEEL,28)
        for y in (18,96):
            loft('striker',[[(x,y+t,z) for x,z in ((1043,892),(1043,879),(1059,877),
                 (1058,879),(1045,881),(1045,892))]for t in (-1.4,1.4)],SPRING,G)
        loft('spring tongue',[[(x,y,z) for x,z in ((1030,889),(1035,896),(1049,896),
             (1055,893),(1055,892),(1049,895),(1036,895),(1031,888))]
             for y in (44,70)],SATIN,G,sharp=40)
        for x in (1040,1044,1048):
            box('grip',(x,47,896),(x+1.22,67,896.55),STEEL,G,.2)
        face('tray front',[(6,867.75),(16,867.25),(20,876.6),(94,876.6),
            (98,867.25),(108,867.75),(108,897.2),(6,897.2)],-6.3,3.25,LIP,2.6,.84)
        face('finger hollow',[(15,867.6),(99,867.6),(94,880),(20,880)],-7.3,-3.5,BLACK,2,.8)
        face('pull rim',[(18,876.2),(96,876.2),(94,880),(20,880)],.95,3.86,SURFACE,1.1,.58)
        for y in (11.6,102.4):
            box('guide',(1039,y-1.2,880),(1106,y+1.2,883),STEEL,G,.65)
    with part(CARRIER,A,'traced',24,'2 screws per RM0010U. Check installed retainer.','',(1,0,0),FASCIA+'; '+TRAY):
        # Retaining plate, folded tracks, leading stops and rear bulb seat.
        for y,t in ((9,-1),(105,1)):
            loft('runner',[[(x,y+t*a,z)for a,z in
                ((0,897),(0,885),(2,884),(2,879),(0,878),(0,870),(-5,870),
                 (-5,868),(2,868),(2,877),(3.6,878),(3.6,886),(2,887),(2,897))]
                 for x in (1024,1101)],STEEL,G,sharp=40)
            box('roof flange',(1024,y-1,896.8),(1102,y+1,898.5),STEEL,G,.56)
            x=1099;sy=y+t*7.5
            box('mounting face',(1096,min(sy,y)-(4.5 if t<0 else 2.1),888),(x,max(sy,y)+(4.5 if t>0 else 2.1),897.6),SPRING,G,1)
            screw((x,sy,892.8))
        for a,b in ((7,42),(72,107)):
            box('hood',(1022,a,897.4),(1097,b,898.7),SPRING,G,.45)
        box('cross tie',(1021,7,868.2),(1025,107,873),STEEL,G,.8)
        for y in (9,75):
            box('bridge',(1021,y,873),(1025,y+30,898),STEEL,G,.8)
        box('bulb seat',(1018,39,874),(1026,75,894),INSIDE,G,1.4)
    with part(LAMP,'Electrical','estimated',26,'A29 and bulb holder','',(-1,0,0),FASCIA):
        lathe_x('lamp housing',(1019,57,884),[(.05,-14),(8,-14),(9,-10),(9,-3),(8,-1.1),(.05,-1.1)],BLACK,G,16)
        lathe_x('lens',(1024,57,884),[(.1,2),(6,2),(6,2.7),(4,3.8),(.1,4.1)],GLOW,G,16)
        # The socket molding is made after the inclined lamp carrier.
    # The floor and roof have identical slopes. A constrained slide
    # preserves the gap all the way from the closed position to the stop.
    import bpy
    for ob in bpy.data.objects:
        if ob.get('pid') not in (TRAY,CARRIER,LAMP):continue
        for pt in ob.data.vertices:
            v=pt.co
            v.z=.897+(.74*(v.z-.897))+SLOPE*(v.y-1.111)
        ob.data.update()
    with part(LAMP,'Electrical','estimated',26,'A29 and bulb holder','',(-1,0,0),FASCIA):
        socket('A29')
    with part(OUTLET,'Electrical','traced',23,'socket retainer and P4','',(1,0,0),FASCIA):
        barrel(PO,False)
        socket('P4')
    with part(LID,'Electrical','traced',23,'hinge','',(1,0,0)):
        cap((1114,PO,ZC),X,-Y,pin=2.63)
    with part(LIGHTER,'Electrical','traced',23,'socket retainer and C10','',(1,0,0),KNOB+'; '+FASCIA):
        barrel(PL,True)
        socket('C10')
    with part(RING,'Electrical','traced',24,'bulb holder and C11','',(-1,0,0),FASCIA):
        lathe_x('diffuser',(1111,PL,ZC),[(12.95,-3),(15.1,-3),(15.4,1.9),
            (14.8,3),(13.1,3),(13,1),(12.95,-3)],GREEN,G,32)
        lathe_x('holder',(1064,PL-18.4,ZC),[(.3,-2),(5.2,-2),(6,1),(5.8,26),(3.9,29),(.3,29)],INSIDE,G,16)
        lathe_x('light pipe',(1092,PL-18.4,ZC),[(.1,0),(3.45,0),(4.35,3.2),(3.95,18),(.1,19)],GREEN,G,16)
        socket('C11')
    with part(KNOB,'Electrical','traced',21,'press-in element','',(1,0,0)):
        p=(1112,PL,ZC)
        lathe_x('heater cup',p,[(.05,-28),(8.3,-28),(9.25,-26),(9.25,-13),
                (9.75,-12),(9.75,-9),(8,-9),(8,.8),(.1,.8)],SATIN,G,24)
        lathe_x('push button',p,[(.05,.3),(8,.3),(8,5),(9.5,6.5),(9.5,11.5),
                (10.3,12.3),(10.3,14),(9.65,15.5),(8.5,16),(7.7,15.35),(.05,15.35)],CAP,G,28)
        for t in np.linspace(0,2*math.pi,18,endpoint=False):
            y,z=PL+9.48*math.cos(t),ZC+9.48*math.sin(t)
            tube('knurl',[(1119,y,z),(1124,y,z)],.44,LIP,G,5)
        box('symbol',(1127.35,PL-4,ZC-2),(1127.65,PL+4,ZC-.6),MARKS,G,.13)
        tube('vapor',[(1127.59,PL-3.5,ZC+.3),(1127.59,PL-2.7,ZC+2),
             (1127.59,PL-3.3,ZC+3.4),(1127.59,PL-2.7,ZC+4.7)],.43,MARKS,G,6)

def barrel(y,lighter):
    p=(1111,y,ZC)
    lathe_x('socket shell',p,[(.1,-39),(11.9,-39),(12.2,-35),(12.2,-8),
        (12.8,-7),(12.8,2.2),(12.2,3.2),(10.65,3.2),(10.35,1.9),
        (10.35,-33),(8.65,-34),(.1,-34)],SATIN,G,32)
    lathe_x('insulator',p,[(.1,-33.96),(8.8,-33.96),(9,-32.8),(5,-31.7),(.1,-31.7)],BLACK,G,22)
    lathe_x('live contact',p,[(.1,-31.8),(4.1,-31.8),(4.1,-30.95),(.1,-30.95)],BRASS,G,18)
    lathe_x('back insulator',p,[(.2,-46),(10.2,-46),(11.7,-44),(11.8,-39),(.2,-39)],INSIDE,G,20)
    if not lighter:
        lathe_x('socket flange',p,[(12.84,-5.5),(15.1,-5.5),(15.9,1.6),
              (15,3.5),(13,3.5),(12.84,-5.5)],BLACK,G,28)
    for s in (-1,1):
        box('locking tongue',(1092,y+s*12.2-.95,ZC-3),(1102,y+s*12.2+.95,ZC+3),STEEL,G,.5)

def cap(c,d,right,pin=1.88):
    c=np.asarray(c,float)
    f=lambda a,b,t:c+right*a+Z*b+d*t
    loft('lid',[[f(x,z,t)for x,z in rrect(-14+a,14-a,-13.8+a,14-a,9-a,4)]
          for t,a in ((.65,0),(2.7,0),(3.32,1))],CAP,G,sharp=44)
    loft('finger tab',[[f(x,z,t) for x,z in rrect(-6,6,12,16,1,2)]
          for t in (1.5,4.8)],LIP,G,sharp=40)
    tube('pivot',[f(a,-13.8,pin) for a in (-6,6)],1.86,LIP,G,12)
    ctl.label('12V',f(0,3.5,3.53),4.1,13.5,MARKS,right,Z)
    ctl.label('120W',f(0,-3.4,3.53),3.3,16,MARKS,right,Z)
