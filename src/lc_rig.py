"""Suspension joints and motion. One table of joint centres (HP, left side, mm, truck at height N) is used by lc_frame.py to build the
parts and here to move them, so a part and its motion always share the same joint.
Sources: frame points Toyota BRM080E DI-9; heights at N Toyota RM616E SS-29 (AHC): spindle 83.0 above the lower arm front bolt, rear axle
71.0 above the lower control arm front bolt; caster 3 deg 05', steering axis 12 deg 15' (SS-30); front view positions measured on the
section drawing in NCF147E p.192 with the tire as the scale (about 10 mm); arrangement from the SA component drawings.
python -I lc_rig.py prints the check values."""
import math, os, sys, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types import SimpleNamespace
import lc_points as M
from lc_powertrain import REAR_OUT
D = M.drop; low = lambda k: np.array([M.FRAME[k][0], M.FRAME[k][1], M.FRAME[k][2]-D(M.FRAME[k][0])])
HUB = 382.0; V = lambda *a: np.array(a, float)
HP = dict(hub=V(0,810,HUB), a=low('B'), b=low('D'), bl=V(-6,722,270), bu=V(19,620,738), u1=V(-180,421,766), u2=V(70,421,710), st=low('C'), sb=V(-88,547,342),
          ri=V(-222,330,401.4), te=V(-154,748,379), sbl=V(92,546,365), sbu=V(92,546,442), sbx=V(300,0,385), cvi=V(0,342.5,384), cvo=V(0,698,HUB),
          rax=V(2850,0,HUB), g=low('G'), ga=V(2830,560,302), i=low('I'), ia=V(2820,290,505), j=low('J')*[1,-1,1], ja=V(3036,560,422), rst=V(2672,492,632), rsb=V(2775,655,308),
          rb=V(2600,607,338), rbu=V(2600,607,490), rbx=V(2995,0,335), pt=V(1323+REAR_OUT,-190,542), pd=V(2561,-100,HUB))
# Mechanical progressive rack, no VGRS. NCF229E p.215 gives 3.3 turns
# lock to lock. The 178 mm stroke is an estimate from NCF147E p.216.
# Progression and intermediate shaft angles are illustrative. Preserve
# the two road-wheel hard points measured from the front suspension.
RACK, TURNS, PROGRESSION = 89., 3.3, .04
WC, WA = V(1235,370,1105), V(math.cos(.42),0,math.sin(.42))
J1 = V(842.4,370,929.7)
def column_geometry():
    t,p=map(math.radians,(35.25,36.1))
    n=V(math.sin(t),0,-math.cos(t))
    d=V(math.cos(t)*math.cos(p),math.sin(p),math.sin(t)*math.cos(p))
    pb=HP['ri']*[1,0,1]+V(0,180.0,0)+n*19.72
    j3=pb+244*d
    j2=j3+410*(J1-j3)/np.linalg.norm(J1-j3)
    return pb,j3,j2
PB,J3,J2=column_geometry()
SPIN = {'W': (WC, WA), '1': (J1, J1-J2), '2': (J2, J2-J3), '3': (J3, J3-PB)}
AX = (HP['b']-HP['a'])/np.linalg.norm(HP['b']-HP['a'])          # lower arm pivot axis = torsion bar axis
# U.S. AHC bar length 1,160 mm. The forward end is 59 mm
# aft of D, the anchor hub centered 25 mm from the other end.
HP['anc'] = HP['b']+AX*(59+1160-25)
def least_squares(f, x0, x_scale=None, **k):
    """Gauss-Newton with a numeric Jacobian. Blender has no scipy, and these problems are small and smooth"""
    x = np.array(x0, float); s = np.ones(len(x)) if x_scale is None else np.array(x_scale, float)
    for _ in range(30):
        r = np.array(f(x), float); J = np.array([(np.array(f(x+e), float)-np.array(f(x-e), float))/2e-5 for e in np.eye(len(x))*s*1e-5]).T; d = np.linalg.lstsq(J, -r, rcond=None)[0]*s; x = x+d
        if np.abs(d/s).max() < 1e-11: break
    return SimpleNamespace(x=x, fun=np.array(f(x), float))
