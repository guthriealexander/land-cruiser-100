"""Height control (AHC, active height control), the hydraulic option of the 2006 truck.
RM0010U 2006 DUA000X, DUB000X, DU9000X, DU5000X, DTW000X,
the suspension component plates, EM0011U, NCF and EPC 480651M.
The two feet of the pump attenuator follow the RH rail. One uses the
DI-14 sheet B nut. Case shapes, clip positions and line runs are
illustrative. Mark the pipes on the truck before removal.
The lines in lc_ahc_lines.json share their ports and fillets with
the viewer flow display. route_ahc.py aids rerouting after frame edits."""
import json, os
from lc_panels import *
from lc_lib import part, lathe_v, lathe_x, bolt, pipe
from lc_mat import RESERV, BRASS
A = 'Height control (AHC)'; G = 'Height control'; TAU = 2*math.pi; HERE = os.path.dirname(os.path.abspath(__file__))
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)
def frame3(d): d = unit(d); s = unit(np.cross((0, 0, 1), d)); return d, s, np.cross(d, s)          # along, to the side, up
def turned(name, o, d, prof, mat, seg=28, mirror=False):
    """round body: (distance along d, radius)"""
    d, s, u = frame3(d); o = np.array(o, float); loft(name, [[o+d*t+r*(math.cos(w)*s+math.sin(w)*u) for w in np.linspace(0, TAU, seg, endpoint=False)] for t, r in prof], mat, G, mirror=mirror)
def block(name, o, d, a, b, mat, bevel=3, mirror=False):
    """box between corners a and b, given as (along, side, up)"""
    d, s, u = frame3(d); o = np.array(o, float); e = min(bevel, *(abs(q-p)*.45 for p, q in zip(a, b)))
    R = []
    for t, k in ((a[0], e), (a[0]+e, 0), (b[0]-e, 0), (b[0], e)): R.append([o+d*t+s*p+u*q for p, q in ((a[1]+k+e,a[2]+k),(b[1]-k-e,a[2]+k),(b[1]-k,a[2]+k+e),(b[1]-k,b[2]-k-e),(b[1]-k-e,b[2]-k),(a[1]+k+e,b[2]-k),(a[1]+k,b[2]-k-e),(a[1]+k,a[2]+k+e))])
    return loft(name, R, mat, G, mirror=mirror)
def at(o, d, p): d, s, u = frame3(d); return tuple(np.array(o, float)+d*p[0]+s*p[1]+u*p[2])
# ---- places: origin of each actuator (centre of its body) and the direction in which its globe points (rearward, along the rail)
FA, FD = (972, 656, 492), (1, .2, 0); RA, RD = (1864, 716, 492), (1, 0, 0)
ACC = (1232, 716, 478); VAL = (1045, 458, 518); ATT = (401, -442, 620); PUMP = (362, -598, 946)  # pump-local drawing coordinates
# Fit from phone views 1050, 1140 and 2590. The mounting feet remain
# on the apron shelf and the unseen pump placement is illustrative.
PUMP_SHIFT = (-60, -14, 0)
def ports(o, d): return dict(inlet=at(o, d, (18, -22, 34)), outlet=at(o, d, (-14, -22, 34)))
def rail_out(x):
    from lc_frame import sect, XF, K, hy
    return hy(sect(1260+(x-XF)/K)[0])
def actuator(name,o,d,R,L):
    import lc_ride
    lc_ride.actuator(name,o,d,R,L)
def corners():
    # Approximate radius and shell length, excluding the neck and top cap.
    actuator('front',FA,FD,60,94)
    actuator('rear',RA,RD,64,101.6)
def central():
    import lc_ride
    lc_ride.central()
    with part('AHC pump attenuator',A,'estimated',40,
              'Two bolts with collars and cushions','18',out=(0,0,1)):
        attenuator()

