"""Chassis and interior. Frame points: Toyota BRM080E page DI-9 (length, half width, height above the sheet's base line).
XF (datum F position) and ZF (height of the base line over the ground) are ESTIMATES. The interior is ESTIMATED from seat and door positions."""
from lc_panels import *
XF, ZF = 1650.0, 318.0
fp3 = lambda f, y, h: (XF-f, y, ZF+h)
FRAME = dict(A=fp3(2276,486,393), B=fp3(1851,292,89), C=fp3(1699,481,544), D=fp3(1454,343,111), E=fp3(1038,609,269), F=fp3(0,673,276), G=fp3(-405,533,68), H=fp3(-594,669,307), I=fp3(-831,312,217), J=fp3(-1352,586,183), K=fp3(-2049,677,356))
def rail(name, pts, w, h, mat, group, mirror=True):
    P = resample(np.array(pts, float), 60, False); loft(name, [[(x, y-w/2, z-h/2), (x, y+w/2, z-h/2), (x, y+w/2, z+h/2), (x, y-w/2, z+h/2)] for x, y, z in P], mat, group, mirror=mirror)
def chassis():
    G = 'Chassis'
    rail('Frame rail', [(-640,470,640),(-300,440,610),(150,430,600),(500,470,545),(800,520,520),(2000,535,520),(2300,520,560),(2700,490,660),(3100,490,660),(3400,520,600),(3790,530,600)], 80, 130, BLACK, G)
    for i, (x, z, w) in enumerate(((-600,620,440),(250,470,400),(1000,520,500),(1750,500,515),(2350,560,500),(3150,640,470),(3760,600,520))): box(f'Frame crossmember {i+1}', (x-45,-w,z-45), (x+45,w,z+45), BLACK, G, 10)
    for k in 'AEFHK':
        x, y, z = FRAME[k]; lathe_v(f'Body mount {k}', (x, y, z-30), [(.1,0),(46,0),(46,18),(34,24),(34,52),(48,58),(48,72),(.1,72)], RUBBER, G); rail(f'Mount bracket {k}', [(x, y+10, z-40), (x+1, y-110, z-45)], 70, 14, BLACK, G) if 0 else box(f'Mount bracket {k}', (x-45, min(y, 480), z-46), (x+45, y+48, z-30), BLACK, G, 4, True)
    # front: double wishbone, torsion bars
    for n, a, b, o, r in (('Lower arm', FRAME['B'], FRAME['D'], (0,700,330), 24), ('Upper arm', (-110,440,700), (130,440,690), (0,655,612), 17)):
        tube(n+' front', [a, o], r, BLACK, G, 10, True); tube(n+' rear', [b, o], r, BLACK, G, 10, True)
    tube('Steering knuckle', [(0,690,330),(0,712,470),(0,660,612)], [34,42,24], DARK, G, 12, True); tube('Front drive shaft', [(0,230,410),(0,720,384)], 20, STEEL, G, 12, True)
    tube('Front differential', [(-20,-230,410),(0,-60,410),(0,60,410),(10,230,410)], [50,120,120,50], DARK, G, 20); tube('Torsion bar', [(190,345,430),(1330,400,500)], 15, STEEL, G, 10, True)
    c = FRAME['C']; tube('Front shock body', [(c[0]+20,585,372),(c[0],500,700)], 27, DARK, G, 14, True); tube('Front shock rod', [(c[0],500,700),c], 9, STEEL, G, 10, True)
    tube('Front stabiliser bar', [(60,700,400),(-190,600,430),(-230,480,430),(-230,-480,430),(-190,-600,430),(60,-700,400)], 14, BLACK, G, 10); tube('Steering rack', [(150,-330,470),(150,330,470)], 32, DARK, G, 14); tube('Tie rod', [(150,330,470),(110,680,420)], 11, STEEL, G, 10, True)
    # rear: solid axle, four links, lateral rod, coils
    tube('Rear axle tube', [(2850,-720,382),(2850,720,382)], 44, BLACK, G, 20); tube('Rear differential', [(2850,-190,382),(2850,-70,382),(2850,70,382),(2850,190,382)], [46,150,150,46], DARK, G, 24)
    g, i, j = FRAME['G'], FRAME['I'], FRAME['J']; tube('Rear lower link', [g, (2850,560,300)], 25, BLACK, G, 12, True); tube('Rear upper link', [i, (2830,330,505)], 21, BLACK, G, 12, True); tube('Rear lateral rod', [j, (2930,-560,440)], 19, BLACK, G, 12)
    t = np.linspace(0, 1, 110); tube('Rear coil spring', np.c_[2850+62*np.cos(t*TAU*6.5), 480+62*np.sin(t*TAU*6.5), 440+215*t], 7.5, DARK, G, 8, True); tube('Rear shock', [(2915,640,330),(2790,430,745)], 27, DARK, G, 14, True)
    # drivetrain and exhaust
    lathe_like = lambda n, a, b, r, m: tube(n, [a, b], r, m, G, 20)
    loft('Engine and oil pan', [[(x, -w, z0), (x, w, z0), (x, w*1.25, 760), (x, 210, 960), (x, -210, 960), (x, -w*1.25, 760)] for x, w, z0 in ((-420,150,520),(-150,160,470),(300,170,480))], DARK, G)
    tube('Transmission', [(300,0,600),(520,0,590),(900,0,575),(1240,0,565)], [190,150,125,110], DARK, G, 20); tube('Transfer case', [(1240,0,565),(1300,60,545),(1500,60,545)], [120,150,90], DARK, G, 18); lathe_like('Rear propeller shaft', (1500,30,540), (2690,0,400), 38, STEEL); lathe_like('Front propeller shaft', (1280,190,520), (110,60,415), 30, STEEL)
    tube('Exhaust front pipe', [(200,-240,560),(700,-270,470),(1200,-300,455),(1600,-330,455)], 30, STEEL, G, 14); tube('Exhaust muffler', [(1600,-330,455),(1640,-330,455),(2180,-350,455),(2220,-350,460)], [30,105,105,30], STEEL, G, 22); tube('Tail pipe', [(2220,-350,460),(2500,-400,560),(2700,-430,700),(3000,-450,700),(3250,-600,560),(3560,-700,480),(3700,-745,470)], 29, STEEL, G, 14)
    box('Fuel tank', (2120,120,420), (2560,470,640), DARK, G, 40); box('Transfer skid plate', (1180,-240,392), (1560,240,400), BLACK, G, 3); box('Engine under cover', (-560,-360,408), (160,360,416), BLACK, G, 3)
    # spare: full size, under the cargo floor
    R = [(230,-108),(258,-118),(318,-130),(366,-122),(388,-104),(394,0),(388,104),(366,122),(318,130),(258,118),(230,108)]; lathe_v('Spare tyre', (3420,0,560), R, RUBBER, G, 72); lathe_v('Spare wheel', (3420,0,560), [(.1,-60),(90,-58),(150,-40),(205,-52),(228,-100),(238,-106),(238,106),(222,100),(200,-20)], ALLOY, G, 72)
    box('Radiator', (-590,-400,560), (-540,400,1010), DARK, G, 6); box('Bumper beam front', (-790,-640,560), (-740,640,720), BLACK, G, 10); box('Bumper beam rear', (3850,-640,520), (3900,640,650), BLACK, G, 10); tube('Tow receiver', [(3780,0,470),(3955,0,470)], 34, BLACK, G, 4)