def rot(u, t): u = u/np.linalg.norm(u); K = np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def about(p, u, t): R = rot(u, t); return R, p-R@p
def ap(T, v): return T[0]@v+T[1]
def mul(A, B): return A[0]@B[0], A[0]@B[1]+A[1]
def aim(p0, q0, p1, q1):
    """rigid move that takes p0 to p1 and turns the line p0 q0 onto p1 q1"""
    u, v = (q0-p0)/np.linalg.norm(q0-p0), (q1-p1)/np.linalg.norm(q1-p1); c = np.cross(u, v); s = np.linalg.norm(c); R = np.eye(3) if s < 1e-12 else rot(c, math.atan2(s, u@v)); return R, p1-R@p0
I0 = (np.eye(3), np.zeros(3)); L_ = np.linalg.norm; Y = V(0,1,0)
def cv_motion(K, side=1, H=HP):
    """Plunge on the differential axis with constant CV centre distance."""
    m=V(1,side,1)
    p,q=H['cvi']*m,H['cvo']*m
    q1=ap(K,q)
    span=math.sqrt(max(0.,np.dot(q-p,q-p)-(q1[0]-p[0])**2-(q1[2]-p[2])**2))
    p1=V(p[0],q1[1]-side*span,p[2])
    return aim(p,q,p1,q1)

def front(h, H=HP):
    """the body stands h mm above N at the front axle; all moves are seen from the body"""
    k0 = H['bu']-H['bl']; ua = H['u2']-H['u1']
    def sol(q):
        TL, TU = about(H['a'], AX, q[0]), about(H['u1'], ua, q[1]); l, u = ap(TL, H['bl']), ap(TU, H['bu']); A = aim(H['bl'], H['bu'], l, u); k = (u-l)/L_(u-l); return TL, TU, mul(about(l, k, q[2]), A), l, u
    def f(q): TL, TU, K, l, u = sol(q); return [L_(u-l)-L_(k0), ap(K, H['hub'])[2]-(HUB-h), L_(ap(K, H['te'])-H['ri'])-L_(H['te']-H['ri'])]
    r = least_squares(f, [0,0,0], x_scale=[.1,.1,.02], xtol=1e-14, ftol=1e-14, gtol=1e-14); TL, TU, K, l, u = sol(r.x); s = ap(TL, H['sbl']); L0 = L_(H['sbu']-H['sbl'])
    g = least_squares(lambda t: [L_(ap(about(H['sbx'], Y, t[0]), H['sbu'])-s)-L0], [0]); S = about(H['sbx'], Y, g.x[0]); e = ap(TL, H['sb'])
    return dict(L=TL, U=TU, K=K, C=cv_motion(K,H=H), S=S, T=aim(H['ri'], H['te'], H['ri'], ap(K, H['te'])), P=aim(H['sb'], H['st'], e, H['st']), Q=aim(H['st'], H['sb'], H['st'], e)), float(np.abs(r.fun).max()), r.x, H['ri']
def prop_motion(A, H=HP):
    """Rigid rear propeller tube and slip yoke between moving Cardan joints.

    The shaft changes length at the front splines. Pivot the slip yoke
    about the fixed cross, and the tube about the axle cross. In the
    parked suspension view the flange yokes do not rotate on the pinions.
    Split the resulting small roll mismatch between both cup clearances.
    """
    unit=lambda v:v/L_(v)
    p,q=H['pt'],H['pd']
    q1=ap(A,q)
    u0,u=unit(q-p),unit(q1-p)
    y0=unit(Y-u0*(Y@u0))
    z0=unit(np.cross(V(1,0,0),y0))
    z1=A[0]@z0
    y=unit(np.cross(z0+z1,u))
    def frame(x,y):return np.column_stack((x,y,np.cross(x,y)))
    R=frame(u,y)@frame(u0,y0).T
    def spider(c,c1,z):
        # The cross stays square to the flange even as pinion tilt varies.
        J=frame(unit(y-z*(y@z)),z)@frame(y0,z0).T
        return J,c1-J@c
    return {'propSlip':(R,p-R@p),'propTube':(R,q1-R@q),
            'propFront':spider(p,p,z0),'propRear':spider(q,q1,z1)}