def attenuator():
    # RM0010U RM000001DU5000X and plate 480651M. One vertical inlet,
    # a larger axial outlet and a horizontal gas chamber on a saddle.
    # The first foot follows the DI-14 B point on the right rail.
    from lc_frame import turn,sect,XF,K,hz
    from lc_plenum import drill
    from lc_ride import SHELL,CAST,TAG
    from lc_engine import BOLT
    body=loft('manifold',[[(x,y,z)for y,z in ((-425,632),(-394,632),
         (-389,639),(-389,661),(-396,671),(-423,671),(-430,664),(-430,638))]
         for x in (390,423)],CAST,G)
    for p,d,r,h in ((ATI,(0,0,1),4.85,10.7),(ATO,(-1,0,0),6.3,14.7)):
        turn('port',p,d,[(-12,r),(-12,h),(-2,h),(-.1,h-1.2),(-.1,r)],CAST,26)
        drill(tube('port throat',[np.array(p)-np.array(d)*t for t in (-3,28)],r,CAST,G,18),body)
    c=(421,-411,653)
    axis=(1,0,.15)
    turn('attenuator',c,axis,[(0,.1),(0,16),(2,18),(6,18),(8,19.8),
          (11,21),(40,21),(45,20.4),(48,19.1),(53,15.2),(55,10),
          (56,5),(56,.1)],SHELL,34)
    turn('weld',c,axis,[(8,19.7),(9,21.35),(11,21.6),(12,20.6),(12,19.7)],CAST,34)
    turn('band',c,axis,[(22,20.96),(22,21.25),(38,21.25),(38,20.96)],TAG,32)
    turn('cap',c,axis,[(54,5.1),(54,7),(57,7),(57,5.1)],SHELL,22)
    for x,y,seat in ((401,-442,624.5),(447,-451,615)):
        q=1260+(x-XF)/K
        # The rail slopes under each rubber isolator.
        z=hz(sect(q)[2])
        h=z+3.65
        p=x,y,h
        turn('rubber',p,(0,0,1),[(0,5.8),(0,9.6),(1,10.8),(seat-h+6,10.8),
             (seat-h+7,10),(seat-h+7,5.8)],RUBBER,22)
        turn('collar',p,(0,0,1),[(.06,4.15),(.06,5.6),(seat-h+7.1,5.6),
             (seat-h+7.1,4.15)],STEEL,20)
        slope=(hz(sect(q+1)[2])-hz(sect(q-1)[2]))/(2*K)
        t=np.linspace(0,TAU,24,endpoint=False)
        foot=loft('rubber seat',[[(x+r*math.cos(a),y+r*math.sin(a),
               h+.15 if high else z+1.08+slope*r*math.cos(a))for a in t]
               for high,r in ((False,9.5),(True,9.5))],RUBBER,G)
        hole=tube('opening',[(x,y,z-5),(x,y,seat+11)],4.15,STEEL,G,18)
        drill(hole,foot)
        turn('mounting ear',(x,y,seat),(0,0,1),[(0,10.9),(0,14),(4,14),(4,10.9)],CAST,28)
        loft('saddle',[[(x+a,b,c)for b,c in
              ((y+11.25,seat),(y+22,seat),(y+25,seat+3),(y+25,634),
               (y+28,637),(-408,637),(-408,641),(y+26,641),(y+21,636),
               (y+21,seat+5),(y+20,seat+4),(y+11.25,seat+4))]
              for a in (-10,10)],CAST,G)
        bolt((x,y,seat+7.2),8,'z',1,G,BOLT)
        turn('shaft',p,(0,0,1),[(-2,.1),(-2,3.8),
             (seat-h+7.2,3.8),(seat-h+7.2,.1)],STEEL,16)

