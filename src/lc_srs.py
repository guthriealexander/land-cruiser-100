"""US 2006 SRS component locations, production before Jan 2006.
RM0010U 8DA / BGX / BH1 / BH5 / BH9 / BHD / CDJ, EM0011U SRS-BE.
Identification only. GY side and curtain assemblies shown if equipped.
A simplified sealed envelope represents each folded bag or inflator.
"""
import math
import numpy as np
from lc_lib import part, box, lathe, lathe_x, lathe_v, tube, pipe, bolt, loft, fillet
from lc_mat import mat, BLACK, STEEL, DARK, RUBBER, SATIN
from lc_controls import label, top_label, INK, PRINT, TRIM
from lc_panels import ROOFF
G='Cabin'
A='Airbag'
COVER=mat('Folded curtain outer wrap',(187,176,155),0,.88)
CASE=mat('Restraint module',(48,54,63),.14,.51)
LOCK=mat('SRS connector retainer',(242,178,22),.04,.46)
CLIP=mat('SRS secondary latch',(213,86,19),.02,.48)
ALLOY=mat('Zinc bracket',(146,151,150),.52,.38)

def spiral(p,o):
    # RM000001BGB001X steps 1 and 8. Fixed drum and four retainers.
    # The mating rotor and two leads move with the wheel.
    with part('Spiral cable','Steering','traced',20,'four screws','',o,'Steering wheel; Steering column cover; Upper steering column cover'):
        from lc_frame import turn
        from lc_rack import drill
        from lc_column import AX, LEFT, UP, cb
        center=p(0,0,0)
        shell=turn('clock spring cover',center,o,
               [(-79.7,17),(-79.7,36.8),(-78.5,38.76),(-72.2,38.76),
                (-71.34,37.3),(-71.34,17)],BLACK,54)
        turn('inside sleeve',center,o,[(-79.3,16.62),(-79.3,19),
             (-70.09,19),(-70.09,16.62)],CASE,38)
        # Four attachment lands at the circumference of the case.
        for a in (.59,math.pi-.59,math.pi+.59,-.59):
            c=p(36.75,a,0)
            turn('lug',c,o,[(-79.03,1.76),(-79.03,3.47),(-71,3.47),
                (-70.13,3.1),(-70.13,1.76)],CASE,22)
            drill(c,AX,1.8,-83,-68,shell,n=14)
            turn('shank',c,o,[(-79.68,.15),(-79.68,1.57),(-70.1,1.57),
                 (-70.1,.15)],STEEL,14)
            turn('screw',c,o,[(-70.01,.18),(-70.01,3.19),(-69.25,3.19),
                 (-68.59,2.74),(-68.59,.18)],SATIN,20)
            for a,b in ((LEFT,UP),(UP,LEFT)):
                loft('cross recess',[[c+AX*d+a*x+b*y for x,y in
                    ((-1.86,-.38),(1.86,-.38),(1.86,.38),(-1.86,.38))] for d in
                    (-68.62,-68.51)],DARK,G)
        # Center alignment datum on the housing, seen from driver seat.
        loft('fixed datum',[[p(r,t,d) for r,t in ((33.45,-.912),
            (38.86,-.972),(38.86,-.852))] for d in (-71.36,-70.42)],PRINT,G)
        cb('lead support',-17.2,-30.2,-80.08,11.12,8.39,2.08,CASE,1.)
        import lc_column_wire
        lc_column_wire.socket()

def passenger():
    with part('Front passenger airbag',A,'estimated',35,'3 nuts, 2 bolts','',(0,0,1),'Instrument panel'):
        # Metal cradle, lip and rolled lower body in lieu of a solid brick.
        profile=[(817,1180),(824,1170),(839,1156),(850,1125),(863,1118),
                 (937,1118),(960,1129),(971,1177),(975,1181)]
        loft('module', [[(x,y,z) for x,z in profile] for y in (-524,-518,-256,-248)],ALLOY,G,sharp=38)
        box('pad',(808,-530,1179),(981,-241,1190),CASE,G,5)
        for y in range(-503,-255,30):
            box('flange',(963,y,1154),(975,y+14,1178),STEEL,G,1.2)
            box('tab',(974,y+2,1162),(976,y+12,1170),BLACK,G,.6)
        lathe('canister',[(.2,-128),(16,-128),(19,-117),(19,117),(16,128),(.2,128)],SATIN,(875,-386,1127),G,24)
        import lc_dash_support
        lc_dash_support.bag_brackets()
        box('socket',(862,-268,1119),(885,-251,1136),LOCK,G,3)
        import lc_glove
        lc_glove.airbag_tail()

