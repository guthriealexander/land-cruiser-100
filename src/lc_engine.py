"""2UZ-FE engine. Shapes scaled from Toyota NCF147E section drawings (0.96 mm per pixel) and the drive belt drawing (1.15 mm per pixel);
the two scales are fixed by the published 105.5 mm bore pitch and agree on the fan centre height within 1 mm.
Those drawings show the engine before variable valve timing (VVT-i). The parts of the 2006 US engine with VVT-i (lc_vvti, intake manifold, timing pulleys)
come from the section drawings in Toyota's 2005 4Runner New Features (1.04 mm per pixel, same bore pitch) and the 2005 Tundra New Features."""
from lc_panels import *
from lc_lib import part, lathe_v, lathe_x, bolt, pipe, cut
from lc_mat import mat as newmat
TAU = 2*math.pi; G = 'Engine'; CZ = 660.0; ENDX = 243.0; Q = math.sqrt(.5)
CAST = newmat('Cast iron', (74,76,78), .6, .6); ALU = newmat('Cast aluminum', (150,152,154), .85, .45); COVER = newmat('Engine cover', (38,39,41), 0, .5); VCOVER = newmat('Engine cover silver', (184,185,182), .55, .42); BADGE = newmat('Engine badge red', (168,26,32), .1, .45); HOSE = newmat('Hose', (22,22,23), 0, .7); COPPER = newmat('Connector', (60,62,66), 0, .5); BOLT = newmat('Zinc bolt', (168,164,150), .9, .35); YEL = newmat('Yellow cap', (206,160,30), 0, .5); PLASTIC = newmat('Molded plastic', (34,35,37), 0, .55); WHITE = newmat('Reservoir', (206,204,190), 0, .4, 0, .25)
EX = lambda p: 40+(p-650)*.96; EZ = lambda p: CZ+(560-p)*.96; BY = lambda p: (p-2197)*1.15; BZ = lambda p: CZ+(492-p)*1.15
CYL = [EX(p) for p in (413, 523, 633, 743)]; OFF = {1: -10.5, -1: 10.5}; SIDE_ = {1: 'L', -1: 'R'}
OILC = (CYL[0]+53+OFF[1],319.)
def BK(s, x, u, v): return np.array([x+OFF[s], s*Q*(u+v), CZ+Q*(u-v)])
def bank(name, s, st, mat): return loft(name, [[BK(s, x, u, v) for u, v in p] for x, p in st], mat, G)
def rr(u0, u1, v0, v1, r): 
    P = []
    for cu, cv, t0 in ((u1-r,v1-r,0),(u0+r,v1-r,math.pi/2),(u0+r,v0+r,math.pi),(u1-r,v0+r,1.5*math.pi)):
        for k in range(5): t = t0+k*math.pi/8; P.append((cu+r*math.cos(t), cv+r*math.sin(t)))
    return P
def cyl_x(n, y, z, x0, x1, r, m, seg=36): return lathe_x(n, (0, y, z), [(.1,x0),(r,x0),(r,x1),(.1,x1)], m, G, seg)
def pulley(n, y, z, r, x0, x1, m=STEEL, rib=True):
    pr = [(.1,x0+4),(r*.45,x0+4),(r*.5,x0+10),(r*.84,x0+10),(r*.9,x0),(r,x0)]; k = 6 if rib else 1
    if rib:
        for i in range(k): a = x0+2+i*(x1-x0-4)/k; b = (x1-x0-4)/k; pr += [(r,a),(r-3,a+b*.5),(r,a+b)]
    pr += [(r,x1),(.1,x1)]; return lathe_x(n, (0, y, z), pr, m, G, 48)
def timing_ring(n, y, z, T, ri, x0, x1):
    """pulley for a toothed belt with 8 mm pitch, T teeth"""
    ro = T*8/TAU-.6; loft(n, [[(x, y+r*math.sin(w), z+r*math.cos(w)) for k in range(T) for r, w in ((ro,(k-.27)*TAU/T),(ro,(k+.27)*TAU/T),(ro-3.2,(k+.36)*TAU/T),(ro-3.2,(k+.64)*TAU/T))] for x in (x0, x1)], STEEL, G); lathe_x('rim', (0, y, z), [(ro-4,x1),(ro+3,x1),(ro+3,x1+1.6),(ro-4,x1+1.6),(ro-4,x1)], STEEL, G, 48)
    cut(lathe_x('cutter', (0, y, z), [(.1,x0-9),(ri,x0-9),(ri,x1+9),(.1,x1+9)], STEEL, G, 48))