def rear(h, H=HP):
    P = [(H['g'], H['ga']), (H['i'], H['ia'])]; P += [(p*[1,-1,1], q*[1,-1,1]) for p, q in P]+[(H['j'], H['ja'])]; c = H['rax']
    def T(q): R = rot(V(1,0,0), q[3])@rot(Y, q[4])@rot(V(0,0,1), q[5]); return R, c+q[:3]-R@c
    def f(q): t = T(q); return [L_(ap(t, b)-a)-L_(b-a) for a, b in P]+[ap(t, c)[2]-(HUB-h), q[3]*3000]
    r = least_squares(f, np.zeros(6), x_scale=[1,1,1,.01,.01,.01], xtol=1e-14, ftol=1e-14, gtol=1e-14); A = T(r.x); L0 = L_(H['rbu']-H['rb'])
    g = least_squares(lambda t: [L_(ap(mul(A, about(H['rbx'], Y, t[0])), H['rb'])-H['rbu'])-L0], [0]); out = dict(A=A, B=mul(A, about(H['rbx'], Y, g.x[0])))
    for s, m in (('L', V(1,1,1)), ('R', V(1,-1,1))): p, q = H['rsb']*m, H['rst']*m; e = ap(A, p); out['X'+s] = aim(p, q, e, q); out['Z'+s] = aim(q, p, q, e)
    return out, float(np.abs(r.fun).max()), r.x, g.x[0]
# ---- which part moves with what. '' is the body. One name: moves as one piece. (from, to, p, q, s0, s1): the part bends between two bodies,
# weight 0 up to s0 and 1 from s1 along the line p to q. 'slide': the inner tube (radius under r, below s1) stays with the lower end
FS, RS = 'LUKPQTC', 'XZ'
def shock_axis(front):
    """Outward from the axle pin or lower arm through the bolt head."""
    if front:return V(-1,0,0)
    dx,_,dz=HP['rst']-HP['rsb']
    direction=V(-dz,0,dx)
    return direction/np.linalg.norm(direction)
