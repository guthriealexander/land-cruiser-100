from lc_lib import *
GAP_DOOR, GAP_HOOD = 5.5, 4.2      # Toyota BRM080E page AP-2
# ---------------------------------------------------------------- traced curves (pixels in the side drawing)
ARCH_F = [(100,440),(100,420),(103,395),(110,370),(122,345),(143,320),(170,304),(200,296),(250,291),(300,295),(330,305),(353,320),(375,345),(390,372),(400,402),(406,430),(408,449)]
ARCH_R = [(995,449),(996,440),(1000,420),(1008,395),(1020,365),(1035,340),(1056,322),(1085,308),(1110,302),(1150,300),(1185,303),(1215,312),(1235,322),(1262,347),(1277,375),(1287,405),(1292,437),(1293,449)]
DOOR_F = [(458,414),(457,350),(454.5,290),(455,250),(457,222),(462,207),(470,192),(500,162),(542,122),(600,75),(620,61),(640,50),(665,42),(700,36),(750,33),(814,31),(812,60),(803,130),(799,185),(797,222),(795,300),(793,414)]
DOOR_R = [(793,414),(795,300),(797,222),(799,185),(803,130),(812,60),(814,31),(850,29),(950,28),(1000,28),(1054,30),(1060,80),(1075,183),(1083,205),(1087,230),(1090,255),(1092,280),(1090,290),(1078,297),(1064,302),(1050,311),(1030,332),(1012,357),(1000,380),(992,402),(989,414)]
GLASS_F = [(514,189.5),(514,157),(549,127),(600,83),(640,60),(670,49),(720,43),(798,39.5),(790,90),(774,188)]
SAIL = [(481,190.5),(512,190),(512,152)]
GLASS_R1 = [(820,187),(831,38),(996,37),(996,186)]
GLASS_R2 = [(1005,186),(1005,37),(1041,38),(1064,185)]
def rcorner(p, t, n=16):
    """polygon with rounded corners. t = distance from each corner to the start of its curve, in drawing pixels"""
    p = np.array(p, float); out = []
    for i, d in enumerate(t):
        b = p[i]; u, v = p[i-1]-b, p[(i+1) % len(p)]-b; a, c = b+u/np.linalg.norm(u)*d, b+v/np.linalg.norm(v)*d
        out += [tuple((1-w)**2*a+2*w*(1-w)*b+w*w*c) for w in np.linspace(0, 1, n+1)]
    return out
QWIN = rcorner([(1067,39),(1290,50.6),(1326.2,174.4),(1085.5,176)], [7,32,34,9])
QGASK = rcorner([(1059,31.5),(1295,41.5),(1335.4,180.6),(1078,184)], [12,38,40,14])
FUEL = rcorner([(1252,227),(1252,279),(1310,279),(1310,227)], [10,18,7,8])
VENT = rcorner([(1320,181),(1339.8,151),(1386,151),(1394.9,181)], [5,5,8,5])
def _dense(p, a, b, n=5):
    """add points on a smooth curve between traced points a and b. The traced points stay in the list"""
    i, j = p.index(a), p.index(b); q = np.array(p[i:j+1], float); t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(q, axis=0), axis=1)))]; f = cubic(t, q); out = []
    for k in range(len(q)-1): out += [p[i+k]]+[tuple(v) for v in f(np.linspace(t[k], t[k+1], n+1)[1:-1])]
    return p[:i]+out+p[j:]
DOOR_F = _dense(DOOR_F, (458,414), (750,33)); GLASS_F = _dense(GLASS_F, (514,157), (798,39.5))
def _smooth_arch(p, keep=2):
    """even out the hand-traced wheel-arch points without moving the ends"""
    q = resample(np.array(p, float), 4, False); k = np.exp(-np.linspace(-2, 2, 13)**2/2); k /= k.sum(); pad = np.vstack([2*q[0]-q[6:0:-1], q, 2*q[-1]-q[-2:-8:-1]]); return [tuple(v) for v in np.c_[np.convolve(pad[:, 0], k, 'valid'), np.convolve(pad[:, 1], k, 'valid')]]