def lathe_v(name, c, pr, mat, group, seg=32):
    R = np.array([[(c[0]+r*math.cos(t), c[1]+r*math.sin(t), c[2]+d) for r, d in pr] for t in np.linspace(0, TAU, seg, endpoint=False)]); n, m = R.shape[:2]; return mesh(name, R.reshape(-1, 3), [(i*m+j, i*m+j+1, ((i+1) % n)*m+j+1, ((i+1) % n)*m+j) for i in range(n) for j in range(m-1)], mat, group, 30, False, True)
def liners():
    """dark sheets behind panel gaps, wheel houses, floor"""
    G = 'Liners'
    for nm, xc, yi in (('Front', 0, 560), ('Rear', 2850, 590)):
        arc = [(xc+455*math.cos(a), WZ_+455*math.sin(a)) for a in np.linspace(-.12, math.pi+(.02 if xc == 0 else .12), 31)]; V = []
        for x, z in arc: V += [(x, yi, z), (x, 905, z)]
        n = len(arc); mesh(nm+' wheel house', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n-1)], BLACK, G, 40, True); q = [(x, yi, z) for x, z in arc]+[(xc, yi, WZ_-55)]; mesh(nm+' wheel house wall', q, [(i, i+1, n) for i in range(n-1)], BLACK, G, 40, True)
    U = np.linspace(0, CAB.uk[17], 90); Vv = np.linspace(0, CAB.V, 40); keep = (Vv <= np.interp(1165, CAB(np.c_[np.full(40, CAB.uk[6]), Vv])[:, 2], Vv)); Vv = Vv[keep]
    A, Bq = np.meshgrid(U, Vv, indexing='ij'); q = np.c_[A.ravel(), Bq.ravel()]; P = CAB(q)-CAB.normal(q)*34*np.sign((CAB.normal(q)[:, 1:2]).mean()); m = len(Vv)
    ok = lambda i, j: min(math.hypot(P[i*m+j, 0]-c, P[i*m+j, 2]-WZ_) for c in (0, 2850)) > 470
    F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(len(U)-1) for j in range(m-1) if all(ok(a, b) for a in (i, i+1) for b in (j, j+1))]; mesh('Inner side panel', P, F, DARK, G, 40, True)
    fl = [(620,700),(1500,640),(2250,640),(2420,760),(3820,770)]; V = []
    for x, z in fl: V += [(x, -830 if x < 2300 else -600, z), (x, 830 if x < 2300 else 600, z)]
    mesh('Floor', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(fl)-1)], CARPET, G, 20); box('Bulkhead', (600,-790,640), (622,790,1180), DARK, G, 0)