def spec():
    H = HP; up = V(0,0,1); w = {}
    for n in ('Steering knuckle', 'Steering knuckle bush', 'Steering knuckle oil seal', 'Front axle hub', 'Front brake disc', 'Front brake caliper', 'Front brake bleeder cap', 'Front brake bleeder plug', 'Steering knuckle needle bearing', 'Front drive flange', 'Front drive shaft snap ring', 'Front drive flange cap', 'Front brake dust cover', 'Front brake pistons', 'Front brake pads', 'Front pad shims and retainers', 'Front pad pins and clip', 'Front hub nuts', 'Front wheel and tire', 'Front tire pressure valve and transmitter', 'Front wheel center cap', 'Steering knuckle arm'): w[n] = ('K',)
    for n in ('Front hub inner bearing', 'Front hub inner bearing cup', 'Front hub outer bearing', 'Front hub outer bearing cup', 'Front hub oil seal', 'Front hub claw washer', 'Front hub adjusting nut', 'Front hub lock washer', 'Front hub lock nut'): w[n] = ('K',)
    for n in ('Front lower suspension arm','Torsion bar torque arm',
              'Torsion bar torque arm bolt','Torsion bar torque arm nuts'): w[n] = ('L',)
    axis=H['bu']-H['bl'];axis=axis/np.linalg.norm(axis)
    for t,b,p in [('upper','U',H['bu']),('lower','L',H['bl'])]:
        n='Front '+t+' ball joint '
        w[n+'stud']=('K',)
        w[n+'nut and cotter pin']=('K',)
        w[n+'dust cover']=(b,'K',p,p-axis*32,.58,.91)
    w['Front upper suspension arm'] = ('U',); w['Front stabilizer bar'] = ('S',); w['Front shock absorber'] = ('P', 'Q', H['sb'], H['st'], .30, .62, dict(r=28.5)); w['Front stabilizer link'] = ('L', 'S', H['sbl'], H['sbu'], .29, .66)
    # Keep the teeth locked to each socket. Twist only the shaft.
    w['Torsion bar spring'] = ('L', '', H['b']+AX*124, H['anc'], 0, .95)
    w['Front lower arm bushing No.1'] = ('','L', H['a'],H['b'],0,1,
        dict(sleeve=[13.75,22.8]))
    w['Front lower arm bushing No.2'] = ('L','', H['a'],H['b'],0,1,
        dict(sleeve=[13.9,20.65]))
    w['Lower arm pivot bolt, rear'] = ('L',)
    # C follows the two CV centres and keeps the shaft straight in
    # steering and suspension travel. Only the rubber bellows bend.
    for n in ('',' inner race',' cage',' balls',' inner race snap ring'):
        w['Front drive shaft'+n] = ('C',)
    for n in ('outboard joint','hub dust seal'):
        w['Front drive shaft '+n] = ('K',)
    w['Front drive shaft inboard boot'] = ('', 'C', V(0,433,0), V(0,493,0), 0, 1)
    w['Front drive shaft outboard boot'] = ('C', 'K', V(0,612,0), V(0,664,0), 0, 1)
    # Keep the adjuster on the rod and the tapered stud on the knuckle.
    # The narrow transition lies inside the dust cover. Both clamp
    # lands stay rigid so only the bellows accommodate the rack stroke.
    w['Tie rod end'] = ('T', 'K', H['te'], H['te']+V(0,4,40), .39, .51)
    w['Steering rack end'] = ('G', 'T', H['ri'], H['te'], .035, .062)
    w['Steering rack boot'] = ('', 'T', V(0,262,0), V(0,405,0), 0, 1)
    w['Steering rack'] = ('G',)
    for n, b in (('Cruise control switch', 'W'), ('Steering wheel', 'W'), ('Steering wheel pad (airbag)', 'W'), ('Steering main shaft', 'W'), ('Steering upper intermediate shaft', '1'), ('Steering sliding yoke', '1'), ('Steering intermediate shaft', '2'), ('Steering control valve', '3'), ('Steering shaft lower joint', '3'), ('Steering upper joint cross', '4'), ('Steering lower joint cross', '5')): w[n] = (b,)
    for n in ('Steering wheel nut','Steering wheel lower cover No.2',
            'Steering wheel lower cover No.3','Steering wheel pad screw',
            'Spiral cable wheel leads'):
        w[n]=('W',)
    # One frame eye near y484 and a crimp stay on the knuckle at y666.
    # Flex between the crimps. The banjo and knuckle stay move together.
    w['Front brake flexible hose'] = ('', 'K', V(0,536,0), V(0,642,0), 0, 1)
    # RM000001B2I000X. The lower pair follows the steering knuckle and
    # the upper pair the arm. Flex back to the stationary apron clip.
    w['Front speed sensor'] = ('U', 'K', V(26,587,684), V(-26,614,615), 0, 1,
                               dict(fixed=[85,162]))
    w['AHC height sensor, front'] = ('', 'U', V(200,0,0), V(124,0,0), 0, 1)
    for n in ('Rear axle housing', 'Rear differential carrier', 'Rear axle hub', 'Rear brake disc', 'Rear brake caliper', 'Rear brake bleeder cap', 'Rear brake bleeder plug', 'Rear brake backing plate', 'Parking brake shoes', 'Parking brake shoe strut and adjuster', 'Parking brake shoe springs', 'Parking brake shoe lever', 'Parking brake bellcrank', 'Rear caliper torque plate', 'Rear brake piston', 'Rear caliper sliding pins', 'Rear brake pads', 'Rear pad shims and support plates', 'Rear caliper hose', 'Rear axle brake tube', 'Rear hub nuts', 'Rear wheel and tire', 'Rear tire pressure valve and transmitter', 'Rear wheel center cap', 'Rear stabilizer bar bracket', 'Rear axle shaft', 'Rear differential ring gear and case', 'Rear differential drive pinion', 'Rear differential side gear, left', 'Rear differential side gear, right', 'Rear differential pinion 1', 'Rear differential pinion 2', 'Rear differential pinion 3', 'Rear differential pinion 4', 'Rear differential spider', 'Rear differential filler plug', 'Rear differential drain plug', 'Rear propeller shaft flange yoke, rear'): w[n] = ('A',)
    w['Rear stabilizer bar'] = ('B',); w['Rear stabilizer link'] = ('B', '', H['rb'], H['rbu'], .26, .8); w['Rear lower control arm'] = ('', 'A', H['g'], H['ga'], .05, .95); w['Rear upper control arm'] = ('', 'A', H['i'], H['ia'], .1, .9)
    # The rubber mounting seat rocks about the shock pivot. Apply
    # full tilt at the hose flange, fading it out along the approach.
    for end,bone in [('front','Q'),('rear','Z')]:
        for k in ('top nut','upper cushion','lower cushion'):
            w[end.title()+' shock '+k]=(bone,)
        for k in ('O-ring','backup ring'):
            w['AHC hose '+k+', '+end]=(bone,)
    w['AHC pressure hose, front']=('','Q',V(140,0,0),V(-12,0,0),0,1)
    w['AHC pressure hose, rear']=('','Z',V(2520,0,0),V(2630,0,0),0,1)
    w['Rear lateral control rod'] = ('', 'A', H['j'], H['ja'], .03, .97); w['Rear coil spring'] = ('A', '', V(2811,460,446), V(2811,460,634), 0, 1); w['Rear shock absorber'] = ('X', 'Z', H['rsb'], H['rst'], .30, .62, dict(r=27.5))
    # Use the same radial selector as the shock tubes. Measure from
    # the rear cross toward the front so the 18.3 mm spline tips travel
    # with the tube inside the 18.6 mm bore of the forward slip yoke.
    length=L_(H['pd']-H['pt'])
    w['Rear propeller shaft'] = ('propTube','propSlip',H['pd'],H['pt'],
                                 1.-172./length,1.-60./length,dict(r=18.45))
    w['Rear propeller shaft spider, front'] = ('propFront',)
    w['Rear propeller shaft spider, rear'] = ('propRear',)
    # The rear height sensor case is secured to the crossmember. The
    # link stud follows the same fraction of travel as the upper arm.
    w['AHC height sensor, rear'] = ('', 'A', V(2664,0,0), V(2700,0,0), 0, 1,
                               dict(along=[float(.9*H['i'][0]+.1*H['ia'][0]),
                                           float(.1*H['i'][0]+.9*H['ia'][0])]))
    w['Rear brake flexible hose'] = ('', 'A', V(2648,0,0), V(2780,0,0), 0, 1)
    w['Rear axle brake hose bracket'] = ('A',)
    # Steel fasteners and inner sleeves stay seated. The elastomer at
    # each lower eye flexes between its pivot and the shock body.
    for first in (True,False):
        name='Front' if first else 'Rear'
        pivot,body=('L','P') if first else ('A','X')
        origin=H['sb' if first else 'rsb']
        w[name+' shock lower bolt']=(pivot,)
        if first:w[name+' shock lower nut']=(pivot,)
        w[name+' shock lower bush']=(pivot,body,origin,origin+100*shock_axis(first),
            0,1,dict(sleeve=[10.55,20.2] if first else [11.95,17.6]))
    # The rear ABS lead travels on the axle and upper arm until it loops
    # up to the frame. Keep the two arm clips with the arm pivots in X.
    w['Rear speed sensor'] = ('', 'A', V(0,0,584), V(0,0,544), 0, 1,
                              dict(along=[float(H['i'][0]),float(H['ia'][0])]))
    # The one clip set includes fixed holders and six at the axle.
    w['Brake tube clamps'] = ('', 'A', V(2680,0,0), V(2770,0,0), 0, 1)
    w['Rear caliper hose bracket'] = ('A',)
    for n in ('Parking brake cable','Parking brake equalizer'):w[n]=('A',)
    # The cable casing stays by the floor crossmember. Only the exposed
    # adjusting rod and clevis travel towards the equalizer pin.
    w['Parking brake cable, front']=('', 'A', V(2488,0,0), V(2609,0,0), 0, 1)
    return w
