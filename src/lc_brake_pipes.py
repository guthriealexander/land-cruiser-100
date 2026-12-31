"""Early U.S. 2006 UZJ100 brake plumbing, with AHC.

RM0010U 9ZC and 9ZA (four outlets), 8RP and 8RY (front hose),
8S3 and 8S4 (rear clip and flare), U.S. parts figure 4708 / 473124B.
One supply pipe and one wheel pipe per circuit meet at a two-passage
bracket. Each tube pair remains separate. The viewer follows the same
centerlines as the meshes, including the passage in the metal fitting.

Clocking, bends, straps and the allocation of outlets to individual tubes
are illustrative. Tag and trace the installed lines. Do not use the model
as a connection guide or bending template.
"""
import numpy as np
from lc_frame import turn
from lc_lib import part, box, bolt, loft, tube, pipe
from lc_mat import ALLOY, BLACK, DARK, BRASS, RUBBER, STEEL, mat

G = 'Brakes'
X, Y, Z = np.eye(3)
STEEL_LINE = mat('Brake tube coating',(121,127,117),.54,.46)
ZINC = mat('Brake fitting zinc',(154,155,134),.55,.42)
PHOS = mat('Brake line support',(77,83,83),.48,.49)

# Line face in booster-local coordinates before installation. See lc_brakes.PORT.
PORT = {'FL':(392.8,362,962), 'RL':(392.8,362,940),
        'FR':(451,286,997), 'RR':(413,286,978)}
FRONT = (215,484,602)
AXLE = (2894,647,445)
TOP = {'RL':(2635,118,592),'RR':(2635,86,592)}
BASE = {'RL':(2817,124,446),'RR':(2817,92,446)}
RAIL_CLIPS = (760,865,1190,1558,1810,2030,2250,2360)


def master_outlets():
    for wheel,p in PORT.items():
        d = -X if wheel[1]=='L' else -Y
        depth = 6.3 if wheel[1]=='L' else 294-p[1]
        turn('outlet casting',p,d,[(-depth,3.7),(-depth,10.7),
             (-3,10),(-1.8,9),(-1.8,3.7)],ALLOY,24)
        turn('machined seat',p,d,[(-2.2,4),(-2.2,9),(-.6,9),
             (0,8.4),(0,4.9),(-.5,4)],STEEL,24)


def way_ports(front,sg):
    """Three vertices that designate the internal part of a line trace."""
    x = 482 if front else 514
    return np.array([(x,462*sg,556),(x,462*sg,544),
                     (x+(-16 if front else 16),462*sg,544)],float)


def ways():
    with part('Brake tube junction',G,'estimated',75,
              'One frame bolt. Two separate pipes through each bracket.',
              out=(0,0,1)):
        # A thin foot follows the local fall of the frame top.
        z = lambda x: 518.86-.277*(x-498)
        loft('mount ear',[[[x,y,z(x)+h] for x,h in
             ((486,0),(510,0),(510,2.5),(486,2.5))]
             for y in (472,495)],PHOS,G,mirror=True)
        bolt((498,486,z(498)+2.5),8,'z',1,G,ZINC,'frame bolt',True)
        box('abutment',(507,490,515),(510,496,525),PHOS,G,.8,True)
        box('fold',(486,471,520),(510,474,547),PHOS,G,.9,True)
        box('bridge',(474,467,534),(522,472,549),PHOS,G,1.4,True)
        for front,direction in ((True,-X),(False,X)):
            top,c,end = way_ports(front,1)
            box('formed elbow',c-8,c+8,ZINC,G,3.6,True)
            for p,d,b in ((top,Z,12),(end,direction,16)):
                turn('pressure socket',p,d,[(-b,3.8),(-b,8.1),
                     (-3,8),(-2.5,8.6),(-.7,8.6),(0,8),
                     (0,5),(-1.2,3.8)],ZINC,20,True)


def socket(p,d,both=True):
    """Hose end. The narrow groove receives the plate and the spring clip."""
    turn('ferrule',p,d,[(-28,.1),(-28,5.9),(-26,6.5),(-23,6.5),
         (-22,5.9),(-15,5.9),(-14,6.5),(-9,6.5),(-8,8.8),
         (-6,8.8),(-5.5,7.9),(-2.2,7.9),(-2.2,7.25),(3.4,7.25),
         (3.5,8.4),(6,8.4),(6,7.7),(12.5,7.7),(12.5,3.6),
         (5,3.6),(5,.1)],ZINC,20,both)
    turn('wrench flats',p,d,[(6.2,7.5),(6.2,9.4),(12,9.4),
         (13,8.8),(13,4.5),(12,3.8),(6.2,3.8)],ZINC,6,both)


