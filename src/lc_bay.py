"""Engine bay: body structure, cooling, intake, brakes, electrical, fluids, hood hardware.
Fender nuts, cowl centre and radiator holes are Toyota's measured points (lc_points). Component positions are read from
Toyota perspective views (RM970E BE-4, EWD602E p.58), which carry no dimensions, so those are estimates of about 50 mm."""
from lc_engine import *
import lc_points as M
import lc_bay_detail as detail
import lc_radiator as radiator
import lc_underhood as service
import lc_hood
G = 'Engine bay'; Ap, Bp, Cp, Dp = (M.BAY[k] for k in 'ABCD')
BODYG = newmat('Bay paint', (158,161,164), .75, .36); COREM = newmat('Radiator core', (70,72,74), .7, .55); INSUL = newmat('Hood insulator', (34,34,35), 0, .95)
def nutz(x): return float(np.interp(x, [Ap[0], Bp[0], Cp[0]], [Ap[2], Bp[2], Cp[2]]))
def nuty(x): return float(np.interp(x, [Ap[0], Bp[0], Cp[0]], [Ap[1], Bp[1], Cp[1]]))
def fbox(n, c, s, m, b=6, mir=False, grp=G): c, s = np.array(c, float), np.array(s, float)/2; return box(n, c-s, c+s, m, grp, b, mir)
def structure():
    with part('Front fender apron', 'Front body', 'Toyota', 25, 'welded', '', (0, 0, 1)):
        xs = np.linspace(-590, 604, 40); rows = []
        for x in xs: zt = nutz(x); yt = nuty(x); zl = float(np.interp(x, [-240,-130], [838,880])); zo = float(np.interp(x, [-345,-325,-245,-210,140,175,325,345], [640,704,704,808,808,690,690,640])); dy = 34*(1-smooth(-235, -205, x)); rows.append([(x,548-dy,zo),(x,552-dy,max(760,zo+8)),(x,560-dy*.4,zl-10),(x,574,zl),(x,718,zl),(x,734,zl+16),(x,yt-38,zt-62),(x,yt-26,zt-8),(x,yt-20,zt-2),(x,yt+14,zt-2),(x,yt+16,zt-26)])
        service.aprons(nuty,nutz,BODYG)
        import lc_lamps
        lc_lamps.apron(lc_hood.shoulder(service.apron_relief(rows)),BODYG,G)
        import lc_washer_jar
        lc_washer_jar.apron(BODYG)
        lc_hood.body_pads(BODYG,M.SIDE['b'])
        for p in (Ap, Bp, Cp): lathe_v('nut', (p[0], p[1], p[2]), [(3.2,-1),(8,-1),(8,.5),(3.2,.5)], BOLT, G, 14, True)
    with part('Dash panel (firewall)', 'Front body', 'estimated', 30, 'welded', '', (0, 0, 1)):
        service.dash_panel(BODYG)
        service.firewall(BODYG)
        service.wiper_ledge(BODYG)
    with part('Cowl top panel', 'Front body', 'Toyota', 25, 'welded', '', (0, 0, 1)):
        lc_hood.plenum(Dp,BODYG)
    Rh = M.RAD['H']
    with part('Radiator support', 'Front body', 'Toyota', 30, 'welded', '', (-1, 0, 0)):
        top = lambda y: 1066-26*(abs(y)/640)**2
        loft('up', [[(a+78*(abs(y)/640)**2, y, top(y)+b) for a, b in rrect_(-640,-606,-24,10,6)] for y in np.linspace(-640, 640, 31)], BODYG, G)
        # The forward return follows the condenser width, then jogs
        # rearward toward the outboard isolators. This keeps the lip
        # ahead of the upper fin bank and both header tanks.
        def bridge(y):
            z=top(y)
            x=-662+float(np.interp(abs(y),(0,346,355,368,394,408,446),(0,0,1,25,25,31,38)))
            rear=-596+78*(abs(y)/640)**2
            return [(a,y,z+b) for a,b in ((x,-12),(x,11),(rear,11),(rear,8),(x+3,8),(x+3,-12))]
        loft('top plate',[bridge(y) for y in sorted({*np.linspace(-446,446,25),
                    *[s*a for s in (-1,1) for a in (346,355,368,394,408)]})],COVER,G,sharp=30)
        from lc_lib import cut
        from lc_detail import grille_bores
        grille_bores()
        detail.radiator_support(top)
        lower = loft('lo', [[(a, y, b) for a, b in rrect_(-640,-604,712,746,6)] for y in np.linspace(-600, 600, 9)], BODYG, G)
        import lc_mounts
        lc_mounts.lower_tie_access(lower,BODYG)
        # Recesses in the lower tie bar for the headers and receiver.
        # The tie bar remains continuous behind all three cylinders.
        for y,r in ((-342,11.6),(342,11.6),(-369,17.1)):
            cut(tube('recess',[(-647,y,708),(-647,y,750)],r,BODYG,G,28))
        box('post', (-618,398,712), (-575,446,1027), BODYG, G, 5, True)
        lc_lamps.side_return(BODYG,G)
        lc_washer_jar.header(BODYG)
        # Separate passage for the steering and ATF cooler tubes in
        # the RH support. Only cut the return and post on this side.
        from lc_lib import cut
        tool=box('opening', (-645,410,752),(-561,467,821),BODYG,G,8,'R')[0]
        cut(tool)
        lc_hood.tie(BODYG,Rh)
        radiator.body()
    with part('Headlight upper cover','Front body','estimated',40,'','',(0,0,1)):
        lc_lamps.upper_cover(BODYG,G)
    lc_hood.lock_brace(Rh)
    service.latch(BODYG)