ARCH_F, ARCH_R = _smooth_arch(ARCH_F), _smooth_arch(ARCH_R)
def sv(pts, y): return np.array([side(a, b, y(a, b) if callable(y) else y) for a, b in pts])
# ---------------------------------------------------------------- body breadth, from the front/rear drawings (heights from the side drawing)
def _soft(f, lo, hi, s, step=5.):
    """the same curve with its small kinks rounded off over about s mm. The two ends do not move"""
    x = np.arange(lo, hi+step, step); y = np.asarray(f(x)); m = int(3*s/step); k = np.exp(-(np.arange(-m, m+1)*step/s)**2/2); k /= k.sum(); q = np.convolve(np.r_[2*y[0]-y[m:0:-1], y, 2*y[-1]-y[-2:-m-2:-1]], k, 'valid')
    return lambda v: np.interp(v, x, q)
_B = pchip([380,430,500,640,790,920,1050,1130,1180,1225,1300,1447,1574,1700,1786], [872,886,903,918,926,927,921,908,886,858,843,805,765,724,690])
_L = cubic([-400,0,640,1200,1900,2600,3100,3700,3950], [.945,.975,.990,.998,1.0,.998,.992,.976,.962])
_B = _soft(_B, 380, 1786, 16)
def B(z): return _B(z)
def L(x): return _L(x)
_xr = pchip([380,640,732,850,1052,1137,1235,1390,1560,1694,1755,1789,1812], [3905,3912,3918,3924,3919,3893,3860,3793,3719,3657,3611,3549,3466])   # rear centre line silhouette
_pil = pchip([1100,1242,1450,1673,1701,1744,1773,1788], [640,654,890,1148,1190,1303,1435,1700])                                        # windshield side edge
_rail = pchip([1100,1190,1303,1435,1700,2050,2560,3000,3375,3480,3580,3700], [1690,1701,1744,1773,1784,1790,1786,1774,1763,1756,1748,1740])
_roofc = pchip([1100,1141,1270,1440,1610,1780,2050,2460,2800,3135,3471,3555,3625], [1722,1741,1795,1826,1836,1843,1850,1846,1836,1826,1809,1789,1757])
# wheel-arch flares: raised 40-45 mm over the door skin, bounded by the traced contour lines
def _flare(P):
    x, z = P[..., 0], P[..., 2]; d = np.zeros(x.shape)
    for cx, af, ar, h, amp in ((20, 640, 640, 1088-600, 44), (2872, 625, 560, 1068-600, 42)):
        a = np.where(x < cx, af, ar); q = ((np.abs(x-cx)/a)**2.4+(np.clip(z-600, 0, None)/h)**2.4)**(1/2.4)
        d = np.maximum(d, amp*smooth(1.0, .72, q))
    return d
def bump(P):
    D = np.zeros(P.shape); s = np.sign(P[..., 1]); w = smooth(700, 860, np.abs(P[..., 1])); f = _flare(P)*w; D[..., 1] = f*s; return D
