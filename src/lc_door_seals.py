"""Door-mounted weatherstrip and jamb returns.

The opening trim stays on the body. The dark bulb follows each
door around its window and jamb.
Compression, retainer profile and the routing through the hinge pocket
are estimates from contemporary U.S. doors.
"""
import math
import numpy as np
from lc_lib import part, loft, mesh, tube, lathe, box, curve, smooth, offset, ccw, resample
from lc_mat import mat,BLACK,RUBBER,STEEL,SATIN

G='Openings'
SEAL=mat('Door weatherstrip',(31,30,29),0,.77)
FELT=mat('Door seal retainer',(44,42,39),.025,.81)
INK=mat('Child lock label',(196,191,171),.01,.7)

# The bulb passes outside the three-screw latch recess, tucks inward at
# the rear wheel arch and runs below the line of the lower trim screws.
# The check and wiring conduit cross on the outboard side of its run.
FRONT=[
 (729,804,1190),(716,803,1163),(711,794,1117),(723,805,1070),
 (741,811,1010),(741,812,940),(741,812,920),(740,812,834),
 (738,811,756),(738,809,702),(749,805,645),(762,805,617),
 (778,829,588),(777,847,562),(835,848,555),
 (1046,850,553),(1474,853,553),(1548,854,558),(1593,854,573),
 (1629,855,602),(1654,856,646),(1672,859,713),
 (1684,872,788),(1701,871,842),(1705,872,916),
 (1703,873,998),(1705,869,1058),(1707,858,1111),
 (1710,839,1150),(1715,817,1190),(1718,805,1222)]
REAR=[
 (1768,814,1194),(1787,837,1149),(1799,833,1100),
 (1810,822,1059),(1817,824,998),(1818,819,951),(1821,822,934),
 (1821,823,910),(1820,823,856),(1819,821,756),(1818,819,654),
 (1819,820,611),(1837,844,573),(1882,853,553),(2120,853,553),
 (2213,853,555),(2257,854,562),(2300,857,591),(2337,868,643),
 (2368,875,708),(2401,880,774),(2452,882,836),(2501,890,869),
 (2566,904,889),(2611,911,907),(2630,909,918),
 (2650,904,944),(2654,896,963),(2653,887,981),(2648,875,1001),(2638,866,1039),(2631,859,1090),
 (2623,848,1130),(2616,833,1162),(2609,816,1190),(2603,804,1224)]

def track(nm):
    from lc_open import DF,DR,s_poly,CAB,GAP_DOOR,cr
    rear=nm=='Rear'
    route=REAR if rear else FRONT
    low=curve(route,14)
    b=s_poly(CAB,DR if rear else DF,GAP_DOOR,cr)
    uv=offset(ccw(resample(ccw(b),14)),22)
    n=CAB.normal(uv,1)
    up=CAB(uv)-n*51
    active=np.where(up[:,2]>1233)[0]
    body=up[active]
    # Join the forward return to the top run below the A-pillar taper.
    k=np.where((up[:,2]>1198)&(up[:,0]<(1810 if rear else 790)))[0]
    active=np.arange(active.min(),max(active.max(),k.max(initial=-1))+1)
    body=up[active]
    # Keep station ordering continuous over the lower and upper curves.
    while np.linalg.norm(body[0]-low[-1])<7:
        body=body[1:];active=active[1:]
    while np.linalg.norm(body[-1]-low[0])<7:
        body=body[:-1];active=active[:-1]
    path=np.vstack([low,body])
    inward=np.array([[0.,1.,0.]]*len(path))
    inward[len(low):]=n[active]
    tangent=np.roll(path,-1,axis=0)-np.roll(path,1,axis=0)
    unit=lambda a:a/np.maximum(1.e-7,np.linalg.norm(a,axis=1,keepdims=True))
    tangent=unit(tangent)
    u=unit(np.cross(inward,tangent))
    v=unit(np.cross(tangent,u))
    # The top of the bulb is compressed in the narrow roof opening.
    widen=1-smooth(1120,1220,path[:,2])
    w=5.7+2.2*widen
    h=3.28+3.2*widen
    x,y,z=path.T
    lead=(1-smooth(1808 if rear else 739,1865 if rear else 796,x))*smooth(566,632,z)
    if not rear:
        # Ease around the forward edge of the mirror and upper hinge.
        path[:,1]-=smooth(727,748,x)*(1-smooth(773,805,x))*smooth(1194,1211,z)*(1-smooth(1260,1292,z))*7.6
        body=smooth(1640,1685,x)*smooth(738,775,z)*(1-smooth(1150,1224,z))
    else:
        body=smooth(2580,2618,x)*smooth(880,904,z)*(1-smooth(985,1050,z))
    compress=np.maximum(lead,body)
    w=w*(1-.44*compress)
    h=h*(1-.48*compress)
    if not rear:
        frame=smooth(1185,1217,z)*(1-smooth(1251,1272,z))*(1-smooth(783,817,x))
        w*=1-.25*frame
        h*=1-.18*frame
    return path,u*w[:,None],v*h[:,None]