def belt_path(C):
    """tangent path round circles (y, z, r, sign) in order"""
    n = len(C); T = []
    for i in range(n):
        a, b = C[i], C[(i+1) % n]; d = np.array([b[0]-a[0], b[1]-a[1]]); L = np.linalg.norm(d); w = a[3]*a[2]-b[3]*b[2]; al = math.atan2(d[1], d[0]); be = math.acos(max(-1, min(1, w/L)))
        t = al+be; nrm = np.array([math.cos(t), math.sin(t)]); T.append((np.array(a[:2])+nrm*a[2]*a[3], np.array(b[:2])+nrm*b[2]*b[3]))
    P = []
    for i in range(n):
        c = C[i]; p, q = T[i-1][1], T[i][0]; a0, a1 = (math.atan2(*(v-np.array(c[:2]))[::-1]) for v in (p, q)); da = (a1-a0) % TAU
        if c[3] > 0: da -= TAU
        if abs(da) > TAU-.02: da = 0
        m = max(3, int(abs(da)*c[2]/6)); P += [np.array(c[:2])+c[2]*np.array([math.cos(a0+da*k/m), math.sin(a0+da*k/m)]) for k in range(m+1)]
    return np.array(P)
def ribbon(n, P, x0, x1, t, m):
    p = np.asarray(P); e = np.roll(p, -1, 0)-np.roll(p, 1, 0); e /= np.linalg.norm(e, axis=1, keepdims=True); nn = np.c_[-e[:, 1], e[:, 0]]*t/2; R = [[(x0,*(a+b)),(x1,*(a+b)),(x1,*(a-b)),(x0,*(a-b))] for a, b in zip(p, nn)]
    R.append(R[0]); return loft(n, R, m, G, caps=False)