def keeper(p,d,both=True):
    """Pierced sheet and a spring retainer. The plate faces the hose."""
    p = np.asarray(p,float)
    turn('tab eye',p,d,[(-2.1,7.7),(-2.1,13.2),(.4,13.2),
         (.4,7.7)],PHOS,32,both)
    u = X if d[2] else Y
    v = np.cross(d,u)
    # A slotted hairpin separates the flare from the flexible end.
    turn('retaining lip',p,d,[(.5,7.5),(.5,10.3),(1.9,10.3),
         (1.9,7.5)],STEEL,20,both)
    p0 = p+d*1.7
    path = [p0+u*x+v*y+d*z for x,y,z in
            ((11,-9,0),(-7,-9,0),(-10,-7,0),(-11,-6,1),(-13,-5,4),
             (-13,5,4),(-11,6,1),(-10,7,0),(-7,9,0),(11,9,0))]
    tube('spring clip',path,1.05,STEEL,G,8,both,transport=True)


def front_brackets():
    with part('Front brake hose bracket',G,'estimated',70,
              'Frame bolt and hose clip. The knuckle carries a separate bolt.',
              out=(0,1,0)):
        keeper(FRONT,Z)
        # Folded vertical leg attaches to the outer face of the frame.
        loft('frame tab',[[[x,455+.154*(x-215)+dy,z] for x,dy in
             ((204,0),(226,0),(226,2.4),(204,2.4))]
             for z in (548,599)],PHOS,G,mirror=True)
        box('return',(204,456.8,597),(226,460,602.4),PHOS,G,.8,True)
        box('support',(204,458,599.9),(226,476,602.4),PHOS,G,.7,True)
        bolt((215,457.6,561),8,'y',1,G,ZINC,'frame bolt',True)
        for x in (205,224):
            loft('stiffener',[[[xx,y,z] for y,z in
                 ((459,578),(459,600),(473,600))] for xx in (x,x+1.5)],
                 PHOS,G,mirror=True)


def front_line(caliper):
    from lc_brakes import disc_port
    with part('Front brake flexible hose',G,'estimated',55,
              'Union bolt and knuckle bracket bolt','30 at caliper, 28 at knuckle',
              out=(0,1,0)):
        q = [FRONT,(215,484,566),(206,519,555),(191,547,549),
             (154,575,549),(105,621,537),(79,648,531),(69,666,526),
             (72,675,518),(80,681,504),(96,687,476),(127,694,458),
             (140,697,442),caliper]
        pipe('flexible hose',q,5.2,RUBBER,G,12,True,7)
        socket(FRONT,Z)
        disc_port((caliper[0],692.3,caliper[2]))
        turn('crimp',(138,696,448),(.22,0,-1),[(0,5.3),(0,6.3),
             (12,6.3),(12,5.3)],STEEL,16,True)
        turn('sleeve',(69,666,526),(-.22,.89,-.44),[(-9,5.4),(-9,7.3),
             (9,7.3),(9,5.4)],STEEL,16,True)
        tube('support tab',[(66,668,526),(46,671,529),(34,663,536),
             (22,665,550)],2,STEEL,G,8,True,(3.1,1))
        turn('fixing bolt',(22,665,550),-Y,[(0,.1),(0,8),(1.6,8),
             (1.6,7),(8,7),(8,.1)],STEEL,6,True)
        turn('support eye',(22,665.08,550),Y,[(0,4.36),(0,8.75),(2,8.75),
             (2,6.9),(6.27,6.9),(6.27,4.36),(0,4.36)],STEEL,20,True)
        turn('shank',(22,665,550),Y,[(0,.1),(0,3.96),(16,3.96),
             (16.6,3.38),(16.6,.1)],STEEL,18,True)


def rear_brackets():
    with part('Rear caliper hose bracket',G,'estimated',55,
              'Clip at the axle housing. The pipe nut is a separate joint.',
              out=(0,1,0)):
        keeper(AXLE,X)
        box('support',(2891.9,635,394),(2894.4,659,435),PHOS,G,.8,True)
        box('root',(2891.6,635,392),(2894.4,659,404),PHOS,G,1.1,True)
        for y in (636,656):
            loft('stiffener',[[[x,yy,z] for x,z in
                 ((2892,403),(2892,435),(2889,412),(2889,407))]
                 for yy in (y,y+1.4)],PHOS,G,mirror=True)
    with part('Rear brake hose bracket',G,'estimated',55,
              'Crossmember bolt. Retaining clip at each hose.',
              out=(0,0,-1)):
        for p in TOP.values():
            keeper(p,Z,False)
            box('shelf',(2597,p[1]-9,589.9),(2626,p[1]+9,592.4),PHOS,G,.5)
        box('crossmember ear',(2596.7,76,591),(2599.2,128,618),PHOS,G,.7)
        box('fold',(2598,77,589.9),(2605,127,592.4),PHOS,G,.5)
        bolt((2599.2,102,606),8,'x',1,G,ZINC,'stay bolt')
    with part('Rear axle brake hose bracket',G,'estimated',55,
              'Axle attachment and two retaining clips.',out=(0,0,1)):
        for p in BASE.values():
            keeper(p,X,False)
            box('upright',(2814.9,p[1]-8,422),(2817.4,p[1]+8,437),PHOS,G,.5)
        box('bend',(2815,83,422),(2820,133,426),PHOS,G,.7)
        box('axle tab',(2818,83,423.7),(2840,133,426),PHOS,G,.7)
        bolt((2830,108,426),8,'z',1,G,ZINC,'stay bolt')


