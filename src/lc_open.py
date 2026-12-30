"""Door openings, door inner shells, back opening, hatch and tail gate inner shells, and their hinges and stays."""
from lc_panels import *
from lc_lib import part, lathe_v, bolt
from lc_mat import mat as newmat
import lc_points as M, lc_inside
from lc_mat import mat as _mat
G = 'Openings'; INNER = _mat('Body inner', (166,169,172), .85, .3, 1); SEAL = RUBBER; cr = (0, CAB.uk[17]); DF, DR = np.array(DOOR_F, float), np.array(DOOR_R, float)
def band(name, patch, base, layers, mat, flip=1, mirror=True, region=None, axes=None, step=12, group=G):
    """strip that steps inward: layers of (inset mm, depth mm) around one closed outline given in patch parameters"""
    L = ccw(resample(ccw(base), step)); n = len(L); V = []
    for g, off in layers: q = offset(L, g) if g else L; V.append(patch(q)+patch.normal(q, flip)*off)
    return mesh(name, np.vstack(V), [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(layers)-1) for i in range(n)], mat, group, 35, mirror)
def rear_outline(half=False):
    h = np.array([(0, rz(549)), (ry(170), rz(548)), (ry(157), rz(541)), (ry(149), rz(526))]+[tuple(q) for q in rp(SEAM)]+[(ry(240), rz(117)), (ry(320), rz(112.5)), (0, rz(111))]); return ccw(sym(h))
GLH = np.array([(0, rz(319)), (ry(184), rz(319)), (ry(174), rz(315)), (ry(169), rz(306)), (ry(168.5), rz(290)), (ry(173), rz(255)), (ry(182), rz(210)), (ry(192), rz(180)), (ry(202), rz(162)), (ry(213), rz(150)), (ry(228), rz(143)), (ry(270), rz(140)), (0, rz(138))])
ZS = rz(397.5); RR = (0, REAR.U)
def cut(p, keep):
    out = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        ia, ib = keep*(a[1]-ZS) > 0, keep*(b[1]-ZS) > 0
        if ia: out.append(a)
        if ia != ib:
            # The lower lamp is a single unit. Its upper corner stands
            # above the main division between the doors (RM0010U BLG).
            s=np.sign(a[0])
            q=np.array([(573,ZS),(588,1046),(603,1065),(621,1081),
                        (643,1092),(665,1097),(753,1098)],float)
            out.extend(q[::-1 if ia else 1]*[s,1])
    return np.array(out)