WZ_ = 382.0; TAU = 2*math.pi
def cushion(name, x0, x1, y0, y1, z0, z1, mat, puff=22, tilt=0, group='Interior', mirror=False, n=9):
    """soft box: superellipse sections, domed faces"""
    rings = []
    for f in np.linspace(0, 1, 11):
        e = (1-abs(2*f-1)**4)**.25 if 0 < f < 1 else .55; y = y0+(y1-y0)*f; ring = []
        for t in np.linspace(0, TAU, 32, endpoint=False):
            c, s = math.cos(t), math.sin(t); q = (abs(c)**5+abs(s)**5)**-.2; x = (x0+x1)/2+(x1-x0)/2*q*c*(.93+.07*e); z = (z0+z1)/2+(z1-z0)/2*q*s*(.86+.14*e); x += tilt*(z-z0); ring.append((x, y, z))
        rings.append(ring)
    loft(name, rings, mat, group, mirror=mirror, sharp=60)
def seat(n, yc, x, w, zf, back=535, arm=True):
    cushion(n+' cushion', x, x+520, yc-w/2+60, yc+w/2-60, zf+215, zf+365, LEATHER)
    for s in (-1, 1): cushion(n+(' cushion bolster L' if s > 0 else ' cushion bolster R'), x+10, x+525, yc+s*(w/2-32)-34, yc+s*(w/2-32)+34, zf+205, zf+385, LEATHER); cushion(n+(' back bolster L' if s > 0 else ' back bolster R'), x+440, x+575, yc+s*(w/2-40)-38, yc+s*(w/2-40)+38, zf+330, zf+330+back*.92, LEATHER, tilt=.27)
    cushion(n+' back', x+455, x+580, yc-w/2+72, yc+w/2-72, zf+325, zf+330+back, LEATHER, tilt=.27); cushion(n+' head restraint', x+462, x+562, yc-135, yc+135, zf+back+350, zf+back+515, LEATHER, tilt=.27*1.0)
    for q in (-55, 55): tube(n+' head restraint post', [(x+510+.27*(back+15), yc+q, zf+back+290), (x+510+.27*(back+55), yc+q, zf+back+400)], 6, SATIN, 'Interior', 8)
    box(n+' base', (x+40, yc-w/2+60, zf+20), (x+470, yc+w/2-60, zf+225), DARK, 'Interior', 10)