def pump_mount(service):
    # RM000001DU9000X §4. The opposed isolators fit slotted ears.
    # One vertical bolt with a sleeve supports the inboard side.
    from lc_frame import turn
    for s,x in ((-1,356),(1,390)):
        p=x,-658,944
        axis=(s,0,0)
        turn('cushion bolt',p,axis,[(0,.1),(0,7.8),(3,8),(4,4.5),
             (28,4.5),(28,.1)],service.CAST,20)
        turn('cushion',p,axis,[(4.15,4.65),(4.15,10.8),(6,12),
             (20,12),(20,4.65)],RUBBER,24)
        # Fluted isolator captured in a stamped cup.
        for i in range(10):
            v=TAU*i/10
            tube('flute',[(x+s*j,-658+11.8*math.cos(v),944+11.8*math.sin(v))
                  for j in (6,13)],.9,RUBBER,G,7)
        turn('holder',p,axis,[(12,12.9),(12,14.9),(14,14.9),(15,14),
             (26,14),(29,11.5),(29,5),(20.4,5),(20.4,12.9)],service.PHOS,24)
        turn('pin',p,axis,[(25,.1),(25,3),(40,3),(41,2.3),(41,.1)],STEEL,16)
        turn('washer',p,axis,[(32.5,3.1),(32.5,8.2),(33.5,8.2),
             (33.5,3.1)],service.PHOS,22)
        turn('nut',p,axis,[(33.54,3.1),(33.54,6.3),(38.8,6.3),
             (39,5.9),(39,3.1)],service.BOLT,6)
    p=(373,-571,894)
    turn('lower cushion',p,(0,0,1),[(-4,5),(-4,9.5),(-3,10),
         (-2.9,8.4),(.15,8.4),(.15,11),(8,11),(9.8,10.5),(9.8,5)],RUBBER,24)
    turn('collar',p,(0,0,1),[(-5.5,3.25),(-5.5,10),(-4.1,10),
         (-4.1,4.8),(9.8,4.8),(9.8,3.25)],STEEL,20)
    bolt((373,-571,888.4),6,'z',-1,G,service.BOLT)
    turn('shaft',p,(0,0,1),[(-6,.1),(-6,3),(15,3),(15,.1)],service.BOLT,16)
    # Thin support under the sensor for the harness retaining clip.
    q=(377,-557,912)
    bolt(q,6,'y',1,G,service.BOLT)
    turn('stay',q,(0,-1,0),[(0,3.15),(0,7.2),(4,7.2),(4,3.15)],service.PHOS,20)
    loft('stay',[[(x,y,z) for x,z in ((368,909),(371,904),(380,904),
           (383,909),(382,910),(379,906),(372,906),(369,910))]
           for y in (-558,-499)],service.PHOS,G)
    box('loop',(369,-508,903),(382,-505,905),service.PHOS,G,.5)
    box('cable support',(369,-503,905),(381,-498,912),BLACK,G,1.3)