def bulb(nm):
    name=nm+' door'
    path,u,v=track(nm)
    with part(name+' weatherstrip',name,'estimated',20,'retainers','',(0,-1,0)):
        profile=((-1,.07),(-.78,-.57),(-.36,-.91),(.21,-1),
                 (.74,-.76),(1,-.2),(.93,.41),(.45,.76),(-.52,.76),(-.87,.51))
        rim=np.stack([path+u*a+v*b for a,b in profile],axis=1)
        loft('compressed door seal',np.concatenate((rim,rim[:1])),SEAL,G,caps=False,mirror=True,sharp=56)
    return path,u,v


def child(x,y,z):
    # Child protector on the cabin-facing jamb. Retain the selector
    # with the rear lock assembly when the painted edge is removed.
    v=np.linspace(0,math.tau,24,endpoint=False)
    def loop(d,w,h):
        return [(x-14+w*math.cos(t)+3.7*math.sin(t),y+d,z-48+h*math.sin(t))for t in v]
    loft('protector boot',[loop(-17.1,7.4,12.8),loop(-18.3,7.4,12.8),loop(-19.3,6.6,12)],BLACK,G,mirror=True)
    box('child protector',(x-19,y-22,z-53),(x-11,y-18,z-47),RUBBER,G,.7,True)
    box('lock link',(x-17.5,y-17.8,z-51),(x-10.5,y-7,z-44),BLACK,G,1,True)

def latch(nm):
    import lc_checks as jc
    from lc_mat import PAINT
    from lc_gate_shell import passage
    rear=nm=='Rear'
    x0,y0,z=jc.striker(nm)
    x,y=x0-24,y0-22
    side=-17 if rear else -14
    # Form the jamb around the lock case. The entry remains open both
    # along the rear edge and around the return facing the cabin.
    target=39
    bottom=-69 if rear else -76
    edge=[(side,bottom),(target-6,bottom),(target,bottom+9),
          (target,49),(target-5,54),(side,54),(side,21.2),
          (11,21.2),(15,16),(15,-16),(11,-21.2),(side,-21.2)]
    edge=jc.outline(np.array(edge)+[y,z],2)
    bores=[jc.circle(y+u,z+w,6.67,22)for u,w in ((3,34),(3,-34),(26,-34))]
    jc.plate('lock return',edge,bores,x+9.18,.95,PAINT)
    # The latch actuator sits behind the painted return. Leave a
    # generous opening for the striker with the fork released.
    guides=[(bottom,-68),(bottom+8,-72),(-34,-78),(-21.2,-78),
            (21.2,-78),(40,-76),(54,-68)]
    def row(h,x1,end):
        d=side
        return [(x+x1,y+d+3,z+h),(x+x1+7,y+d-.4,z+h),
                (x-44,y+d-1,z+h),(x-34,y+d-1,z+h),(x-31,y+d,z+h),
                (x-27,y+d,z+h),(x-9,y+d,z+h),
                (x+6,y+d,z+h),(x+9,y+d+.55,z+h),(x+10.13,y+d+1.85,z+h)][:end]
    low=loft('lower jamb',[row(h,a,10)for h,a in guides[:4]],PAINT,G,mirror=True,caps=False,closed=False,sharp=47)
    loft('upright',[row(h,a,4)for h,a in guides[3:5]],PAINT,G,mirror=True,caps=False,closed=False)
    loft('upper jamb',[row(h,a,10)for h,a in guides[4:]],PAINT,G,mirror=True,caps=False,closed=False,sharp=47)
    if rear:
        for s,o in zip((1,-1),low):
            passage(o,(x-14,s*(y+side),z-48),(5.72,10.7),12,lateral=True)

def returns(nm):
    with part(nm+' door panel',nm+' door','traced',12,'hinges','',(0,1,0)):
        latch(nm)
        folding(nm)
        bridge(nm)