def rig_of(part, side):
    w = spec().get(part)
    if not w: return None
    n = lambda b: b+side if b and b in FS+RS and side else b; m = V(1,-1,1) if side == 'R' else V(1,1,1); d = dict(a=n(w[0]))
    if len(w) > 1: d.update(b=n(w[1]), p=[round(float(v), 2) for v in w[2]*m], q=[round(float(v), 2) for v in w[3]*m], s=[w[4], w[5]], **(w[6] if len(w) > 6 else {}))
    return d
STEP = list(range(-60, 61, 10))
def mir(T): m = np.diag([1,-1,1]); return m@T[0]@m, m@T[1]
def poses(h):
    """moves of every body at height h, in vehicle axes"""
    F, R = front(h)[0], rear(h)[0]; out = {'S': F['S'], 'A': R['A'], 'B': R['B']}
    out.update(prop_motion(R['A']))
    for k in FS: out[k+'L'] = F[k]; out[k+'R'] = mir(F[k])
    for k in RS: out[k+'L'] = R[k+'L']; out[k+'R'] = R[k+'R']
    for k in 'GW12345': out[k] = I0
    return out
def variable_pitch(u):
    return u*(1+PROGRESSION*(1-u*u))

def cardan(c,drive,driven,a):
    """Orthogonal trunnions, each normal to its own shaft axis."""
    unit=lambda v:v/np.linalg.norm(v)
    drive,driven=unit(drive),unit(driven)
    e=unit(np.cross(drive,driven))
    def frame(x):
        y=unit(np.cross(driven,x))
        return np.column_stack((x,y,np.cross(x,y)))
    p,q=frame(e),frame(rot(drive,a)@e)
    r=q@p.T
    angle=math.atan2(driven@np.cross(p[:,1],q[:,1]),p[:,1]@q[:,1])
    return angle,(r,c-r@c)