def liners():
    from lc_inside import WZ_; g = 'Liners'
    with part('Wheel house', 'Body shell', 'estimated', 40, 'welded'):
        for nm, xc, yi in (('Front', 0, 560), ('Rear', 2850, 590)):                    # zc: the inner wall stops here, above the frame and the suspension
            q = arch_rim(nm); q = np.vstack([q[0]-[0,0,55], q[0]-[0,0,25], q, q[-1]-[0,0,25], q[-1]-[0,0,55]]); d = q[:, [0, 2]]-[xc, WZ_]; d[:, 1] = np.maximum(d[:, 1], 0); r = np.linalg.norm(d, axis=1); d /= r[:, None]; low = np.minimum(q[:, 2]-WZ_, 0)
            ring = lambda rr, y: np.c_[xc+d[:, 0]*rr, y, WZ_+d[:, 1]*rr+low]                                                  # follows the real opening at the skin and the tyre further in
            r0 = 455+.3*(r-455); zi = WZ_+d[:, 1]*r0+low; zc = np.interp(xc+d[:, 0]*r0, [-245,-210,140,175], [715,808,808,715]) if nm == 'Front' else np.interp(xc+d[:, 0]*r0, [2400,2520,2600,3000,3100,3300], [655,690,726,726,696,665]); R = [ring(r0, np.where(zi > zc, yi, 665.)), ring(r+9, np.full(len(q), 830.)), ring(r+9, q[:, 1]-40), ring(r+12, q[:, 1]-18)]; n = len(q); V = np.vstack(R)
            if nm=='Front':
                # Outboard flange stops under each folded return of the
                # front cover. Preserve the arch radius and inner edge.
                x,y,z=V.T
                mask=smooth(235,318,-x)*np.maximum(
                    .87*smooth(729,755,z)*(1-smooth(807,834,z)),
                    .54*(1-smooth(435,478,z)))
                y[:]=y-np.maximum(y-830,0)*mask
            # Tuck the liner ends under the separate mud guards, the
            # step and bumper returns. The inner wall and opening datum
            # stay fixed. Hidden lap dimensions are estimates.
            x,y,z=V.T
            if nm=='Front':
                edge=497.8+6.6*smooth(392,402,z)+12*smooth(403,428,z)
                x[:]=np.minimum(x,edge)
            else:
                edge=2368.6-14*smooth(432,490,z)
                x[:]=np.maximum(x,edge)
                edge=3318.45+12*smooth(410,460,z)
                x[:]=np.minimum(x,edge)
                fold=smooth(3060,3110,x)
                cap=868.+51*smooth(715,803,z)
                y[:]=y-.76*fold*np.maximum(y-cap,0.)
            faces=[(k*n+i,(k+1)*n+i,(k+1)*n+i+1,k*n+i+1)
                   for k in range(3) for i in range(n-1)]
            # The front LH washer shield forms the visible wall ahead
            # of the tire. Leave its fixing points open from the well.
            if nm=='Front':
                mesh('Front wheel house',V,faces,BLACK,g,40,'R')
                lip=V[n:2*n]
                f=(1-smooth(690,745,lip[:,2]))*smooth(315,360,-lip[:,0])
                V[:n]+=.991*f[:,None]*(lip-V[:n])
                mesh('Front wheel house',V,faces,BLACK,g,40,'L')
            else:
                mesh('Rear wheel house',V,faces,BLACK,g,40,True)
            w=R[0][zi>zc]
            m=len(w)
            if nm=='Front':
                import lc_abs_leads
                lc_abs_leads.arch(w,zc[zi>zc],BLACK,g)
            else:
                mesh(nm+' wall', np.vstack([w, np.c_[w[:, :2], zc[zi > zc]]]), [(i, i+1, m+i+1, m+i) for i in range(m-1)], BLACK, g, 40, True)
    with part('Inner side panel', 'Body shell', 'estimated', 25, 'welded'):
        U = np.linspace(0, CAB.uk[17], 130); Vv = np.linspace(0, CAB.V, 60); keep = (Vv <= np.interp(1190, CAB(np.c_[np.full(60, CAB.uk[6]), Vv])[:, 2], Vv)); Vv = Vv[keep]; A, Bq = np.meshgrid(U, Vv, indexing='ij'); q = np.c_[A.ravel(), Bq.ravel()]; P = CAB(q)+CAB.normal(q, 1)*-26; m = len(Vv)
        bad = np.zeros(len(q), bool)
        for D in (DF, DR): bad |= inside(q, offset(s_poly(CAB, D, 0, cr), -9))
        for nm, xc in (('Front', 0), ('Rear', 2850)):
            e = arch_rim(nm); th = np.arctan2(e[:, 2]-WZ_, e[:, 0]-xc); k = np.argsort(th); dz = np.maximum(P[:, 2]-WZ_, 0); bad |= np.hypot(P[:, 0]-xc, dz) < np.interp(np.arctan2(dz, P[:, 0]-xc), th[k], np.hypot(e[:, 0]-xc, e[:, 2]-WZ_)[k])+8
        bad |= (P[:, 0] > 3690) | (P[:, 2] < 446) | ((P[:, 0] > 3400) & (P[:, 2] < 770))                      # tail lamps, side steps and the rear bumper sit here
        faces=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)
               for i in range(len(U)-1) for j in range(m-1)
               if not bad[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j]].any()]
        import lc_filler
        lc_filler.liner(P,faces,g)
        import lc_quarter_trim
        lc_quarter_trim.woofer_seats(INNER,g)