def lower_bracket(service):
    # The three underside nuts and the fourth bolt clamp this pressed
    # assembly to the RH apron. Hole spacing and folds are estimates.
    from lc_frame import turn
    from lc_plenum import drill
    plate=[(315,-675),(337,-675),(351,-653),(397,-653),
           (409,-674),(427,-674),(432,-638),(427,-615),(420,-594),
           (392,-580),(388,-559),(381,-555),(365,-555),(355,-571),
           (321,-596),(314,-615)]
    stay=loft('plate',[[(x,y,z) for x,y in plate]for z in (891,894)],DARK,G)
    for x,y,r in ((373,-571,10.4),(377,-624,17.5),(336,-630,11.5),(407,-604,7.3)):
        drill(tube('opening',[(x,y,888),(x,y,896)],r,DARK,G,24),stay)
        if x!=373:
            turn('stamped rim',(x,y,894),(0,0,1),[(0,r),(0,r+2.5),
                 (1.2,r+2.2),(2,r+1),(2,r)],DARK,24)
    for s,x in ((-1,356),(1,390)):
        # Open top on the isolator slots permits the pump to lift away.
        wall=[(-675,892),(-675,942),(-670,953),(-662,953),(-662,944),
              (-661,941),(-658,940),(-655,941),(-654,944),(-654,953),
              (-648,953),(-643,950),(-640,939),(-636,914),(-618,895),
              (-617,892)]
        loft('mounting ear',[[(x+s*a,b,c)for b,c in wall]
             for a in (29.15,32.3)],DARK,G)
        for y in (-671,-642):
            loft('fold',[[(x+s*a,b,c)for a,c in ((29.5,893),(32,893),(32,922),
                 (30,925),(29.5,910),(22,896),(14,895),(14,893))]
                 for b in (y,y+3)],DARK,G)
    # Bent feet flatten against the stamped shelf, z 880 mm.
    for sx,sy,x,y in ((324,-637,269,-661),(342,-614,310,-584),
                        (402,-603,439,-586),(414,-650,445,-684)):
        u=unit([x-sx,y-sy,0]);v=np.array([-u[1],u[0],0])
        origin=np.array([sx,sy,0]);L=math.hypot(x-sx,y-sy)
        tab=loft('arm',[[origin+a*u+b*v+(0,0,z+t)for b,t in
                 ((-w,0),(w,0),(w,3),(-w,3))]
                 for a,w,z in ((0,13,891),(L*.32,12,890.5),
                     (L*.64,12,880.1),(L+5,12,880.1),(L+10,8,880.1))],
                     DARK,G,sharp=32)
        drill(tube('opening',[(x,y,878),(x,y,889)],4.25,DARK,G,18),tab)
        for sign in (-1,1):
            tube('hem',[origin+u*(L*a)+v*b*sign+(0,0,z) for a,b,z in
                 ((.05,11.6,894),(.30,11,893.5),(.66,11,883.15),(.94,11,883.15))],
                 1.36,DARK,G,9)
        p=x,y,883.18
        if x==269:
            bolt(p,8,'z',1,G,service.BOLT)
            turn('shaft',p,(0,0,-1),[(0,.1),(0,3.8),(3,3.8),(3,.1)],STEEL,16)
        else:
            turn('root',p,(0,0,-1),[(-1,.1),(-1,7.4),(0,7.4),
                 (0,3.9),(3.1,3.9),(3.1,.1)],DARK,20)
            # The adjoining apron is a single-sided sheet in this model.
            p=x,y,879.9
            turn('thread',p,(0,0,-1),[(0,.1),(0,3.9),(10,3.9),(11,3.3),(11,.1)],STEEL,16)
            turn('washer',p,(0,0,-1),[(0,4.1),(0,9.2),(1.2,9.2),(1.2,4.1)],STEEL,20)
            turn('nut',p,(0,0,-1),[(1.25,4.1),(1.25,7.45),(7.6,7.45),
                  (8,7.2),(8,4.1)],service.BOLT,6)

def pump_body(service):
    from lc_frame import turn
    from lc_plenum import drill
    service.ahc_motor()
    casting=service.CAST
    # Machined lands visible between the motor and the end cover. The
    # gallery, removable sensors and tank bolt seats have actual bores.
    housing=box('housing',(356,-645,904),(390,-561,986),casting,G,3)
    for x,y in ((372,-625),(372,-568)):
        turn('boss',(x,y,986),(0,0,1),[(-3,4.15),(-3,10),(4.3,10),
             (5.1,9),(5.1,4.15)],casting,22)
        drill(tube('opening',[(x,y,972),(x,y,990)],4.15,casting,G,18),housing)
    drill(tube('gallery',[(372,-598,959),(372,-598,989)],3.6,casting,G,20),housing)
    for p,r in (((374,-551,932),9.25),((374,-551,968),5.3)):
        x,y,z=p
        turn('boss',p,(0,1,0),[(-15,r),(-15,r+6.1),(-2,r+6.1),(0,r+5.5),
            (0,r)],casting,20)
        drill(tube('gallery',[(x,-581,z),(x,y+3,z)],r,casting,G,20),housing)
    box('mount',(356,-669,929),(390,-640,957),casting,G,3)
    loft('gusset',[[(x,y,z)for y,z in ((-666,938),(-646,925),(-630,909),
         (-630,983),(-656,981),(-665,958))]for x in (357,364)],casting,G)
    # Three lobes around the plated motor-pump cover. Keep those bolts
    # distinct from the two pump mounts and the reservoir screws.
    cover=mat('AHC pump end cap',(156,139,93),.69,.38)
    q=390,-598,946
    cap=turn('cover',q,(1,0,0),[(0,.1),(0,39.2),(4.2,39.2),(6.5,36.5),
             (37,36.5),(41,34),(43,29),(43,.1)],cover,40)
    for off in (-1,1):
        box('pressing',(432,-598+off*9-11,945),(434.3,-598+off*9+11,947),cover,G,.6)
        box('pressing',(432,-599,946+off*9-11),(434.3,-597,946+off*9+11),cover,G,.6)
    for a in (.08,2.27,4.37):
        p=(390,-598+39.8*math.cos(a),946+39.8*math.sin(a))
        turn('flange',p,(1,0,0),[(0,.1),(0,8.5),(5.4,8.5),
             (6.2,7.5),(6.2,.1)],cover,22)
        bolt((396.3,p[1],p[2]),6,'x',1,G,service.BOLT)
    turn('temperature port',(412,-555,954),(0,1,0),[(-14,6.3),(-14,12),
         (-2,11.5),(0,10.8),(0,6.3)],cover,22)
    drill(tube('opening',[(412,-579,954),(412,-555,954)],6.3,cover,G,18),cap)
    pump_mount(service)