def bridge(nm):
    """Rolled returns connecting the latch recess to the seal track."""
    from lc_mat import PAINT
    def fold(name,rows):
        loft(name,rows,PAINT,G,caps=False,closed=False,mirror=True,sharp=48)
    if nm=='Front':
        # Close the upper shoulder over the lock, clear of the cable barrels.
        fold('upper lock shelf',[
            [(1624,811,958),(1625,816,959),(1628,821,960),(1656,822,961)],
            [(1656,808,958),(1656,815,959),(1657,821,960),(1658,823,961)],
            [(1674,808,958),(1674,816,959),(1674,822,960),(1674,825,961)],
            [(1693,809,958),(1694,816,959),(1695,823,960),(1696,828,961)],
            [(1696,811,958),(1696,817,959),(1696,825,960),(1696,835,961)]])
        # Step out behind the door-mounted bulb along the key cylinder.
        rows=[]
        for z,x,y,u,v in ((959,1696,862,1701,879),(993,1695,861,1701,879),
                (1032,1694,863,1703,877),(1075,1693,861,1705,873),
                (1110,1698,858,1707,865),(1133,1698,843,1708,855),
                (1152,1698,837,1709,845)):
            rows.append([(x-.12,y-3,z),(x,y,z),(x+.4,v-1,z),(x+1.6,v,z),(u,v,z)])
        fold('key cylinder return',rows)
    else:
        # Rounded return under the child protector, above the plunger.
        fold('arch return lip',[
             [(2429,860,844),(2454,859,848),(2459,861,852),(2465,865,855)],
             [(2457,861,843),(2466,854,854),(2478,858,858),(2488,865,861)],
             [(2483,861,831),(2488,850,856),(2500,851,862),(2514,864,866)],
             [(2505,861,846),(2509,849,860),(2524,845,865),(2533,857,871)],
             [(2518,861,854),(2527,849,863),(2539,845,872),(2542,855,875)],
             [(2526,861,858),(2534,852,861),(2549,845,866),(2559,852,876)],
             [(2538,861,857),(2548,855,858),(2558,845,864),(2560,852,876)]])