def long_block():
    import lc_heads as heads
    import lc_ignition as ignition
    with part('Cylinder block', 'Engine', 'traced', 40, '', '', (0, 0, -1)):
        pr = [(-128,-62),(128,-62),(150,18),(222,116),(118,221),(0,108),(-118,221),(-222,116),(-150,18)]; block_shell=loft('b', [[(x, y, CZ+z) for y, z in pr] for x in (EX(345), EX(352), EX(850), EX(858))], CAST, G)
        for s in (1, -1):
            for k, x in enumerate(CYL): p = BK(s, x+52, 120, 106); tube('rib', [BK(s, x+52, 60, 92), BK(s, x+52, 225, 74)], 6, CAST, G, 6); lathe_x('plug', BK(s, x, 150, 78), [(.1,-3),(1,-3)], CAST, G, 6)
        cut(lathe_x('cutter', (0, 0, CZ), [(.1,-260),(34.3,-260),(34.3,-242),(92,-242),(92,230),(50.5,230),(50.5,247),(.1,247)], CAST, G, 48))          # crankcase and cylinder bores
        for s in (1, -1):
            for x in CYL: q = np.linspace(0, TAU, 48, endpoint=False); cut(loft('cutter', [[tuple(BK(s, x+47.3*math.cos(t), u, 47.3*math.sin(t))) for t in q] for u in (52, 250)], CAST, G))
        import lc_vvti
        lc_vvti.jet_seats()
        import lc_alternator
        lc_alternator.front_relief()
        import lc_compressor
        lc_compressor.front_relief()
        import lc_cooling
        lc_cooling.cooler_return_union()
        import lc_bell
        lc_bell.register(block_shell)
        lc_bell.engine_front()
        # Machined rear bolt seats on the bell. The two bolts enter
        # from the transmission side (RM00000188L000X, step 19).
        for y in (-39,39):
            lathe_x('starter boss',(0,y,833),[(5.4,217.09),(12,217.09),(12,242.92),
                    (5.4,242.92),(5.4,217.09)],CAST,G,20)
            box('mounting boss',(221,y-7,840),(242.9,y+7,852),CAST,G,2)
        # The water bypass pipe bracket sits on a flat pad above the
        # right bank. Keep the hose and wire clip clear of the deck.
        lathe_v('pipe bracket boss',(175,-99,874),[(4.43,-18),(8.65,-18),
              (8.65,-.1),(4.43,-.1),(4.43,-18)],CAST,G,20)
        # Flat pads, cast spine and core plugs visible between the
        # heads in the 2007 US VVT-i teardown (IH8MUD, page 5).
        from lc_elec import KN
        for p in KN:
            lathe_v('sensor pad',p,[(4,-39),(13,-39),(13,-4),(11,-2),
                      (11,0),(4,0),(4,-39)],CAST,G,22)
            lathe_v('seat',p,[(4,-.7),(11,-.7),(11,-.06),(4,-.06)],ALU,G,24)
        loft('valley', [[(x,y,z) for y,z in ((-63,826),(-44,804),
             (-36,799),(36,799),(44,804),(63,826),(36,788),(-36,788))]
             for x in (-217,116)],CAST,G)
        box('ridge',(-219,-4,796),(106,4,804),CAST,G,2)
        for x in (-188,-116,-93,21,96):
            tube('rib',[(x,-52,815),(x,-36,801),(x,0,801),(x,36,801),(x,52,815)],3.2,CAST,G,8)
        for x,y in ((-70,-25),(-6,26),(70,22)):
            lathe_v('plug land',(x,y,799),[(.1,-2),(18,-2),(15,4),(13,4),
                    (12,1.8),(.1,1.8)],CAST,G,22)
            lathe_v('core plug',(x,y,799),[(.1,1.6),(12,1.6),(11,2.7),(.1,2.7)],BOLT,G,22)
        import lc_cast_pan
        lc_cast_pan.block_seats()
        import lc_engine_mount as mounts
        mounts.block()
    lc_bell.rear_seal()
    lc_bell.inspection_cover()
    import lc_lube
    lc_cast_pan.upper()
    lc_lube.sump(EX,EZ,BOLT)
    lc_lube.spin_on()
    for s in (1, -1):
        L = SIDE_[s]; x0, x1 = CYL[0]-(60 if s > 0 else 81), CYL[3]+62          # both heads end at the same plane in front
        with part(f'Cylinder head {L}', 'Engine', 'traced', 40, '10 bolts', '40, then 90 degrees twice', (0, s*Q, Q), f'Cylinder head cover {L}; Cylinder head bolt set {L}; Intake manifold'):
            bank('h', s, [(x, rr(240.84,352,-94,94,8)) for x in (x0, x1)], ALU)
            cut(bank('cutter', s, [(x, rr(250,360,-82,82,6)) for x in (x0+8, x1-8)], ALU))
            heads.bores(s,x0,x1)
            ignition.head_seats(s)
            from lc_vvti import screen_seat
            screen_seat(s)
            import lc_camdrive
            lc_camdrive.saddle(s,False)
            import lc_plenum
            lc_plenum.head_holes(s)
            if s<0:
                import lc_steering
                lc_steering.pump_seats()
        heads.gasket(s,x0,x1)
        heads.bolts(s)
        heads.cover_parts(s,x0,x1)
        with part(f'Cylinder head cover {L}', 'Engine', 'traced', 40, '9 bolts and seal washers', '6.0', (0, s*Q, Q), f'Cylinder head cover fasteners {L}; Ignition coils {L}; V-bank cover'+('; Oil filler cap housing' if s==1 else '')):
            bank('c', s, [(x0+.1, rr(352,412,-84,84,18)), (x0+8, rr(352,428,-92,92,26)), (x1-8, rr(352,428,-92,92,26)), (x1-2, rr(352,412,-84,84,18))], ALU); cut(bank('cutter', s, [(x0+1.98, rr(337,408,-82,82,6)), (x0+12, rr(340,420,-85,85,20)), (x1-15, rr(340,420,-85,85,20)), (x1-9, rr(340,404,-78,78,14))], ALU))
            ignition.cover_seats(s)
            for v, r, xe in ((-30.9, 38.7, x0+OFF[s]+17), (30.9, 17.8, x0+OFF[s]+17)): c = BK(s, 0, 349.7, v); cut(lathe_x('cutter', (0, c[1], c[2]), [(.1,-380),(r,-380),(r,xe),(.1,xe)], ALU, G, 48))      # openings for the camshafts
            heads.cover_trim(s,x0,x1)
            import lc_vent
            lc_vent.seat(s)
        import lc_manifolds as ma
        ma.under_head(s)
        ignition.bank_parts(s,L)
        mounts.mount(s)