def supply():
    import lc_underhood as service
    from lc_frame import turn
    import bpy
    from lc_lib import to_b
    from mathutils import Vector
    before=set(bpy.data.objects)
    x, y, z = PUMP
    with part('AHC pump and motor', A, 'estimated', 60,
              'Two nuts and one bolt with cushions and holders',out=(0,0,1)):
        pump_body(service)
    with part('AHC pump bracket', A, 'estimated', 60,
              'One bolt and three nuts to body','18',out=(0,0,-1)):
        lower_bracket(service)
    with part('AHC fluid pressure sensor',A,'estimated',60,
              'Thread in the pump housing','44',out=(0,1,0)):
        p=(374,-550.9,932)
        turn('thread',p,(0,1,0),[(-15,2.8),(-15,8.6),(-1,8.6),(-1,2.8)],STEEL,26)
        for i in range(8):
            h=-14+1.4*i
            turn('crest',p,(0,1,0),[(h,8.6),(h+.45,9.04),(h+.9,8.6)],STEEL,20)
        turn('shoulder',p,(0,1,0),[(-1.5,2.8),(-1.5,8.8),(0,8.8),(0,14.7),
             (2,14.7),(3,14.3),(3,2.8)],STEEL,24)
        turn('flats',p,(0,1,0),[(3,.1),(3,15.4),(11,15.4),(12,14.2),(12,.1)],STEEL,6)
        turn('sender',p,(0,1,0),[(11,.1),(11,13.6),(24.5,13.6),
             (27,12),(28,10.8),(33.5,10.8),(33.5,.1)],service.SATIN,28)
        turn('rolled lip',p,(0,1,0),[(21,13.4),(22,14.2),(24,14.2),(24.6,13.4)],DARK,26)
        service.connector('F20',(374,-495,932),'+y',24,19,23,service.OPAQUE)
    with part('AHC fluid temperature sensor',A,'estimated',60,
              'Thread in the pump cover','22',out=(0,1,0)):
        p=(412,-554.95,954)
        turn('bulb',p,(0,1,0),[(-19,.1),(-19,2),(-17,3.4),(-12,3.4),
             (-12,5.65),(0,5.65),(0,10),(1.5,10),(1.5,.1)],BRASS,24)
        for i in range(6):
            h=-11+1.36*i
            turn('crest',p,(0,1,0),[(h,5.65),(h+.48,6),(h+.96,5.65)],BRASS,18)
        turn('flats',p,(0,1,0),[(1.5,.1),(1.5,11.05),(7,11.05),
             (8,10.15),(8,.1)],BRASS,6)
        turn('sender',p,(0,1,0),[(8,.1),(8,8.4),(13,8.4),(13.8,7.5),
             (21.8,7.5),(21.8,.1)],STEEL,22)
        service.connector('T24',(412,-511,954),'+y',21,17,23)
    with part('AHC reservoir bracket',A,'estimated',55,'2 bolts and 3 cushions','12',
              (0,0,1),'AHC fluid reservoir'):
        service.ahc_reservoir_bracket()
    with part('AHC fluid reservoir', A, 'estimated', 60, '2 side bolts, new grommet', '6.9', (0, 0, 1)):
        # The tank projects forward over the motor. Flared center seam
        # and rounded top follow the visible outer shell. Pump outlet,
        # three lower cushions and side-mount ears retain their datums.
        def ring(q,k,front=268):
            return [(a,b,q) for a,b in rr(front+k,448-k,-679+k,-526-k,16)]
        tank=loft('tank',[ring(1007,8,276),ring(1013,5,276),
                  ring(1079,3),ring(1085,3),ring(1086,-3),ring(1093,-3),
                  ring(1094,3),ring(1158,4),ring(1168,7),ring(1173,12),
                  ring(1176,19)],service.OPAQUE,G)
        from lc_plenum import drill
        drill(loft('inside',[ring(1025,10,276),ring(1030,7,276),
                   ring(1085,6),ring(1157,7),ring(1165,10),
                   ring(1172,20)],service.OPAQUE,G),tank)
        drill(tube('filler',[(344,-604,1158),(344,-604,1186)],
                   22.1,service.OPAQUE,G,40),tank)
        drill(tube('feed',[(372,-598,999),(372,-598,1036)],
                   7.9,service.OPAQUE,G,22),tank)
        service.ahc_reservoir()
        for k in range(16):
            w=20 if k%5==0 else 12
            zz=1021+k*6.46
            box('graduation',(x-30,y+68,zz),(x-30+w,y+71,zz+1.2),DARK,G)
        for zz in (1021,1118):box('mark',(x-2,y+66,zz-1),(x+44,y+70.8,zz+1.6),DARK,G)
    with part('AHC reservoir cap and cover',A,'estimated',55,'Turn cap and cover together',out=(0,0,1)):
        service.ahc_lid()
    with part('AHC reservoir strainer',A,'estimated',55,out=(0,0,1),move='AHC reservoir cap and cover'):
        service.ahc_strainer()
    with part('AHC reservoir grommet',A,'estimated',55,'Renew after removal',out=(0,0,-1),move='AHC fluid reservoir'):
        service.ahc_grommet()
    # Include each plug, bracket and Boolean tool in the fitted pump frame.
    shift=Vector(to_b(PUMP_SHIFT))
    for obj in bpy.data.objects:
        if obj.type=='MESH' and obj not in before:obj.location+=shift