def folding(nm):
    from lc_mat import PAINT
    rear=nm=='Rear'
    path,u,v=track(nm)
    # Continuous backing land for the bulb. The window portion comes
    # back to the existing upper sash, the lower portion steps out to
    # the lower pressing and the lower catch pocket.
    rise=1.14+.26*smooth(1226,1285,path[:,2])
    land=np.stack([path+u*a+v*b for a,b in [(-.65,rise[:,None]),(-.56,1.01),
                    (.53,1.01),(.67,rise[:,None])]],axis=1)
    loft('seal retainer',np.concatenate((land,land[:1])),FELT,G,caps=False,closed=False,mirror=True,sharp=49)
    # Coordinates of each sidewall section from the inboard service
    # stamping to the return at the door-mounted weatherstrip.
    def sidewall(name,rows):
        lines=[]
        for row in rows:
            z,*pairs=row
            path=[]
            for (a,b),(c,d) in zip(pairs,pairs[1:]):
                if not path:path.append((a,b,z))
                path.append((.10*a+.90*c,.10*b+.90*d,z))
                path.append((c,d,z))
            lines.append(path)
        return loft(name,lines,PAINT,G,caps=False,closed=False,mirror=True,sharp=53)
    if rear:
        arc=[
            (567,(2220,862),(2241,862),(2252,863),(2273,865)),
            (589,(2220,847),(2243,849),(2261,858),(2281,867)),
            (616,(2225,847),(2268,849),(2290,854),(2303,874)),
            (652,(2261,824),(2292,831),(2309,852),(2320,883)),
            (694,(2288,827),(2316,833),(2330,856),(2346,887)),
            (746,(2344,845),(2354,851),(2368,862),(2372,891)),
            (796,(2382,858),(2386,862),(2392,875),(2396,890)),
            (833,(2414,858),(2419,864),(2424,877),(2428,891)),
            (855,(2437,860),(2444,864),(2449,876),(2454,891)),
            (862,(2454,858),(2457,869),(2461,878),(2466,898)),
            (868,(2474,855),(2477,861),(2478,875),(2478,882))]
        head=[
            (998,(2544,835),(2588,840),(2626,846),(2625,869)),
            (1016,(2530,832),(2584,837),(2622,846),(2624,869)),
            (1038,(2534,827),(2584,832),(2618,838),(2622,868)),
            (1066,(2543,825),(2585,828),(2613,838),(2621,864)),
            (1103,(2552,821),(2584,823),(2608,835),(2620,863)),
            (1146,(2559,799),(2586,806),(2607,814),(2610,847)),
            (1183,(2574,803),(2585,804),(2597,809),(2601,825)),
            (1206,(2578,799),(2587,800),(2595,801),(2599,807))]
    else:
        arc=[
            (562,(1490,861),(1534,861),(1548,864),(1567,866)),
            (586,(1490,850),(1552,852),(1581,857),(1602,867)),
            (617,(1570,819),(1590,820),(1614,836),(1623,867)),
            (657,(1581,821),(1623,821),(1641,838),(1648,870)),
            (716,(1610,819),(1640,822),(1655,839),(1661,873)),
            (760,(1616,820),(1645,821),(1662,834),(1668,875)),
            (794,(1618,817),(1652,818),(1668,834),(1674,873)),
            (817,(1618,814),(1659,814),(1676,824),(1681,871)),
            (829,(1618,814),(1675,814),(1685,817),(1689,867))]
        head=[
            (959,(1656,822),(1668,824),(1696,826),(1696,862)),
            (993,(1655,825),(1667,826),(1695,830),(1695,861)),
            (1032,(1654,822),(1668,828),(1687,835),(1694,863)),
            (1075,(1657,821),(1667,829),(1686,838),(1693,861)),
            (1110,(1659,817),(1669,819),(1690,836),(1698,858)),
            (1133,(1628,807),(1662,811),(1688,818),(1698,843)),
            (1152,(1635,806),(1662,809),(1682,814),(1698,837)),
            (1181,(1644,806),(1666,809),(1685,816),(1704,829)),
            (1206,(1654,808),(1666,809),(1682,811),(1707,818))]
    sidewall('lock lower return',arc)
    sidewall('lock upper return',head)
    if rear:
        # Rounded contact on the jamb for the C-pillar plunger.
        land=[]
        for z,x,y in ((779,2420,858),(788,2458,858),(801,2479,857),(806,2484,856),
                      (813,2485,856),(820,2485,856),(830,2487,856),(846,2507,856),(859,2526,856)):
            a=float(np.interp(z,[779,795,832,850,859],[2370,2387,2418,2435,2455]))
            b=x-a
            land.append([(a,y+2,z),(a+.52*b,y+3,z),(x-4,y+5,z),(x,y+8,z),
                         (x,y+16,z),(x-2,y+16.6,z),(a+.45*b,y+12,z)])
        loft('switch land',land,PAINT,G,caps=False,closed=False,mirror=True,sharp=51)
    if rear:
        rows=[
          [(2453,859,856),(2459,868,860),(2467,875,864)],
          [(2475,856,855),(2479,867,860),(2487,877,868)],
          [(2501,847,856),(2510,860,863),(2517,880,871)],
          [(2524,844,861),(2529,854,866),(2538,884,879)],
          [(2539,844,868),(2541,852,869),(2547,881,873)],
          [(2558,846,877),(2558,852,866),(2560,881,860)],
          [(2592,846,877),(2592,851,870),(2592,877,866)],
          [(2610,846,877),(2611,856,878),(2613,877,883)],
          [(2625,847,877),(2625,862,880),(2625,882,889)]]
        # Curl around the leading edge of the child protector.
        loft('arch pocket',rows,PAINT,G,closed=False,caps=False,mirror=True,sharp=58)
    # The bottom of the card is plated at the four or two access points.
    # A second fold passes under the scuff plate, inside the bulb.
    rows=[]
    sill=[(1880,661,824,612,855),(1904,646,818,600,864),(1940,644,817,584,864),
          (2155,644,817,584,864),(2204,646,818,596,864),(2240,654,824,617,866)] if rear else [
          (773,665,818,613,859),(808,650,817,594,858),(851,644,816,584,859),
          (1121,644,816,584,863),(1467,644,817,584,864),(1528,650,819,593,864),(1579,659,820,608,865)]
    for x,h,y,z,reveal in sill:
        rows.append([(x,o,b)for o,b in ((y,h),(y,616 if z<600 else z+10),
             (y+1,z+6),(y+4,z+.28),(841,z+.28),(846,z-5),(reveal-3,z-19),(reveal,z-21))])
    loft('sill return',rows,PAINT,G,closed=False,caps=False,mirror=True,sharp=44)
    for x in ([1946,2152] if rear else [873,1058,1264,1464]):
        tube('lower screw seat',[(x,827,z)for z in (582.15,582.38,584.14,584.27)],
             [5.6,6,6,7],PAINT,G,14,True)
    # Bridge the narrow upright between the hinge reinforcing plate
    # and inner flange without closing the oval opening for the check.
    if rear:
        lead=[(605,(1830,825),(1826,827),(1828,836)),
              (689,(1830,825),(1827,824),(1827,835)),
              (911,(1830,825),(1827,824),(1827,836)),
              (1040,(1830,825),(1827,824),(1827,836)),
              (1082,(1831,825),(1826,824),(1826,834)),
              (1112,(1838,813),(1817,821),(1807,840)),
              (1148,(1834,802),(1807,818),(1801,847)),
              (1186,(1825,802),(1794,814),(1789,824))]
    else:
        lead=[(605,(766,822),(757,827),(754,839)),
              (667,(761,815),(751,816),(750,824)),
              (718,(759,817),(749,813),(749,824)),
              (932,(758,815),(749,813),(749,824)),
              (1044,(761,816),(749,815),(749,823)),
              (1086,(760,812),(742,809),(735,829)),
              (1114,(756,803),(729,802),(716,812)),
              (1156,(769,798),(735,804),(718,821)),
              (1195,(764,800),(740,808),(729,810))]
    sidewall('hinge return',lead)