def column_pose(s):
    # Positive rack displacement is vehicle left. Looking forward
    # from the driver, the top of the rim then moves to the left.
    a=-variable_pitch(s/RACK)*TURNS*math.pi
    b,upper=cardan(J1,WA,J1-J2,a)
    d,lower=cardan(J3,J2-J3,J3-PB,b)
    pose={k:about(*SPIN[k],v) for k,v in zip('W123',(a,b,b,d))}
    pose.update({'4':upper,'5':lower})
    return pose

def steered(M, s):
    """pose M with the rack moved s mm to the left: both wheels turn left when s is above 0, about the lines through their ball joints until the tie rods fit"""
    H = HP; out = dict(M); ang = {}
    for k, m in (('L', V(1,1,1)), ('R', V(1,-1,1))):
        K, ri, te, bl, bu = M['K'+k], H['ri']*m+V(0,s,0), H['te']*m, H['bl']*m, H['bu']*m; ln = L_(H['te']-H['ri']); q = 0.
        for _ in range(30):
            f = lambda a: L_(ap(K, ap(about(bl, bu-bl, a), te))-ri)-ln; d = f(q)/((f(q+1e-5)-f(q-1e-5))/2e-5); q -= d
            if abs(d) < 1e-10: break
        out['K'+k] = mul(K, about(bl, bu-bl, q)); out['T'+k] = aim(H['ri']*m, te, ri, ap(out['K'+k], te)); ang[k] = math.degrees(q)
    for k,sg in (('L',1),('R',-1)): out['C'+k]=cv_motion(out['K'+k],sg)
    out['G'] = (np.eye(3), V(0,s,0))
    out.update(column_pose(s))
    return out, ang
def pose2(f, r):
    """front of the body raised by f, rear by r (mm)"""
    F, R = poses(f), poses(r); return {k: (F if k in FRONT else R)[k] for k in F}