def center():
    with part('Center airbag sensor assembly',A,'estimated',45,'3 bolts','',(0,0,1),'Front console box; Center lower cluster finish panel'):
        def cast(n,x,y,z,a,b,c,m,r=0):
            t=-.091*(x+a/2-1040)
            box(n,(x,y,z+t),(x+a,y+b,z+c+t),m,G,r)
        cast('casting',998,-63,795,108,126,30,ALLOY,6)
        cast('top',1003,-58,823,98,116,5,STEEL,2)
        cast('sticker',1021,-37,828,57,74,.8,INK)
        top_label('SRS',1042,0,829,10,29,PRINT,0)
        for y in (-50,50):
            cast('rib',1011,y-2,826,80,4,3,ALLOY,1.4)
        for x,y in ((989,0),(1092,76),(1092,-76)):
            z=788-.091*(x-1040)
            box('foot',(x-13,y-23,z),(x+17,y+23,z+7),ALLOY,G,2)
            box('web',(x+2,y-12,z),(x+15,y+12,z+20),ALLOY,G,2)
            bolt((x-5,y,z+7),8,'z',1,G,STEEL)
        # RM000000XF9008X. The pre-January 2006 side-airbag variant
        # has C25, C26, C27 in that order viewed from the rear.
        for code,harness,y,w in CENTER_LEADS:
            box(code+' socket',(1100,y-w/2,793),(1117,y+w/2,813),CASE,G,1.45)
            box('key',(1108,y-6,812),(1116,y+6,813.5),DARK,G,.6)
            for side in (-1,1):
                yy=y+side*(w-2.5)*.5
                box('guide',(1108,yy-.72,795),(1117,yy+.72,811),DARK,G,.55)

# Keep the harness plug with the wire on removal of the sealed module.
# The bodies, secondary locks and conduit ends are locating aids. No
# accessible contact face or individual squib wire should be inferred.
CENTER_LEADS=(('C25','Floor No.1 wire',38,30),
              ('C26','Dash wire',0,40),
              ('C27','Floor No.2 wire',-38,30))
CENTER_ENDS={code:(1143,y,802.5)for code,_,y,_ in CENTER_LEADS}

def center_lead(harness):
    for code,name,y,w in CENTER_LEADS:
        if name!=harness:continue
        b=w*.5-1
        box(code+' harness plug',(1117.3,y-b,794),(1133,y+b,811),LOCK,G,1.3)
        box('secondary lock',(1120,y-7,810.8),(1128,y+7,814.5),CLIP,G,.9)
        for i in range(3):
            box('grip',(1120.75+i*2.5,y-5,814.4),(1121.9+i*2.5,y+5,814.94),LOCK,G,.22)
        for sign in (-1,1):
            a=y+sign*(b-1.8)
            box('plug rib',(1128,a-.76,795.4),(1134,a+.76,809.6),DARK,G,.41)
        box('exit',(1132,y-b+3,797),(1136,y+b-3,808),CASE,G,1.4)
        lathe_x('tail',(1135,y,802.5),[(3.2,0),(5.7,0),(5.3,4.6),(4.6,5.3),
             (4.55,8),(3.2,8),(3.2,0)],LOCK,G,14)

def impact():
    with part('Front airbag sensor',A,'estimated',70,'2 bolts','',(0,-1,0)):
        # RM000001BH3001X, illustrations 1(a) and 2(a). Two bolts
        # on the inner apron, connector toward the rear. Keep the
        # harness half with the main loom (EM0011U SRS-BE p.1).
        x,y,z=-542,736.7,940
        shape=[(-15,-14),(-10,-31),(-8,-38),(-4,-41),(4,-41),
               (8,-38),(10,-31),(15,-14),(15,17),(9,32),
               (7,39),(5,41),(3,41),(3,47),(-3,47),(-3,41),
               (-6,41),(-9,37),(-10,31),(-15,14)]
        loft('flange',[[(x+u,y-h+.016*v,z+v) for u,v in shape]
             for h in (3,0)],ALLOY,G,mirror=True)
        for dz in (-31,31):
            bolt((x,y-3+.016*dz,z+dz),6,'y',-1,G,STEEL,'bolt',True)
        box('impact sensor',(x-14,y-25,z-18),(x+14,y-3,z+18),CASE,G,2.7,True)
        box('sensor label',(x-9,y-25.6,z-12),(x+7,y-25,z+12),INK,G,0,True)
        box('socket',(x+11,711,z-8),(x+20,728,z+8),CASE,G,2,True)
        box('socket lip',(x+18,710.5,z-8.5),(x+20,728.5,z+8.5),CASE,G,.9,True)
    with part('Seat position sensor',A,'estimated',45,'one non-reusable bolt','',(0,1,0),'Front seat cushion L'):
        box('mounting tab',(1497,570,663),(1542,592,667),ALLOY,G,1)
        box('magnetic pickup',(1511,589,644),(1547,606,675),CASE,G,2)
        box('shroud',(1517,588,659),(1547,607,677),BLACK,G,2)
        bolt((1504,581,667),6,'z',1,G,STEEL)
        box('two way connector',(1546,590,653),(1566,604,669),LOCK,G,2)
        pipe('seat lead',[(1565,597,661),(1584,597,664),(1584,580,681),(1575,561,688),(1554,541,688)],2.6,LOCK,G,9)
    with part('Side airbag sensor (if equipped)',A,'estimated',55,'2 bolts','',(0,-1,0),'Center pillar garnish, lower; Front seat outer belt'):
        x,y,z=1730,854,635
        box('plate',(x-28,y-6,z-22),(x+28,y,z+22),ALLOY,G,2,True)
        for dx in (-18,18):
            bolt((x+dx,y-6,z+8),8,'y',-1,G,STEEL,'bolt',True)
        box('accelerometer',(x-12,y-18,z-19),(x+12,y-5,z+19),CASE,G,2,True)
        box('socket',(x-9,y-15,z+18),(x+9,y-5,z+28),LOCK,G,1.5,True)
    with part('Rear airbag sensor (if equipped)',A,'estimated',80,'2 bolts','',(0,0,1),'Quarter trim panel'):
        x,y,z=2728,773,905
        box('flange',(x-45,y-14,z),(x+45,y+14,z+4),ALLOY,G,1.6,True)
        for dx in (-35,35):bolt((x+dx,y,z+4),8,'z',1,G,STEEL,'bolt',True)
        box('sensor',(x-23,y-14,z+4),(x+23,y+14,z+26),CASE,G,3,True)
        box('connector',(x-10,y-31,z+7),(x+10,y-11,z+22),LOCK,G,2,True)