def rr(x0, x1, y0, y1, r, n=5): return [(cx+r*math.cos(t0+k*math.pi/2/n), cy+r*math.sin(t0+k*math.pi/2/n)) for cx, cy, t0 in ((x1-r,y1-r,0),(x0+r,y1-r,math.pi/2),(x0+r,y0+r,math.pi),(x1-r,y0+r,1.5*math.pi)) for k in range(n+1)]
def control():
    import lc_ride
    lc_ride.sensors()
    with part('AHC height and damping switches', A, 'estimated', 40, 'clips', out=(0, 0, 1)):
        import lc_controls
        lc_controls.tems(G)
# Inboard-facing pump outlet and end port on the control block.
fp, rp = ports(FA, FD), ports(RA, RD); M_ = lambda p: (p[0], -p[1], p[2])
PP = tuple(np.array((374, -550.9, 968))+PUMP_SHIFT); VP = {k: (VAL[0]+a, VAL[1]+(24 if abs(a)<22 else 9), VAL[2]+30) for k, a in (('fl', -44), ('fr', -15), ('rl', 15), ('rr', 44))}
VP['supply']=(VAL[0]-62.1,VAL[1]+16,VAL[2]-15)
ACP = dict(inlet=(ACC[0]+48, ACC[1]-20, ACC[2]+40), outlet=(ACC[0]+58, ACC[1]+14, ACC[2]+40)); SF, SR = (-45.2,474.6,869.3), (2660,473,703)
ATI,ATO=(405,-412,676),(383,-412,651)
LINES = {'AHC line, pump to attenuator': (PP, ATI, 3.6), 'AHC line, attenuator to accumulator': (ATO, ACP['inlet'], 3.6), 'AHC line, accumulator to control valve': (ACP['outlet'], VP['supply'], 3.6),
 'AHC line, front L': (VP['fl'], fp['inlet'], 3.2), 'AHC line, front R': (VP['fr'], M_(fp['inlet']), 3.2), 'AHC line, rear L': (VP['rl'], rp['inlet'], 3.2), 'AHC line, rear R': (VP['rr'], M_(rp['inlet']), 3.2),
 'AHC pressure hose, front L': (fp['outlet'], SF, 6.5), 'AHC pressure hose, front R': (M_(fp['outlet']), M_(SF), 6.5), 'AHC pressure hose, rear L': (rp['outlet'], SR, 6.5), 'AHC pressure hose, rear R': (M_(rp['outlet']), M_(SR), 6.5)}