# ---------------------------------------------------------------- cabin wrap: A-pillar to rear centre line, sill to roof rail
_zr = np.array([400,460,560,680,800,920,1040,1085,1110,1135,1160,1180,1200,1220,1240,1268,1300,1345,1400,1520,1640,1720,1764.])
_top = pchip([0,.22,.45,.68,.822,.895,.945,.976,1.0], [1812,1810,1805,1797,1786,1777,1769,1764,1761])       # height of the rear shell's upper edge across the car
def cabin_net():
    net = []
    low = [('p',0),('p',1),('p',2)]+[('x',v) for v in (790,960,1200,1500,1800,2100,2400,2700,2850,3000,3200,3400,3530,3625)]+[('c',a) for a in ((3700,.974),(3748,.945),(3783,.895),(3812,.822),(3847,.68),(3887,.45),(3914,.22),(3924,0))]
    for k, a in low:
        col = []
        for z0 in _zr:
            t = max(0, (z0-1225)/(1764-1225)); up = z0 > 1225; zb = 1225+t*(1786-1225) if up else z0
            if k == 'p':
                z = 1225+t*(1701+(0,9,26)[a]-1225) if up else z0; xp = float(_pil(min(z, 1701))) if z > 1100 else 640.; x = xp+(0,28,70)[a]; y = float(B(zb))*float(L(640+(0,28,70)[a]))
                if a == 0:
                    yw = 790-114*np.clip((z-1242)/459, 0, 1); y = y+(yw-y)*smooth(1090, 1235, z)
                if a == 1: y -= 7*smooth(1100, 1235, z)-4*smooth(1600, 1710, z)
            elif k == 'x':
                x = a; z = z0
                if up and a < 2000: x = max(a+(1300+700*max(0, (a-790)/1210)-a)*t, float(_pil(min(z0, 1701)))+78+(a-790)*.45)
                if up: z = 1225+t*(float(_rail(x))-1225)
                if a > 2700:
                    for _ in range(3): x = 2700+(a-2700)*(float(_xr(z))-2700)/1224; z = 1225+t*(float(_rail(x))-1225) if up else z0
                y = float(B(zb))*float(L(a))
            else:
                x0, yf = a; z = 1225+t*(float(_top(yf))-1225) if up else z0; x = 2700+(x0-2700)*(float(_xr(z))-2700)/1224; yb = float(B(zb)); y = (yb if z0 > 800 else max(yb, 905.))*yf            # the bumper corner needs the full width, the shoulder does not
            col.append((x, y, z))
        net.append(col)
    return net
CAB = Patch(cabin_net(), bump)
# ---------------------------------------------------------------- front wrap: nose centre, lamp corner, fender, up to the hood gap
_hg = cubic([-640,-520,-300,0,300,520,660,740], [785,792,797,797,794,792,790,789])               # hood gap, plan view
_hgz = pchip([-640,-590,-520,-430,-300,0,290,470,660,740], [1066,1092,1118,1139,1158,1190,1214,1230,1243,1248]); _hgz = _soft(_hgz, -640, 740, 30)       # hood gap, side view
def front_net():
    net = []; fr = np.array([0,.13,.26,.40,.55,.70,.82,.92,1.0])
    for y, xt in ((0,-702),(160,-700),(320,-691),(481,-671),(620,-653),(720,-634),(785,-608)):                        # xt = face position at lamp top
        ztop = 1078-(y/785)*6; col = []
        for f in fr: z = 690+(ztop-690)*f; col.append((xt-62*smooth(1080, 880, z)-4*smooth(880, 760, z)+10*max(0, f-.92)/.08*(y/785), y, z))
        net.append(col)
    for x, y, tz in ((-560,846,None),(-500,874,None),(-430,888,None),(-330,899,None)):
        gx = {-560:-585,-500:-520,-430:-440,-330:-335}[x]; zt = float(_hgz(gx)); yt = float(_hg(gx)); col = []
        for f in fr:
            z = 640+(zt-640)*f; zz = (z-640)/(zt-640); sh = smooth(.80, 1.0, zz); lean = -44*smooth(1060, 860, z)*{-560:1,-500:.72,-430:.35,-330:.1}[x]
            Y = y+6*smooth(1000, 820, z); yv = Y-(Y-yt)*(1-math.sqrt(max(0, 1-sh**2)))
            col.append((x+lean+(gx-x)*sh, yv, zt if f == 1 else z))
        net.append(col)
    rowf = (1-fr)*513; rowr = np.array([843,603,453,323,233,120,66,24,0.])                                             # rows, mm below the hood gap: at the lamp, at the door
    for x in (-200,-50,100,250,400,520,600,660,735):                                                                   # rows and section change slowly from the lamp to the door
        zt = float(_hgz(x)); yt = float(_hg(x)); l = float(L(x)); w = float(smooth(-420, 330, x)); q = float(smooth(-480, 60, x)); yb = float(np.interp(x, [-330,-200,-50,100], [899,908,913,915])); col = []
        shoulder = pchip([0,24,66,120,180], [yt,852*l,892*l,min(float(B(min(zt-120, 1100))), 913)*l,float(B(min(zt-180, 1100)))*l])
        for h in rowf*(1-w)+rowr*w:
            z = zt-h; sh = float(smooth(.20, 0, h/513)); yf = yb+6*float(smooth(1000, 820, z)); yf = yf-(yf-yt)*(1-math.sqrt(max(0, 1-sh**2)))
            yr = float(shoulder(h)) if h < 180 else float(B(min(z, 1100)))*l; col.append((x, yf*(1-q)+yr*q, z))
        net.append(col)
    return net