def rear_lines(caliper):
    from lc_brakes import disc_port
    for key in ('RL','RR'):
        with part('Rear brake flexible hose '+key[-1],G,'estimated',70,
                  'Flare nut and clip at each end',out=(0,0,-1)):
            p,q = TOP[key],BASE[key]
            t = p[1]
            a,h = (56,0) if key=='RL' else (68,16)
            pts = [p,(2635,t,555),(2645,t+10,513),(2672,t+a*.72,471-h*.23),
                   (2703,t+a,433-h),(2736,t+a*.68,426-h),(2768,t+18,442),
                   (2788,q[1],446),q]
            pipe('bridge hose',pts,5.15,RUBBER,G,12,step=7)
            socket(p,Z,False)
            socket(q,X,False)
    with part('Rear caliper hose',G,'estimated',45,
              'Union bolt and flare nut','30 at caliper',out=(0,-1,0)):
        q = [AXLE,(2864,647,445),(2821,654,473),(2788,680,480),
             (2754,694,467),(caliper[0]+17,694.1,caliper[2]+16),caliper]
        pipe('rear hose',q,5.1,RUBBER,G,12,True,6)
        socket(AXLE,X)
        turn('crimp',(caliper[0]+21,692.6,caliper[2]+20),(-1,0,-1),
             [(0,5.4),(0,6.2),(15,6.2),(15,5.4)],ZINC,16,True)
        disc_port((caliper[0],689.4,caliper[2]))


def flare(p,q,rated):
    # Only tag the specific end whose fitting has a sourced torque.
    d = q-p
    turn('flare nut' if rated else 'tube flats',p,d,
         [(0,2.55),(0,5.65),(1,5.95),(7.1,5.95),
          (7.7,5.6),(7.7,2.55)],ZINC,6)
    turn('collar',p,d,[(7.7,2.55),(7.7,4.4),(10.8,4.4),
         (11.5,4.1),(11.5,2.55)],ZINC,16)


def hard_pipe(name,points):
    p = np.asarray(points,float)
    body = name.startswith('Brake tube,')
    if body:
        fr = ', front ' in name
        s = 1 if name.endswith('left') else -1
        pin = way_ports(fr,s)
        i = int(np.argmin(np.linalg.norm(p-pin[1],axis=1)))
        assert np.allclose(p[i-1:i+2],pin), name
        runs = [p[:i],p[i+1:]]
    else:
        runs = [p]
    fix = ('Two flares at each pipe. See the booster connection separately.'
           if body else 'Two flares. Specified torque is at the caliper hose.')
    with part(name,G,'estimated',100,fix,out=(0,0,-1)):
        for line in runs:
            tube('brake pipe',line,2.4,STEEL_LINE,G,12,transport=True)
            flare(line[0],line[1],body and line is runs[0])
            flare(line[-1],line[-2],not body)


def section(pt,axis,value,minimum=0):
    p = np.asarray(pt,float)
    for a,b in zip(p,p[1:]):
        if a[0]<minimum:continue
        if min(a[axis],b[axis])<=value<=max(a[axis],b[axis]) and a[axis]!=b[axis]:
            d = b-a
            return a+(value-a[axis])*d/d[axis], d/np.linalg.norm(d)
    raise ValueError('No crossing at '+str(value))


def holder(c,d):
    turn('socket',c,d,[(-4,2.9),(-4,4.5),(-3,5.4),
         (3,5.4),(4,4.5),(4,2.9)],BLACK,18)