def lines():
    f = HERE+'/lc_ahc_lines.json'
    if not os.path.exists(f): return
    for n, p in json.load(open(f)).items():
        a, b, r = LINES[n]; hose = 'hose' in n; p = np.array(p); q = np.array(fil(p, 26 if hose else 18))
        def body(m=False):
            tube('line',q,r,RUBBER if hose else STEEL,G,12,m,transport=True)
            for i,e in enumerate((q[0],q[-1])):
                if i and hose:continue
                from lc_frame import turn
                direction=(-1,0,0) if i and n.endswith('to control valve') else (0,0,1)
                if not i and n.endswith('pump to attenuator'):direction=(0,1,0)
                if not i and n.endswith('to accumulator'):direction=(-1,0,0)
                large=(not i and hose) or n.endswith('to accumulator')
                radius=12.5 if large else 8.6
                turn('flare nut',e,direction,[(0,r+.12),(0,radius),(11,radius),
                     (13,radius-.9),(13,r+.12)],BRASS,6,m)
                turn('ferrule',e,direction,[(12,r),(12,r+1.7),
                     (16,r+1.7),(16,r)],STEEL,18,m)
            if hose:
                import lc_ride
                # Pressed metal end sleeves. Use the curved centerline
                # for the crimp transitions, including both rear bends.
                for segment in (q,q[::-1]):
                    travel=np.r_[0,np.linalg.norm(np.diff(segment,axis=0),axis=1).cumsum()]
                    path=lambda dist:np.array([np.interp(dist,travel,vv)for vv in segment.T]).T
                    for a,z,rad,matl in ((16,24,r+.5,lc_ride.DIE),
                            (23.7,51,r+1.65,lc_ride.PIN),
                            (27,28.6,r+1.98,DARK),(45,46.6,r+1.98,DARK),
                            (50.8,55,r+.8,BLACK)):
                        tube('crimp',path(np.linspace(a,z,max(2,int((z-a)/3)))),
                             rad,matl,G,14,transport=True)
                lc_ride.hose_head(n,q[-1])
        with part(n, A, 'estimated', 100, 'flare nut each end' if not hose else 'flare nut, 2 bolts', out=(0, 0, -1)): body()
def fil(p, r):
    out = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u/lu, v/lv
        if u@v < -.995: out.append(b); continue
        t = min(r, lu*.45, lv*.45); s, e = b+u*t, b+v*t; out += [(1-w)**2*s+2*w*(1-w)*b+w*w*e for w in np.linspace(0, 1, 7)]
    return out+[p[-1]]
SECTIONS = [corners, central, supply, control, lines]