def rrect_(a0, a1, b0, b1, r=6):
    from lc_frame import rrect; return rrect(a0, a1, b0, b1, r)
def cooling():
    import lc_front_coolers
    radiator.tank()
    radiator.cap()
    radiator.supports()
    y, z = BY(2252), BZ(378)
    with part('Fan shroud', 'Cooling', 'estimated', 40, '3 bolts', '5', (0, 0, 1), 'Radiator hose, upper'):
        from lc_powertrain import ENGINE
        # Radiator and three fixing ears stay on the body. The fan and
        # clutch stay on the engine. End the moulded throat near mid-blade,
        # with the full swept diameter clear through the rear lip.
        lip=ENGINE-492.
        theta=np.linspace(0,TAU,96,endpoint=False)
        c,s=np.cos(theta),np.sin(theta)
        dirs=np.column_stack((c,s))
        ray=np.minimum((352-np.sign(c)*y)/np.maximum(abs(c),1e-6),
                np.where(s>0,1000-z,z-604)/np.maximum(abs(s),1e-6))
        sq=[y,z]+ray[:,None]*dirs
        # Carry the upper neck relief through the folded front edge.
        for k,(a,b) in enumerate(sq):
            sq[k,1]-=32*smooth(940,993,b)*smooth(246,279,a)*(1-smooth(318,346,a))
            # The lower LH saddle lips over the locating tongue.
            sq[k,1]+=5*(1-smooth(610,645,b))*smooth(213,240,a)*(1-smooth(272,297,a))
        def throat(x,r):
            return np.column_stack((np.full(len(theta),x),[y,z]+r*dirs))
        def skirt(x,inset):
            # Relief for each of the two upper mounting pads.
            station=np.full(len(theta),x,float)
            for a in (-269,250):
                mount=(abs(sq[:,0]-a)<33)&(sq[:,1]>970)
                station[mount]=np.maximum(station[mount],-544.15)
            return np.column_stack((station,sq-inset*dirs))
        # Fold the passenger-side corner forward under the recovery
        # bottle. Both walls follow the clearance behind its inner lug.
        pocket=np.array([smooth(814,875,b)*(1-smooth(-269,-224,a))
                         for a,b in sq])
        def cone(inset):
            base=skirt(-541,inset)
            ring=throat(-505,281-inset)
            row=base+.68*(ring-base)
            row[:,0]+=(-535.-inset*.53-row[:,0])*pocket
            return row
        detail.tiepoints()
        radiator.bottle_support()
        lc_front_coolers.shroud()
        # Close the front return too, to leave solid edges at both
        # neck reliefs. A slightly raised bead stiffens the aft lip.
        loft('sh',[skirt(-545.75,6),skirt(-541,6),cone(5),throat(-505,276),
             throat(lip-2,276),throat(lip,278),throat(lip,283),
             throat(lip-4,283),throat(lip-7,281),throat(-505,281),
             cone(0),skirt(-541,0),skirt(-545.75,0),skirt(-545.75,6)],
             BLACK,G,caps=False,sharp=30)
        # Relief for the lower hose and its retainer. The bottom
        # edge of the shroud slides into saddles on the lower tank.
        cut(tube('neck relief',[(-562,-290,579),(-435,-290,579)],34.4,BLACK,G,36))
        cut(tube('drain relief',[(-555,-93,573),(-510,-93,573)],20,BLACK,G,28))
        for y0 in (-240,255):
            box('keeper',(-545,y0-11,589),(-540,y0+11,614),BLACK,G,1.5)
        # Moulded gussets run out onto the circular barrel, rooted
        # directly in the tapered skirt at their actual ray angles.
        for j in (53,54,87,90):
            radial=np.r_[0,dirs[j]]
            side=np.array([0,-s[j],c[j]])
            rows=[]
            for a,height in ((skirt(-541,0)[j],4),(cone(0)[j],18),
                             (throat(-505,281)[j],22)):
                rows.append([a+side*w+[-2,0,0] if d==0 else
                             a+side*w+[height,0,0]+radial*1.6
                             for w,d in ((-1.7,0),(1.7,0),(1.7,1),(-1.7,1))])
            loft('reinforcement',rows,BLACK,G)
    radiator.bottle()