def moved(P, d, M):
    """points of a part (rig_of) in the pose M"""
    f = lambda b: P if not b else P@M[b][0].T+M[b][1]
    if 'b' not in d: return f(d['a'])
    p, q = np.array(d['p']), np.array(d['q']); u = q-p; L = np.linalg.norm(u); u /= L; t = (P-p)@u/L; w = np.clip((t-d['s'][0])/(d['s'][1]-d['s'][0]), 0, 1)
    if 'r' in d: rad = np.linalg.norm(P-p-np.outer((P-p)@u, u), axis=1); w = np.where((t < d['s'][0]) | ((t < d['s'][1]) & (rad < d['r'])), 0, 1)
    if 'sleeve' in d:
        a,b=d['sleeve']
        rad=np.linalg.norm(P-p-np.outer((P-p)@u,u),axis=1)
        w=np.clip((rad-a)/(b-a),0,1)
    if 'along' in d:
        x0,x1=d['along']
        w *= np.clip((P[:,0]-x0)/(x1-x0),0,1)
    w = (w*d.get('k', 1))[:, None]
    moved_points=f(d['a'])*(1-w)+f(d['b'])*w
    if 'fixed' in d:
        x0,x1=d['fixed']
        moved_points+=(P-moved_points)*np.clip((P[:,0]-x0)/(x1-x0),0,1)[:,None]
    return moved_points
FRONT = [k+s for k in FS for s in 'LR']+['S']+list('GW12345')
LO, HI = (-50, -40), (40, 50)          # Toyota: height against N at the front and the rear
def table():
    """for the viewer: 12 numbers per body and step, rows of the 3 x 4 matrix in the scene axes (y, z, -x) in metres"""
    P = np.array([[0,1,0],[0,0,1],[-1,0,0]], float); T = {}
    for h in STEP:
        for k, (R, t) in poses(h).items(): r = P@R@P.T; q = P@t/1000; T.setdefault(k, []).append([round(float(v), 7) for i in range(3) for v in (*r[i], q[i])])
    f = lambda v: [round(float(x)/1000, 6) for x in P@v]; g = lambda v: [round(float(x), 7) for x in P@(v/L_(v))]
    return dict(step=STEP, front=FRONT, m=T, steer=dict(rack=RACK/1000, turns=TURNS, progression=PROGRESSION, ri=f(HP['ri']), te=f(HP['te']), cvi=f(HP['cvi']), cvo=f(HP['cvo']), bl=f(HP['bl']), bu=f(HP['bu']), spin={k: [f(c), g(a)] for k, (c, a) in SPIN.items()}))
if __name__ == '__main__':
    H = HP; print({k: [round(float(x), 1) for x in v] for k, v in H.items()}); k = H['bu']-H['bl']
    print('A-B', HUB-H['a'][2], 'C-D', HUB-H['g'][2], 'caster', round(math.degrees(math.atan2(k[0], k[2])), 2), 'steering axis', round(math.degrees(math.atan2(-k[1], k[2])), 2))
    for h in (-50, -25, 0, 20, 40):
        F, e, q, _ = front(h); K = F['K']; ax = K[0]@Y; c = ap(K, H['hub']); sh = L_(ap(F['L'], H['sb'])-H['st']); print(f"front {h:4d}: error {e:.1e} lower arm {math.degrees(q[0]):6.2f} upper {math.degrees(q[1]):6.2f} deg, camber {math.degrees(math.asin(ax[2]))*-1:5.2f} toe {math.degrees(math.asin(ax[0])):5.2f} deg, half track {c[1]-810:5.1f}, shock {sh:.1f}")
    for r in (-89, -45, 45, 89): print('rack', r, {k: round(v, 2) for k, v in steered(poses(0), r)[1].items()})
    for h in (-40, 0, 25, 50): A, e, q, t = rear(h); c = ap(A['A'], H['rax']); print(f"rear {h:4d}: error {e:.2f} axle moves back {c[0]-2850:.1f} left {c[1]:.1f}, pinion turns {math.degrees(q[4]):.2f} deg, stabilizer {math.degrees(t):.2f}, shock {L_(ap(A['XL'], H['rsb'])-H['rst']):.1f}")