# EM0011U, Interior Light sheets 4 & 6, BodyL-P1. Each of the four
# grounded plungers has one circuit and one mounting bolt. The short
# red tails below are deliberately separate from the moving leaf loom.
# This is the fitted, depressed boot. No inferred actuator travel.
PLUNGER={'Front':(1683.52,851,777),'Rear':(2500.35,870,810)}
def opening(nm,objects):
    from lc_gate_shell import passage
    import lc_checks as jc
    from lc_mat import PAINT
    x,y,z=PLUNGER[nm]
    rear=nm=='Rear'
    if rear:
        for i,o in enumerate(objects):
            passage(o,(2554,844*(-1 if i else 1),810),(8,7),4,lateral=True)
    else:
        # Carry the folded panel from the striker landing inward
        # to the body-side weatherstrip. The lower seat belt bracket,
        # striker and switch plugs stay on separate lands.
        front=objects[0].data.vertices
        rows=[]
        for v in list(front)[3*(len(front)//4):]:
            u,a,h=v.co*1000
            if a<1640 or not 548<h<1110:continue
            lip=804.6
            if u<lip+.5:continue
            b=1696+(h-699)*.0132
            b-=3.4*smooth(650,685,h)*(1-smooth(776,815,h))
            w=float(smooth(549,615,h)*(1-smooth(1048,1111,h)))
            lip=u-w*(u-lip)
            rows.append([(a,u,h),(a,lip+.32*(u-lip),h),
                         (a-.3*w,lip+.23*(u-lip),h),
                         (a-1.3*w,lip+.11*(u-lip),h),
                         (a-2.6*w,lip,h),(a+w*(b-2.4-a),lip,h)])
        loft('striker return',rows,PAINT,G,caps=False,closed=False,mirror=True)
        for i,o in enumerate(objects):
            passage(o,(1699,y*(-1 if i else 1),z),(10,10),7)
    # Formed land with a large opening behind the rubber cover and
    # a small bolt hole below. Keep it part of the welded post.
    edge=jc.radiused(y-12,y+12,z-31,z+12,8)
    jc.plate('jamb switch pad',edge,[jc.circle(y,z,8.15,20),jc.circle(y,z-18,3.4,14)],
             x+.15,1.32,PAINT)
    jc.wheel('weld nut',(x,y,z-18),jc.X,1.52,6,3.55,5.9,SATIN,6)
    # Taper the outer edge of the pressing into the pillar web.
    rows=[]
    for a,w in ((x+1.49,0),(x+3.5,.38),(x+7,1.8),(x+10,3.4),
                ((2533 if rear else 1698.55),(5 if rear else 4))):
        # On the rear post the wheelhouse rises under the switch.
        lift=9*float(smooth(2510,2533,a)) if rear else 0
        rows.append([(a,y+(u-y)*(1+w/12),z-9.5+(h-z+9.5)*(1+w/21.5)+lift*smooth(0,18,z-h))
                     for u,h in edge])
    loft('jamb switch recess',rows,PAINT,G,caps=False,mirror=True)
    if rear:
        arch_land(rows[-1])
        middle_post()
    else:
        front_post()

def jamb_face(name,rows):
    from lc_mat import PAINT
    loft(name,rows,PAINT,G,caps=False,closed=False,mirror=True,sharp=52)

def arch_land(switch_edge):
    # Transverse sections from the inboard flange, around the switch
    # pocket and striker, to the outside radius of the dogleg.
    # Height, web, inboard step, land, shoulder, return, skin, skin depth.
    sections=[
        (527,2355,865,2368,893,2371,2365,922),
        (544,2353,868,2369,893,2371,2369,925),
        (569,2361,866,2378,893,2380,2376,930),
        (591,2373,861,2389,893,2392,2384,935),
        (615,2391,854,2397,892,2400,2392,940),
        (641,2397,845,2402,890,2410,2405,945),
        (665,2406,844,2411,890,2422,2417,947),
        (689,2417,844,2428,890,2438,2431,948),
        (711,2431,844,2447,890,2453,2446,950),
        (731,2443,844,2460,890,2469,2459,951),
        (748,2458,844,2479,890,2483,2471,951),
        (760,2466,844,2493,890,2495,2481,952),
        (769,2474,844,2512,890,2501,2489,952),
        (779,2483,844,2533,890,2510,2499,952),
        (792,2493,844,2533,890,2523,2511,952),
        (807,2508,844,2533,890,2536,2525,952),
        (820,2523,844,2533,890,2550,2538,952),
        (832,2537,844,2533,890,2564,2553,952),
        (844,2552,844,2559,890,2579,2570,952),
        (852,2562,844,2574,890,2595,2584,952),
        (860,2578,844,2621,890,2610,2603,952),
        (866,2589,844,2640,890,2623,2620,952),
        (872,2601,844,2644,893,2637,2633,952),
        (880,2619,844,2645,896,2655,2648,952),
        (891,2635,844,2645,897,2670,2665,952),
        (901,2648,844,2645,897,2677,2673,952),
        (915,2659,844,2645,897,2682,2676,952),
        (936,2661,845,2645,897,2683,2677,950),
        (954,2660,845,2645,892,2683,2676,944),
        (969,2658,844,2645,886,2682,2676,937),
        (981,2657,844,2645,880,2681,2675,931),
        (994,2656,844,2659,868,2679,2674,924),
        (1015,2654,844,2667,861,2678,2673,914),
        (1047,2648,844,2663,860,2673,2670,905),
        (1083,2644,844,2665,857,2670,2666,900),
        (1118,2639,840,2669,856,2664,2660,893),
        (1145,2643,840,2669,855,2662,2657,885),
        (1171,2651,842,2664,851,2656,2651,878),
        (1196,2654,839,2656,849,2647,2643,860),
        (1217,2648,826,2650,836,2644,2638,850)]
    from lc_lib import pchip
    p=np.asarray(sections)
    zz=np.r_[np.linspace(527,779,64),np.linspace(779,832,14)[1:],
             np.linspace(832,1217,97)[1:]]
    sections=np.c_[zz,pchip(p[:,0],p[:,1:])(zz)]
    # Fair the outer draw along the arch, preserving the rectangular
    # land behind the switch and its wire passage.
    h=sections[:,0]
    c=sections[:,5];e=sections[:,6]
    k=smooth(594,649,h)*(1-smooth(897,950,h))
    c[:]=c*(1-k)+(e+9)*k-2.15*smooth(875,904,h)*(1-smooth(929,955,h))
    for col in (5,6,7):
        line=sections[:,col]
        for i in range(6):
            line[1:-1]=(line[:-2]+2*line[1:-1]+line[2:])*.25
    allrows=[]
    for z,x,y,a,b,c,e,v in sections:
        shoulder=min(850 if z<1150 else y+5,b-5)
        shoulder=max(shoulder,y+1.6)
        w=min(10,(v-b)*.4)
        allrows.append([(x,y-.03,z),(a*.74+x*.26,y+.6,z),(a-.3,shoulder-1.4,z),
            (a,shoulder,z),(a,b,z),(a+.11*(c-a),b+1.6,z),
            (c-.18*(c-a),b+w-1.4,z),(c,b+w,z),
            (c,v-w,z),(e+.37*(c-e),v-1.7,z),(e,v-.4,z)])
    jamb_face('wheel opening flange',[q[:4] for q in allrows])
    jamb_face('wheel opening return',[q[4:] for q in allrows])
    for r in ([q[3:5]for q in allrows if q[0][2]<=779],
              [q[3:5]for q in allrows if q[0][2]>=832]):
        jamb_face('rear striker shoulder',r)
    from lc_mat import PAINT
    import lc_checks as jc
    # Leave the switch recess open to the harness behind the post.
    hole=np.array(switch_edge)[:,1:]
    jc.plate('switch recess return',[(850,779),(890,779),(890,832),(850,832)],
             [hole],switch_edge[0][0],.55,PAINT)

def middle_post():
    # Blend the rear edge of the switch land to the hinge pillar.
    rows=[]
    for z,x,t,b,y in [(559,1696,862,1738,840),(592,1697,862,1747,850),
        (612,1698,861,1758.55,859),
        (674,1695,862,1758.55,859),(697,1694,863,1760,863),(724,1694,866,1766,860),
        (760,1697,868,1771,861),(782,1698,868,1771,861),
        (802,1700,868,1767,855),(831,1712,869,1757,847),
        (853,1714,869,1753,850),(880,1714,869,1753,860),
        (895,1714,869,1758,864),(912,1714,869,1752,864),
        (927,1714,869,1752,864),(949,1714,869,1752,864),(955,1714,869,1752,864),
        (984,1705,864,1752,839),(1023,1704,862,1754,839),
        (1074,1704,855,1748,840),(1100,1709,851,1753,839),
        (1127,1719,846,1764,831)]:
        rows.append([(x,t-2,z),(x+17,t-.35,z),(x+22,t,z),
            (b-7,min(t,y+6),z),(b-2,min(t,y+2),z),(b,y-2,z),
            (b,859 if 880<=z<=955 else 831.8,z)])
    jamb_face('middle post outer return',rows)

def front_post():
    # Return the hinge base behind the removable fender.
    rows=[]
    for z,x,y,h,t in [(535,652,823,637,879),(573,648,819,639,882),
             (602,644,819,638,885),(646,644,819,638,890),(695,644,819,636,895),
             (759,644,819,635,898),(821,645,819,633,900),(865,645,819,632,900),
             (898,650,819,632,901),(938,650,819,632,900),(955,646,819,632,900),
             (1008,646,819,633,897),(1078,649,819,636,891),
             (1100,654,819,641,886),(1124,660,819,647,877),(1144,665,819,652,871)]:
        if z==898 or z==938:y=853;x=655
        rows.append([(x-1,y-.9,z),(x,y+1,z),(x-.5,y+3,z),
            (h+1,t-14,z),(h,t-7,z),(h,t,z)])
    jamb_face('fender return',rows)
    rows=[]
    for z,x,b,y in ((566,689,724,807),(619,689,726,818),(633,689,726,822),
                     (649,689,726,818),(720,687,717,801),
                     (828,680,714,800),(878,678,714,800),(943,677,714,800),
                     (1019,681,714,800),(1058,685,711,799),(1078,688,708,797)):
        rows.append([(x-4,818,z),(x,817,z),(x+2,815,z),
                     (x+3,y+3,z),(x+6,y,z),(b-3,y,z),
                     (b-1,y-1,z),(b,y-3,z),(b,784,z)])
    jamb_face('kick panel flange',rows)

def switch(nm):
    from lc_lib import bolt
    import lc_checks as jc
    x,y,z=PLUNGER[nm]
    rear=nm=='Rear'
    with part(nm+' door courtesy switch','Body electrical','estimated',30,'bolt','',(-1,0,0)):
        jc.plate('switch ground',jc.radiused(y-10.5,y+10.5,z-28,z+10.5,9),
                 [jc.circle(y,z-18,3.3,16)],x-2.6,2.65,BLACK)
        bolt((x-2.68,y,z-18),5.5,'x',-1,G,STEEL,'Bolt',True)
        tube('shank',[(x-2.48,y,z-18),(x+9,y,z-18)],2.9,STEEL,G,10,True)
        profile=[(2.56,9.47),(3.37,9.96),(4.24,9.96),(4.57,9.31),(5.2,8.05),
                 (6.18,8.04),(6.65,9.17),(7.62,9.27),(8.28,8.78),
                 (10.48,6.3),(12.49,4.54),(13.66,4.31),(14.3,3.85),(14.7,2.8)]
        tube('plunger boot',[(x-d,y,z) for d,r in profile],[r for d,r in profile],SEAL,G,18,True)
        tube('plunger sleeve',[(x+d,y,z)for d in (0,6,7,13,14)],
             [7.68,7.68,6.71,6.71,6.18],BLACK,G,16,True)
        box('terminal shroud',(x+13.7,y-6,z-5.6),(x+19.6,y+6,z+5.6),BLACK,G,.88,True)

SHELL=mat('Jamb switch connector',(203,199,181),0,.49)
SIGNAL=mat('Red insulation',(154,32,26),0,.42)
TRACER=[mat('Yellow wire tracer',(234,178,33)),BLACK,mat('Blue wire tracer',(35,73,149)),mat('Green wire tracer',(40,120,71))]
N={}
SEG=[]
for k,(nm,node,sg) in enumerate((('Front','BPL',1),('Front','BPR',-1),('Rear','JC22',1),('Rear','RQSill',-1))):
    x,y,z=PLUNGER[nm]
    code='D'+str(k+14)
    N[code]=(x+30.3,sg*y,z)
    if nm=='Front':
        path=[(1787,752,605),(1786,772,608),(1772,792,633),(1761,803,685),
              (1760,813,709),(1757.6,825,717),(1753,841,731),(1761,851,762),(1753,851,777)]
    else:
        path=[(2460,736,782),(2499,772,798),(2534,800,809),
               (2554,829,810),(2554,857,810),(2552,870,810),(2546,870,810)]
    SEG.append(('Floor No.'+('1' if sg>0 else '2')+' wire',2.35,node,[(a,sg*b,c)for a,b,c in path],code))

def wiring(nodes,segments):
    nodes.update(N)
    nodes["RQSill"]=(2438,-689,775.5)
    segments.extend(SEG)

def terminals(n):
    for i,(wire,r,a,p,code) in enumerate(SEG):
        if wire!=n:continue
        x,y,z=N[code]
        box(code+' 1P',(x-10.54,y-5.46,z-4.76),(x,y+5.46,z+4.76),SHELL,G,.64)
        box(code+' catch',(x-9.94,y-2.7,z+4.6),(x-1.21,y+2.7,z+6.1),SHELL,G,.47)
        for d in (-8,-5):
            box(code+' rib',(x+d,y-5.94,z-4),(x+d+.86,y+5.94,z+4),SHELL,G,.27)
        tube('red single core',[(x+.1,y,z),(x+13.35,y,z)],1.02,SIGNAL,G,10)
        tube('tracer',[(x+.13,y,z+.94),(x+13.31,y,z+.94)],.21,TRACER[i],G,6)






def flange_rows(ob,count=4):
    v=ob.data.vertices
    co=np.empty(len(v)*3,np.float32)
    v.foreach_get('co',co)
    return co.reshape(count,-1,3)*1000.


def round_web(ob):
    # An inward parallel curve doubles back when the turn radius of
    # the painted skin is less than its inset. Ease those tight returns
    # before fitting the U-channel. Leave the hinge pads undisturbed.
    grid=flange_rows(ob)
    y,x,z=grid[1].T
    def blend(v):return (np.roll(v,1,0)+2*v+np.roll(v,-1,0))*.25
    edge=grid[1,:,1:]
    a=edge-np.roll(edge,1,0)
    a/=np.maximum(.01,np.linalg.norm(a,axis=1,keepdims=True))
    corner=np.clip((np.linalg.norm(a-np.roll(a,-1,0),axis=1)-.08)*5,0,1)
    corner*=1-smooth(550,618,z)+smooth(1210,1370,z)
    weight=np.maximum.reduce([np.roll(corner,j) for j in range(-6,7)])
    for j in range(3):weight=blend(weight)
    for j in (2,3):
        avg=grid[j]
        for i in range(20):avg=blend(avg)
        grid[j]+=weight[:,None]*(avg-grid[j])
    ob.data.vertices.foreach_set('co',(.001*grid).astype(np.float32).ravel())
    ob.data.update()
    return grid


def seat(ob,jamb):
    # The channel grips the bent edge of the body pressing. Rebuild it
    # after the local reliefs for hinges, strikers and harness grommets.
    # The rubber bulb is compressed between the frame and door at closure.
    rows=flange_rows(ob,7)
    def length(a):return np.linalg.norm(a,axis=-1)[:,None]
    def unit(a):return a/np.maximum(.001,length(a))
    foot=jamb[3]
    web=jamb[2]-foot
    bottom=(rows[1]+rows[2])*.5
    normal=np.broadcast_to([np.sign(foot[0,0]),0,0],web.shape)
    across=(web*normal).sum(axis=-1)[:,None]
    align=smooth(5,18,across)
    out=unit(normal+align*(unit(web)-normal))
    along=np.roll(foot,-1,0)-np.roll(foot,1,0)
    # Recompute the channel width normal to the smoothed edge.
    raw=unit(rows[2]-rows[1])
    wide=unit(np.cross(out,unit(along)))
    wide*=np.where((raw*wide).sum(axis=-1)[:,None]>0,1,-1)
    wide=unit(.15*raw+.85*wide)
    wide=unit(wide-out*(out*wide).sum(axis=-1)[:,None])
    # Limit the leg lengths under a hinge. Use the original compressed
    # section wherever a latch land has rolled the web completely flat.
    # A collapsed web has the seal pushed up against its inner face.
    # Follow the edge through the compressed region along the rear arch.
    amount=1-smooth(14,29,length(foot-bottom))
    amount=np.maximum(amount,1-smooth(5,18,across))
    amount=np.maximum(amount,np.maximum(smooth(1830,2050,foot[:,1,None]),smooth(1410,1630,foot[:,2,None])))
    inboard=(1-smooth(1,9,across))
    foot=foot-inboard*normal*10
    mid=foot-4.8*out
    top=foot+np.clip(across-6,1,18)*out
    new=[top-3.75*wide,mid-3.75*wide,mid+3.75*wide,top+3.75*wide]
    h=np.clip((across-6)/40,.18,1)
    new.extend([top+9.5*wide+h*5*out,top+9.5*wide+h*16*out,
                top+4*wide+h*19.5*out])
    # The leading return under the roof grip has less space between
    # the headlining and flange. Taper the inboard heel of the channel.
    x,z=foot[:,1:2],foot[:,2:3]
    pinch=smooth(1190,1250,x)*(1-smooth(1296,1335,x))*smooth(1480,1580,z)
    new[1]+=pinch*(2.1*out+1.35*wide)
    new[2]+=pinch*(2.1*out-1.35*wide)
    for section in new[:4]:section[:,2:3]-=pinch*2.3
    rows+=amount*(np.array(new)-rows)
    ob.data.vertices.foreach_set('co',(.001*rows).astype(np.float32).ravel())
    ob.data.update()