FRW = Patch(front_net(), bump)
# ---------------------------------------------------------------- hood, roof, glass
_hc = _soft(pchip([-775,-760,-735,-695,-640,-560,-440,-280,-60,190,480,680], [1066,1080,1106,1141,1171,1204,1233,1255,1279,1300,1324,1334]), -775, 680, 32)     # hood centre line
_hs = cubic([0,.2,.38,.55,.70,.85,1.0], [0,.03,.10,.255,.53,.79,1.0])                                                        # hood section: raised centre, step at the shoulders
_hl = cubic([-300,-200,0,200,340,440,500,560,660,797], [-734,-750,-763,-750,-722,-689,-668,-656,-645,-625])                                # leading edge, plan view
def hood_net():
    net = []
    for f in (0,.012,.025,.045,.07,.10,.14,.19,.25,.32,.40,.50,.60,.71,.82,.92,1.0):
        col = []
        for g in (0,.08,.16,.24,.32,.40,.47,.53,.59,.64,.69,.74,.80,.86,.92,.96,1.0):
            y = g*797; lead = float(_hl(y)); aft = 520+130*(y/790)**2; x = lead+(aft-lead)*f; e = lambda q: float(_hgz(np.clip(q, -640, 740))); base = lambda q: float(_hc(q))+(e(q)-float(_hc(q)))*float(_hs(g))
            lift = 1104-26*float(smooth(380, 600, y))-base(lead)                                                              # the leading edge sits 4-6 mm over the grille and the lamps
            col.append((x, float(_hg(max(x, -640)))*g, base(x)+lift*(1-float(smooth(0, .14+.20*float(smooth(1.0, .72, g)), f)))))
        net.append(col)
    return net
HOOD = Patch(hood_net(), kv='cubic')
def roof_net():
    """crowned panel whose side and rear edges are taken from the upper edge of the cabin wrap"""
    top = CAB.g[-1]; us = CAB.uu; uc = (CAB.uk[17]+CAB.uk[18])/2      # middle of the bend = rear corner of the roof
    sd = top[us <= uc]; bk = top[us >= uc]; net = []; gs = (0,.25,.5,.7,.84,.93,.965,.985,1.0); ds = (0,.06,.17,.32,.52,.75,.868,.942,1.0)
    rear = lambda y: (float(np.interp(y, bk[::-1, 1], bk[::-1, 0]))-3, float(np.interp(y, bk[::-1, 1], bk[::-1, 2])))
    xs, ys, zs = sd[:, 0], sd[:, 1], sd[:, 2]; x_end = xs[-1]
    for f in (0,.012,.025,.045,.07,.10,.14,.19,.28,.40,.52,.64,.76,.86,.93,.965,.985,1.0):
        xe = xs[0]+(x_end-xs[0])*f; ye = float(np.interp(xe, xs, ys)); ze = float(np.interp(xe, xs, zs)); col = []
        for g, d in zip(gs, ds):
            y = ye*g; x0 = 1141+(xs[0]-1141)*g**2; x1, zr = rear(y); x = x0+(x1-x0)*f if g < 1 else xe
            zc = float(_roofc(x)); z = zc+(ze-zc)*d; z = z+(zr-z)*smooth(1-min(.14, 1.6*(1-g)), 1.0, f) if g < 1 else z; col.append((x, y, z))
        net.append(col)
    return net