def frame_clamps(routes):
    """Single feeds ahead of No. 4, common two-place holders aft of it."""
    from lc_brakes import rail
    left = routes['Brake tube, rear left']
    right = routes['Brake tube, rear right']
    for x in RAIL_CLIPS:
        groups = ((1,[left]),(-1,[right])) if x<900 else ((1,[left,right]),)
        for s,group in groups:
            y = rail(x,0,0)[1]
            sockets = []
            for route in group:
                c,d = section(route,0,x)
                sockets.append(c)
                holder(c,d)
                a,b = sorted((c[1]+4.55*s,(y-1.3)*s))
                box('tab',(x-3.8,a-.2,c[2]-1.15),(x+3.8,b+.2,c[2]+1.15),
                    BLACK,G,.35)
            lo = min(c[2] for c in sockets)
            hi = max(c[2] for c in sockets)
            a,b = sorted(((y-2.7)*s,(y-.35)*s))
            box('spring back',(x-5.5,a,lo-4.9),(x+5.5,b,hi+4.9),
                BLACK,G,.5)
            if len(group)>1:
                # The two rear pipes share a snap-in guide on the left.
                y0 = sockets[0][1]
                box('bridge',(x-3,y0-1.7,lo+4.5),(x+3,y0+1.7,hi-4.5),
                    BLACK,G,.5)
                turn('fastening lip',(x,y-.8,(lo+hi)*.5),Y,
                     [(-2.7,.1),(-2.7,3),(-.5,3.2),(.55,2.8),(.55,.1)],
                     DARK,12)
            else:
                box('tab',(x-5.5,a,lo-15),(x+5.5,b,lo-3),PHOS,G,.5)
                bolt((x,(y-2.7)*s,lo-10),5,'y',-s,G,STEEL,'clip bolt')
    # No.7 crosses independently, aft of the AHC tubes.
    for y,face in ((-136,1034.2),(0,1035.1),(135,1034.2)):
        c,d = section(right,1,y,990)
        holder(c,d)
        x = face+.4
        box('stay',(x,y-6,349),(x+2,y+6,389),PHOS,G,.75)
        bolt((x+2,y,357),6,'x',1,G,ZINC,'stay bolt')
        loft('fold',[[[xx,yy,zz] for xx,zz in
             ((x,385),(x+2,385),(c[0]+1,c[2]-4),
              (c[0]-1,c[2]-4))] for yy in (y-4,y+4)],PHOS,G)


def axle_clamps(routes):
    for side,s in (('L',1),('R',-1)):
        line = routes['Rear axle brake tube '+side]
        for y in (334,393,448):
            c,d = section(line,1,y*s)
            holder(c,d)
            p = np.array([2893.,y*s,382.])
            box('tab',p+[.15,-5.5,-6],p+[2.4,5.5,14],PHOS,G,.6)
            bolt(p+[2.4,0,1],6,'x',1,G,ZINC,'clip bolt')
            loft('spring',[[[x,c[1]+dy,z] for x,z in
                 ((2893.15,393),(2895.4,393),(c[0]+1,c[2]-4),
                  (c[0]-1,c[2]-4))] for dy in (-4,4)],PHOS,G)


def body_clamps(routes):
    """The paired feed lines remain attached to the body above each coil."""
    for side,s in (('left',1),('right',-1)):
        points = []
        for end in ('front','rear'):
            c,d = section(routes['Brake tube, '+end+' '+side],2,754)
            holder(c,d)
            turn('guide',c,d,[(-6,5),(-6,6.45),
                 (6,6.45),(6,5)],PHOS,18)
            points.append(c)
        a,b = points
        u = (b-a)/np.linalg.norm(b-a)
        m = (a+b)*.5
        tube('link',[a+u*5,b-u*5],1.6,PHOS,G,8,False,(1,3))
        x = m[0]
        # The folded arm is welded to the metal around the rubber seats.
        p = m+Y*s*.5
        q = np.array([x,549.4*s,754.])
        tube('strap',[p,q],2,PHOS,G,8,False,(1,3.4))
        a,b = sorted((549.4*s,551.15*s))
        box('ear',(x-8,a,737),(x+8,b,761),PHOS,G,.6)
        bolt((x,549.4*s,743),6,'y',-s,G,ZINC,'body bolt')


def supports(routes):
    with part('Brake tube clamps',G,'estimated',85,'Mixed clips and bolts',
              out=(0,-1,0)):
        body_clamps(routes)
        frame_clamps(routes)
        axle_clamps(routes)
        for y,wall in ((89,598.8),(-32,597.8),(-96,599.0),(-207,602.8)):
            a,b = [section(routes['Brake tube, '+end+' right'],1,y,530)
                   for end in ('front','rear')]
            for c,d in (a,b):holder(c,d)
            lo,hi = sorted((a[0][2],b[0][2]))
            x = min(a[0][0],b[0][0])
            box('clip back',(x+4,y-4.6,lo-4),(x+7,y+4.6,hi+4),BLACK,G,1)
            box('retainer',(x+7,y-8,lo-14),(wall,y+8,hi+6),PHOS,G,.7)
            bolt((x+7,y,lo-9),5,'x',-1,G,STEEL,'stay bolt')


def build(routes,front_caliper,rear_caliper):
    ways()
    front_brackets()
    front_line(front_caliper)
    rear_brackets()
    rear_lines(rear_caliper)
    supports(routes)
    for name,p in routes.items():
        if 'cable' not in name:hard_pipe(name,p)