def interior():
    G = 'Interior'
    prof = [(690,720),(600,1000),(585,1190),(640,1236),(760,1246),(930,1232),(1040,1206),(1078,1172),(1090,1120),(1078,1040),(1062,960),(1030,880),(985,800),(930,730)]; R = []
    for y in np.linspace(-762, 762, 33): b = 1-.05*(abs(y)/762)**3; dz = -14*(abs(y)/762)**2; R.append([(max(640+(x-640)*b, 585+75*(abs(y)/762)**2), y, z+(dz if z > 1100 else 0)) for x, z in prof])
    loft('Instrument panel', R, DASH, G, sharp=45); tube('Defroster vent', [(700, y, 1246-14*(abs(y)/762)**2) for y in np.linspace(-520, 520, 21)], 9, BLACK, G, 8, False, (1.6, .35))
    R = [[(960, y, 1215), (960, y, 1236+16*(1-((y-370)/200)**2)), (1088, y, 1220+16*(1-((y-370)/200)**2)), (1112, y, 1190)] for y in np.linspace(175, 565, 17)]; loft('Instrument hood', R, DASH, G); box('Gauge cluster', (1090,190,1062), (1097,550,1188), GLOSSBLK, G, 3)
    for y, r in ((445,56),(300,56),(224,24),(515,18)):
        tube('Gauge ring', [(1099, y+r*math.cos(t), 1124+r*math.sin(t)) for t in np.linspace(0, TAU, 41)], 2, SATIN, G, 6)
        if r > 50:
            for q in np.linspace(-.7, math.pi+.7, 13): c, k = math.cos(q), math.sin(q); tube('Gauge tick', [(1098.5, y+(r-13)*c, 1124+(r-13)*k), (1098.5, y+(r-6)*c, 1124+(r-6)*k)], 1.1, PLATE, G, 4)
            tube('Gauge needle', [(1101, y, 1124), (1101, y+(r-12)*math.cos(3.7), 1124+(r-12)*math.sin(3.7))], 1.5, LED, G, 5)
    # centre cluster after Toyota NCF229E p.146: tall vents beside the screen, audio and climate below
    box('Centre cluster', (1050,-172,800), (1104,172,1200), DASH, G, 16); box('Navigation screen bezel', (1100,-104,1062), (1108,104,1186), BLACK, G, 4); box('Navigation screen', (1107,-74,1082), (1110,74,1176), GLOSSBLK, G, 2)
    for i, y in enumerate(np.linspace(-88, 88, 9)): box('Screen button', (1107,y-8,1066), (1111,y+8,1076), DASH, G, 1)
    def vent(y0, y1, z0, z1, n):
        box('Air vent', (1088,y0,z0), (1107,y1,z1), BLACK, G, 5)
        for i in range(n): z = z0+(z1-z0)*(i+.9)/(n+.8); box('Air vent slat', (1105,y0+5,z-2), (1111,y1-5,z+2), DASH, G, 1)
    vent(-160, -114, 1062, 1186, 9); vent(114, 160, 1062, 1186, 9)
    box('Climate panel', (1100,-104,912), (1108,104,1044), SATIN, G, 5); box('Climate display', (1107,-52,992), (1110,52,1030), GLOSSBLK, G, 2)
    for y in (-80, 80): lathe_h('Climate knob', (1108, y, 975), [(.1,17),(15,17),(18,0)], BLACK)
    for z in (930, 952): [box('Climate button', (1107,y-14,z-6), (1111,y+14,z+6), BLACK, G, 1) for y in np.linspace(-54, 54, 4)]
    box('Centre tray', (1090,-104,826), (1108,104,896), BLACK, G, 5); box('Dash wood trim', (1078,-735,1048), (1093,-180,1072), WOOD, G, 4)
    for y in (-672, 640): 
        box('Side air vent', (1070,y-46,1088), (1092,y+46,1168), BLACK, G, 6); [box('Air vent slat', (1090,y-40,z-2), (1096,y+40,z+2), DASH, G, 1) for z in (1102,1116,1130,1144,1156)]
    box('Glove box', (1058,-620,880), (1076,-200,1030), DASH, G, 10); box('Glove box latch', (1074,-440,1006), (1081,-380,1020), SATIN, G, 2)
    # steering wheel, column rake about 25 degrees
    c = np.array([1235, 370, 1105.]); ax = np.array([math.cos(.42), 0, math.sin(.42)]); e1 = np.array([0, 1, 0.]); e2 = np.cross(ax, e1); e2 = e2 if e2[2] > 0 else -e2; p = lambda r, t, d=0: c+ax*d+r*(e1*math.cos(t)+e2*math.sin(t))
    tube('Steering wheel rim', [p(192, t) for t in np.linspace(0, TAU, 65)], 15, LEATHER, G, 14)
    for i, t in enumerate((.12, math.pi-.12, -math.pi/2-.45, -math.pi/2+.45)): tube(f'Steering spoke {i+1}', [p(50, t, -22), p(120, t, -16), p(186, t, 0)], [26, 18, 13], DASH, G, 10)
    tube('Steering hub', [p(0, 0, -60), p(0, 0, -45), p(0, 0, -8), p(0, 0, 0)], [58, 78, 74, 48], DASH, G, 28); tube('Steering column', [p(0, 0, -50), p(0, 0, -260)], 48, DASH, G, 16); emblem_('Steering emblem', c+ax*3, 52, e1, e2)
    loft('Centre console', [[(x,-w,650),(x,w,650),(x,w-8,z),(x,-w+8,z)] for x, w, z in ((1040,135,860),(1200,130,865),(1420,125,880),(1500,125,985),(1900,120,985),(1935,112,800))], DASH, G); box('Console wood', (1130,-98,866), (1420,98,884), WOOD, G, 4); tube('Shift lever', [(1230,20,875),(1215,20,985)], [9, 8], SATIN, G, 10); tube('Shift knob', [(1217,20,975),(1213,20,1000),(1209,20,1045)], [14, 24, 17], LEATHER, G, 14); cushion('Console armrest', 1500, 1905, -118, 118, 975, 1030, LEATHER)
    seat('Driver seat', 370, 1370, 540, 640); seat('Passenger seat', -370, 1370, 540, 640)
    seat('Second row left', 410, 2230, 520, 660, 520); seat('Second row right', -410, 2230, 520, 660, 520); seat('Second row centre', 0, 2235, 330, 660, 480); seat('Third row left', 330, 3010, 540, 740, 440); seat('Third row right', -330, 3010, 540, 740, 440)
    # headliner follows the roof patch
    U, V = np.linspace(20, ROOFF.U-20, 30), np.linspace(60, ROOFF.V-60, 24); A, Bq = np.meshgrid(U, V, indexing='ij'); P = ROOFF(np.c_[A.ravel(), Bq.ravel()])-[0, 0, 42]; s = lambda i, j: 1320 < P[i*24+j, 0] < 1815 and abs(P[i*24+j, 1]) < 450
    mesh('Headliner', P, [(i*24+j, i*24+j+1, (i+1)*24+j+1, (i+1)*24+j) for i in range(29) for j in range(23) if not all(s(a, b) for a in (i, i+1) for b in (j, j+1))], LEATHER, G, 40); box('Interior mirror', (1130,-125,1585), (1150,125,1650), BLACK, G, 10); tube('Interior mirror stem', [(1070,0,1690),(1135,0,1630)], 8, BLACK, G, 8)
    for n, x0, x1 in (('Front', 700, 1745), ('Rear', 1815, 2480)):
        box(n+' door trim', (x0,770,690), (x1,812,1205), LEATHER, G, 14, True); box(n+' door armrest', (x0+330,700,930), (x1-90,775,985), LEATHER, G, 16, True); box(n+' door wood', (x0+160,763,1020), (x1-60,771,1050), WOOD, G, 3, True)
    cr = CAB_SIDE; ol = [(486,196),(520,150),(562,108),(604,75),(650,50),(705,38),(1000,31),(1262,38),(1292,50),(1330,150),(1332,196)]
    panel('Pillar trim', CAB, [s_poly(CAB, fillet(np.array(ol, float), 8), 0, (0, CAB.uk[17]))]+[s_poly(CAB, g, 0, cr) for g in (GLASS_F, [(814,38),(1034,37),(1062,183),(818,185)], fillet(np.array(QWIN, float), 9))], LEATHER, G, off=-34, spacing=22, hem=4)
def lathe_h(name, c, pr, mat):
    R = np.array([[(c[0]+d, c[1]+r*math.cos(t), c[2]+r*math.sin(t)) for r, d in pr] for t in np.linspace(0, TAU, 24, endpoint=False)]); n, m = R.shape[:2]; mesh(name, R.reshape(-1, 3), [(i*m+j, i*m+j+1, ((i+1) % n)*m+j+1, ((i+1) % n)*m+j) for i in range(n) for j in range(m-1)], mat, 'Interior', 30, False, True)
def emblem_(n, c, w, a, u):
    from lc_detail import emblem; emblem(n, c, w, CHROME, 'Interior', a, u)
SECTIONS = [liners, chassis, interior]