def fit_roof(R):
    """move the side edges and the rear corners of the roof onto the upper edge of the body side, faded out over 90 mm"""
    c = CAB.g[-1]; a, e = c[:-1], np.diff(c, axis=0); l2 = (e*e).sum(1)
    def near(P):
        s = np.sign(P[:, 1]); q = P*np.c_[np.ones(len(P)), s, np.ones(len(P))]; t = np.clip(((q[:, None]-a)*e).sum(2)/l2, 0, 1); n = a+t[..., None]*e; k = ((n-q[:, None])**2).sum(2).argmin(1); return n[np.arange(len(P)), k]*np.c_[np.ones(len(P)), s, np.ones(len(P))]-P
    for ends in ([-1, 0] if R.g[0, 0, 1] < -1 else [-1]):
        E = R.g[ends].copy(); D = near(E); d = np.linalg.norm(R.g-E[None], axis=2); R.g = R.g+D[None]*smooth(90, 0, d)[..., None]
    E = R.g[:, -1].copy(); D = near(E)*smooth(560, 620, np.abs(E[:, 1]))[:, None]; d = np.linalg.norm(R.g-E[:, None], axis=2); R.g = R.g+D[:, None]*smooth(90, 0, d)[..., None]
    return R
ROOF = fit_roof(Patch(roof_net()))
def ws_net():
    net = []
    for g in (0,.3,.6,.82,1.0):
        col = []
        for t in (-.06,0,.25,.5,.75,1.0,1.03):
            yb, yt = 790, 676; y = g*(yb+(yt-yb)*t); xc = 520+621*t; zc = 1289+452*t+32*t*(1-t)+21*(1-max(t, 0)**4)
            xs = 654+(1190-654)*t; zs = 1242+(1701-1242)*t; w = g**2.2; col.append((xc+(xs-xc)*w, y, zc+(zs-zc)*w))
        net.append(col)
    return net
WS = Patch(ws_net())
# ---------------------------------------------------------------- bumpers
def bumper_net(plan, rows, zc=None):
    p = np.array(plan, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.c_[t[:, 1], -t[:, 0]]
    if n[0, 0]*(p[0, 0]) < 0: n = -n
    net = []
    for i, (q, m) in enumerate(zip(p, n)):
        net.append([(q[0]-m[0]*ins*f(q[1], q[0]), q[1]-m[1]*ins*f(q[1], q[0]), z(q[1], q[0]) if callable(z) else z) for ins, z, f in rows])
    return net
one = lambda y, x: 1.0
fz = lambda lo, hi: (lambda y, x: lo+(hi-lo)*smooth(-700, -420, x))
# plan curves: ends fixed by the published length, corners limited by the outline of the side drawing
FPLAN = [(-895,0),(-889,180),(-874,340),(-852,480),(-828,600),(-802,700),(-770,785),(-728,850),(-664,900),(-570,936),(-470,955),(-385,963),(-315,967),(-240,968)]
RPLAN = [(3995,0),(3985,200),(3957,400),(3923,560),(3890,680),(3852,775),(3806,848),(3745,903),(3670,940),(3590,958),(3480,967),(3380,968),(3280,968),(3190,966)]
FB = Patch(bumper_net(FPLAN,
    [(112,796,one),(60,797,one),(30,797,lambda y, x: 1-.4*smooth(-720,-450,x)),(9,788,one),(0,752,one),(0,700,one),(0,640,one),(1,592,one),(9,573,one),(12,540,one),(20,500,one),(42,462,lambda y, x: 1-.7*smooth(-700,-420,x)),(104,416,lambda y, x: 1-.8*smooth(-700,-420,x)),(140,fz(390,408),lambda y, x: 1-.82*smooth(-700,-420,x))]))
rt = lambda a, b: (lambda y, x: a+(b-a)*smooth(655, 745, y))
RB = Patch(bumper_net(RPLAN,
    [(85,rt(668,719),lambda y, x: 1-.1*smooth(3850,3650,x)),(25,rt(669,717),lambda y, x: 1-.3*smooth(3850,3650,x)),(8,rt(662,709),one),(0,rt(640,684),one),(0,610,one),(1,560,one),(4,510,one),(14,470,one),(34,444,one),(62,fz(432,432),one),(110,428,lambda y, x: 1-.4*smooth(3850,3500,x))]))