AB = (-465., -115., -722., -462.)      # air cleaner box: front, rear, right and left side. Rectangular on the 2006 US truck (photos, US owner's manual p. 282)
def air():
    r_ = lambda k, z, r=26: [(a, b, z) for a, b in rrect_(AB[0]+k, AB[1]-k, AB[2]+k, AB[3]-k, max(6, r-k*.4))]; x, z = -300, 1036
    with part('Air cleaner case', 'Intake', 'traced', 40, '3 bolts', '', (0, 0, 1), 'Air cleaner cap'):
        loft('ac', [r_(30,886),r_(22,892),r_(4,970),r_(-9,972),r_(-9,983),r_(6,983),r_(8,970),r_(26,896)], BLACK, G)
        tube('snorkel',[(-382,-706,916),(-386,-724,916),(-386,-735,916)],
             [35,36,36],BLACK,G,24,False,(1.33,.59))
        tube('intake gasket',[(-386,-735,916),(-386,-738,916)],38,RUBBER,G,24,False,(1.33,.59))
        [box('rib', (AB[0]+30+i*42, AB[3]-7, 900), (AB[0]+34+i*42, AB[3]-1, 972), BLACK, G, 1) for i in range(8)]; [box('rib', (AB[0]+1, AB[2]+30+i*40, 900), (AB[0]+7, AB[2]+34+i*40, 972), BLACK, G, 1) for i in range(6)]
    with part('Air cleaner element', 'Intake', 'traced', 40, '', '', (0, 0, 1), 'Air cleaner cap'):
        loft('el', [r_(18,944),r_(18,980)], YEL, G); [box('pleat', (AB[0]+26+i*12, AB[2]+24, 980), (AB[0]+30+i*12, AB[3]-24, 986), YEL, G) for i in range(25)]; loft('rim', [r_(4,983.5),r_(4,991),r_(20,991),r_(20,983.5),r_(4,983.5)], RUBBER, G, caps=False)
    with part('Air cleaner cap', 'Intake', 'traced', 40, '4 clips', '', (0, 0, 1), 'Air flow meter; Intake air connector'):
        loft('cap', [r_(34,1080),r_(22,1076),r_(13,1060),r_(3,996),r_(3,984),r_(-9,984),r_(-9,993),r_(0,995),r_(9,1062),r_(18,1078),r_(32,1085)], BLACK, G)
        detail.clips(AB)
        detail.meter_mount()
    detail.meter()
    import lc_inlet
    lc_inlet.duct()
def brakes():
    y = 330
BAT = (-440, -267, 386, 704)      # battery: front, rear, right and left face
def electrical():
    # US battery: BCI group 27F, 318 x 173 x 227 mm with the posts. The long side runs across the truck, both posts are at the rear edge: positive toward the engine, negative toward the fender.
    # The clamp runs from front to back (US owner's manual p. 282 and 304, EM0011U routing sheet 1)
    X0, X1, Y0, Y1 = BAT; ZB, ZT = 848, 1056; PO, NE = (X1-29, Y0+32), (X1-29, Y1-32); YC = Y0+.53*(Y1-Y0)
    detail.battery(X0,X1,Y0,Y1,ZB,ZT,YC,PO,NE,nuty,nutz)
    with part('Battery tray', 'Charging', 'estimated', 50, 'bolts', '', (0, 0, 1), 'Battery'):
        detail.tray(X0,X1,Y0,Y1,ZB,YC)
    import lc_bay_fuses as fuses
    fuses.main()
    fuses.auxiliary()
    import lc_washer
    lc_washer.horns()
    lc_washer.washer()
    lc_washer.nozzles()
    lc_washer.rearwash()
    lc_washer.wipers()
    import lc_washer_jar
    lc_washer_jar.filler()
HPIV = lc_hood.HPIV
def hood():
    lc_hood.pressing(BODYG,INSUL)
    lc_hood.hinge(BODYG,M.SIDE['b'])
    lc_hood.support()
    lc_hood.cushions()
    lc_hood.front_seals()
    import lc_lamp_edges
    lc_lamp_edges.hood()
    lc_hood.return_lip(BODYG)
SECTIONS = [structure, cooling, air, brakes, electrical, hood]