def intake():
    with part('Intake manifold', 'Intake', 'traced', 40, '6 bolts, 4 nuts', '18', (0, 0, 1), 'V-bank cover; Throttle body; Intake air connector'):
        import lc_plenum
        lc_plenum.plenum()
        import lc_vcover
        lc_vcover.bosses()
        import lc_evap
        lc_evap.plenum()
        import lc_vent
        lc_vent.manifold()
    lc_vent.hoses()
    import lc_inlet
    lc_inlet.throttle()
    lc_vcover.pieces()
    lc_vcover.cover()
def front():
    import lc_timing as timing
    with part('Timing belt cover No.1','Engine','estimated',35,'4 bolts','7.5',(-1,0,0),'Crankshaft pulley'):
        timing.cover_front()
    with part('Timing belt cover No.2','Engine','estimated',40,out=(-1,0,0),
              move='Drive belt idler pulley; Timing belt cover No.3'):
        timing.middle_cover()
    timing.upper_covers()
    timing.drive()
    # accessory drive, centres and radii from the belt drawing
    x0, x1 = EX(204), EX(232); K = dict(crank=(2197,492,72), ac=(2383,455,59), idler=(2218,292,39), ps=(1955,381,66), alt=(2015,470,29), tens=(2078,388,56), fan=(2252,378,59)); c = {k: (BY(a), BZ(b), r) for k, (a, b, r) in K.items()}
    with part('Crankshaft pulley','Engine','traced',40,'1 bolt','245',(-1,0,0),'Drive belt'):
        pulley('p',0,CZ,72,x0-8,x1+4,CAST)
        cut(lathe_x('cutter',(0,0,CZ),[(.1,x0-16),(19.1,x0-16),(19.1,x1+9),(.1,x1+9)],CAST,G,42))
        timing.ring((0,CZ),'damper hub',x1+3.3,-335.28,19.2,25,CAST)
        bolt((x0-6,0,CZ),22,'x',-1,G,BOLT)
    with part('Drive belt', 'Engine', 'traced', 40, 'turn the tensioner to release', '', (-1, 0, 0), 'Fan shroud'): ribbon('db', belt_path([c[k][:2]+(c[k][2]+1.5, sg) for k, sg in (('idler',1),('ac',1),('fan',-1),('crank',1),('tens',-1),('alt',1),('ps',1))]), x0+2, x1-2, 4.5, RUBBER)
    import lc_fan as coolingfan
    coolingfan.idler(*c['idler'][:2],x0,x1)
    with part('Drive belt tensioner', 'Engine', 'traced', 40, '1 bolt, 2 nuts', '16', (-1, 0, 0), 'Drive belt'): pulley('p', *c['tens'][:2], 56, x0, x1, BLACK, False); bolt((x0+4, *c['tens'][:2]), 12, 'x', -1, G, BOLT); y, z = c['tens'][:2]; tube('arm', [(x1+8,y,z),(x1+8,y+48,z-34)], 20, ALU, G, 14)
    y, z = c['fan'][:2]
    coolingfan.make(y,z,x0,x1)
    import lc_alternator
    lc_alternator.build(*c['alt'][:2],x0,x1)
    import lc_lube
    lc_lube.dipstick()
    import lc_heads
    lc_heads.filler()
    import lc_starter
    lc_starter.motor()
SECTIONS = [long_block, intake, front]
if __name__ == '__main__': pass