def doorways():
    import lc_checks as jc
    flange={}
    with part('Door opening frame', 'Body shell', 'traced', 20, 'welded'):
        for n,D in (('Front',DF),('Rear',DR)):
            jamb=band(n,CAB,s_poly(CAB,D,0,cr),[(-3.5,-15),(-3.5,-56),(30,-56),(30,-104)],INNER)
            jc.opening(jamb,n)
            jc.returns(jamb,n)
            jc.body(n)
            import lc_door_seals as perimeter
            flange[n]=[perimeter.round_web(o) for o in jamb]
            perimeter.opening(n,jamb)
    for n, D in (('Front', DF), ('Rear', DR)):
        with part(n+' door opening trim (seal)', 'Trim', 'estimated', 25, 'pressed on', '', (0, 1, 0)):
            b = s_poly(CAB, D, 0, cr); seals=band('s', CAB, b, [(26.5,-84),(26.5,-109),(34,-109),(34,-84),(39,-78),(39,-66),(34,-62)], SEAL)
            jc.opening(seals,n,True)
            # Carry the resilient bulb inboard around the latch opening.
            # A constant offset would put it through the latch fork.
            for ob in seals:
                verts=ob.data.vertices
                count=len(verts)//7
                for i in range(count):
                    section=[verts[i+k*count] for k in range(7)]
                    yy,xx,zz=section[0].co*1000
                    if xx < (2420 if n=='Rear' else 1600):continue
                    high=842 if n=='Rear' else 803
                    shift=max(0,max(abs(v.co.x)*1000 for v in section)-high)
                    shift*=float(1-smooth(78,183,abs(zz-895)))
                    for v in section:v.co.x-=np.sign(yy)*.001*shift
                ob.data.update()
            jc.returns(seals,n,True)
            for o,edge in zip(seals,flange[n]):perimeter.seat(o,edge)

def shells():
    import lc_checks as jc
    for n, D, H in (('Front', DF, [GLASS_F]), ('Rear', DR, [GLASS_R1, GLASS_R2])):
        with part(n+' door panel', n+' door', 'traced', 12, 'hinges', '', (0, 1, 0)):
            b = s_poly(CAB, D, GAP_DOOR, cr); edge=band('edge', CAB, b, [(1.5,-6),(1.5,-40),(5,-46),(16,-46)], INNER)
            hol = [offset(resample(ccw(s_poly(CAB, fillet(np.array(h, float), 5), 0, cr)), 9), -3) for h in H]; ln = offset(resample(b, 9), 15); inner=panel('inner', CAB, [ln]+hol, INNER, G, off=-46, spacing=40, hem=2, r=1)
            jc.lead(edge,n,'edge')
            jc.lead(inner,n,'inner')
            import lc_door_keys as door_keys
            door_keys.inner(inner,n=='Rear')
            import lc_window
            lc_window.inner_return(inner,n)
            if n=='Rear':
                jc.arch(edge)
                jc.arch(inner)
            jc.jamb(n)
            for i,h in enumerate(H):
                edge=band('rev', CAB, s_poly(CAB, h, 0, cr), [(1,-9),(1,-24),(-4,-46)], BLACK)
                if i==0:lc_window.belt_return(edge,n)
        lc_window.lock(n)
        import lc_door_seals as perimeter
        perimeter.bulb(n)
        perimeter.returns(n)
        perimeter.switch(n)