def side():
    with part('Seat side airbag (if equipped)',A,'estimated',45,'part of the seat back','',(0,-1,0),'Front seat back'):
        def c(z):return 1805+(z-904)*.36
        for m,y,r in ((ALLOY,547,6),(CASE,565,16)):
            loft('seat module',[[(c(z)+a,y+b,z) for a,b in fillet(np.array([(-28,-r),(28,-r),(28,r),(-28,r)]),4,3)] for z in (965,971,1162,1173)],m,G,sharp=38,mirror=True)
        box('socket',(1815,550,949),(1835,565,966),LOCK,G,1.5,True)
        # RM000001A8Y000X steps 5/7. Cross behind the backrest
        # springs, route the lead through the inside recliner shield
        # and leave the dedicated floor connector separate from BM.
        pipe('seat loop',[(1825,557,950),(1858,549,990),(1885,539,1030),
             (1897,487,1050),(1925,392,1127),(1927,271,1130),
             (1914,226,1090),(1878,212,993),(1839,211,899),
             (1803,219,815),(1780,225,761),(1744,225,701)],3,LOCK,G,10,True)
        box('side airbag connector',(1722,216,692),(1747,237,706),LOCK,G,2,True)
        box('connector lock',(1728,220,690),(1736,231,694),CLIP,G,.6,True)
    with part('Curtain shield airbag (if equipped)',A,'estimated',55,'mounting tabs','',(0,-1,0),'Roof headlining'):
        # Roof contour follows the same surface as the headlining.
        def pos(x):
            y=np.interp(x,[1240,1400,1700,2360,3080,3390],[628,638,644,649,643,633])
            z=ROOFF(ROOFF.inv([(x,y)],(0,1)))[0,2]-18.8
            return np.array([x,y,z])
        line=[(867,768,1393),(902,755,1424),(965,740,1469),(1028,714,1520),
              (1084,707,1565),(1112,699,1588),(1179,678,1646),(1244,647,1714)]
        box('front tab',(860,765,1389),(875,779,1395),ALLOY,G,1.3,True)
        bolt((867,771,1389),6,'z',-1,G,STEEL,'retainer',True)
        pts=line+[pos(x) for x in range(1310,3331,80)]
        tube('folded restraint',pts,[5,5,6,6,7,7,8,9]+[10.5]*(len(pts)-len(line)),COVER,G,11,True,transport=True)
        for x in range(1370,3326,176):
            pipe('wrapping band',[pos(x-10),pos(x+10)],11.1,CASE,G,12,True)
        for x in (1350,1626,1976,2290,2640,3023,3300):
            x,y,z=pos(x)
            box('upper tab',(x-9,y+4,z-7),(x+9,y+26,z+5),ALLOY,G,2,True)
            bolt((x,y+15,z-7),6,'z',-1,G,STEEL,'retainer',True)
        x,y,z=pos(3023)
        pipe('inflator',[pos(x)+[0,-23,3] for x in range(2840,3150,48)],12,ALLOY,G,16,True)
        for x in (2860,3000,3110):
            pipe('cradle',[pos(q)+[0,-23,3] for q in (x-12,x+12)],13,STEEL,G,16,True)
        x,y,z=pos(3128)
        box('two way connector',(x-2,y-31,z-8),(x+29,y-15,z+8),LOCK,G,2,True)

def restraints():
    center()
    impact()
    side()