def back():
    b = REAR.inv(resample(rear_outline(), 10), (1, 2), RR); W = lambda k: REAR.inv(offset(resample(cut(rear_outline(), k), 9), 2.75), (1, 2), RR); g = REAR.inv(resample(ccw(sym(GLH)), 9), (1, 2), RR)
    import lc_gate_shell as gshell
    import lc_gate_locks as locks
    with part('Back door opening frame', 'Body shell', 'traced', 25, 'welded'):
        frame=band('o', REAR, b, [(-3,-10),(-3,-64),(34,-64),(34,-112)], INNER, mirror=False)
        gshell.coordinates(frame,gshell.frame_return)
    with part('Back door opening trim (seal)', 'Trim', 'estimated', 25, 'pressed on', '', (1, 0, 0)):
        seal=band('s',REAR,b,[(30.5,-90),(30.5,-117),(38,-117),(38,-90),
                             (44,-84),(44,-72),(38,-68)],SEAL,mirror=False)
    # The sill and seal share stations until the wire passages split
    # faces on the jamb. Form the matching returns before those cuts.
    gshell.sill_profile(frame,seal)
    gshell.ports(frame,False)
    gshell.passage(frame,(3754,713,839),(14,20),18)
    with part('Hatch panel','Hatch','traced',15,'hinges','',(0,0,1)):
        h=W(1)
        fold=band('e',REAR,h,[(2,-8),(2,-38),(16,-44)],INNER,mirror=False)
        lining=gshell.high(REAR,h,g,INNER,G)
        reveal=band('rev',REAR,g,[(1,-9),(1,-24),(-3,-44)],BLACK,mirror=False)
        gshell.upper_edges(fold,lining,reveal)
        for face in (fold,lining):locks.upper_cut(face)
        locks.upper_seats()
    with part('Tail gate panel','Tail gate','traced',15,'hinges','',(1,0,0)):
        h=W(-1)
        fold=band('e',REAR,h,[(2,-8),(2,-38),(16,-44)],INNER,mirror=False)
        locks.lamp_return(fold)
        lining=gshell.low(REAR,h,INNER,G)
        for face in (fold,lining):locks.lower_cut(face)
        locks.lower_seats()
    A, B, C, D = (np.array(M.TAIL[k]) for k in 'ABCD')
    with part('Hatch hinge', 'Hatch', 'Toyota', 25, 'bolts', '', (0, 0, 1)): box('h', A+[-40,-24,-6], A+[14,24,2], STEEL, G, 3, True); lathe('p', [(.1,-26),(6,-26),(6,26),(.1,26)], STEEL, tuple(A+[14,0,2]), G, 14, True)
    gq = offset(ccw(resample(ccw(b), 6)), 14); gp, gn = REAR(gq), REAR.normal(gq, 1)                       # the stays lie in the gutter between the opening frame and the hatch
    def gutter(z): i = int(np.argmin(np.where(gp[:, 1] > 400, abs(gp[:, 2]-z), 9e9))); return gp[i]-gn[i]*55, gn[i]
    (lo, _), (top, tn) = gutter(B[2]+15), gutter(1665)
    with part('Hatch support (damper stay)', 'Hatch', 'estimated', 40, 'nut and bolts', '', (0, -1, 0), strut=[tuple(lo), tuple(top)]): tube('c', [lo, lo+(top-lo)*.62], 8.5, BLACK, G, 16, True); tube('r', [lo+(top-lo)*.55, top], 4.5, STEEL, G, 12, True); tube('b', [lo-[0,5,0], lo+[0,16,0]], 6.5, STEEL, G, 12, True); tube('b', [top-tn*5, top+tn*9], 6.5, STEEL, G, 12, True)
    with part('Tail gate hinge', 'Tail gate', 'Toyota', 25, 'bolts', '', (1, 0, 0)): box('h', D+[-82,-30,-4], D+[-28,30,4], STEEL, G, 3, True); lathe('p', [(.1,-32),(6,-32),(6,32),(.1,32)], STEEL, tuple(D+[-28,0,0]), G, 14, True)      # the pin sits 15 mm behind the outer skin
    locks.stays()
    locks.side_strikes()
SECTIONS = [liners, doorways, shells, back]
