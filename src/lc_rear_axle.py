"""US UZJ100L rear axle and removable third member, model year 2006.

RM0010U ACW / ACX / ACY, especially C116045E01 and C116063. EPC
4101 plates 411718 / 410662 give the pieces and fastener counts.
The axle / carrier interface, tube flares, cast ribs and suspension
brackets are shaped from photographs. Contours, bearing envelopes,
breather route and clocking of the long studs are illustrative.
"""
import math
import numpy as np
from lc_lib import box, cut, curve, fillet, loft, pchip, prism, tube
from lc_mat import BLACK, RUBBER, STEEL
from lc_frame import turn
from lc_engine import BOLT, CAST
from lc_shock import OXIDE, PLATE

G = 'Suspension'
X,Y,Z = np.eye(3)
F = -X                          # forward from the rear axle centerline
TAU = 2*math.pi


def mounts(c):
    """Common register for the housing, gasket and carrier."""
    for k in range(10):
        t = (k+.5)*TAU/10
        yield c+138.5*(Y*math.cos(t)+Z*math.sin(t)), k in (2,7)


def housing(ax,y0,z0):
    # Sweep one continuous annulus from wheel to wheel. The two halves
    # of the banjo and the two tubes share BOTH skins, so no cut can
    # expose the ends of a tube beside the machined carrier register.
    c = np.array([ax,y0,z0])
    shape = np.array([
        # transverse distance, rear depth, height, front pressing depth
        (0,135,136.8,51),(35,134,136.1,51),(55,130,133.5,51),
        (80,118,124,51),(105,100,109,51),(128,82,90,51),
        (147,66,70,51),(166,54,54,51),(185,46.5,46,46),
        (213,43,43,43),(850,43,43,43)])
    d = np.r_[0,20,35,45,55,68,80,94,105,116,128,138,147,156,166,175,185,198,213]
    ys = np.r_[-741.2-y0,-d[:0:-1],d,269,285,303,741.2-y0]
    sections = pchip(shape[:,0],shape[:,1:])(abs(ys))
    theta = np.linspace(0,TAU,56,endpoint=False)
    co,si = np.cos(theta),np.sin(theta)
    def skin(i,w):
        rx,rz,depth = sections[i]-w
        return c+np.c_[np.maximum(-depth,rx*co),np.full(len(co),ys[i]),rz*si]
    out = [skin(i,0) for i in range(len(ys))]
    inside = [skin(i,8) for i in reversed(range(len(ys)))]
    shell = loft('pressed axle housing',out+inside+[out[0]],BLACK,G,caps=False)
    cut(tube('carrier opening',[c+F*60,c+F*28],122.4,BLACK,G,80),[shell])
    face = turn('machined register',c,F,[(34.5,122.2),(34.5,132),(40,140),
        (44,147),(47,149.85),(53,149.85),(53.6,149.25),(53.6,122.2)],BLACK,80)
    # Seamed shoulders on the front face of each tube, fading into the pressing.
    for s in (-1,1):
        path = [c+Y*s*y+F*f for y,f in
                ((142,50),(165,50),(186,45),(213,42),(330,42),(470,42))]
        tube('axle seam',path,[1,2.8,2.8,2.8,2.6,1],BLACK,G,10,squash=(1.3,1))
        turn('oil deflector',c,Y*s,[(215,22),(215,24),(222,34.6),(226,35.2),
             (226,33.7),(223,33.2),(216.6,23),(216.6,22)],OXIDE,28)
    # 90116-10074 x8 and 90116-10075 x2 stay in the axle when the
    # third member is withdrawn. Lengths are 40.5 and 53.5 mm overall.
    for p,long in mounts(c):
        end = 81.6+long*13
        cut(tube('stud bore',[p+F*34,p+F*56],5.12,BLACK,G,16),[face,shell])
        turn('carrier stud',p,F,[(41.1,.1),(41.1,4.9),(end-1,4.9),
             (end,3.85),(end,.1)],OXIDE,14)
    # The plug gaskets are on the separately selectable plug meshes.
    for name,base,u in (('filler',c+138.5*X+4*Z,X),('drain',c+20*X-137.3*Z,-Z)):
        turn(name+' boss',base,u,[(-11,9.35),(-11,17.8),(-2.4,17.8),
             (-.04,15.5),(-.04,9.35)],PLATE,32)
        cut(tube(name+' bore',[base-22*u,base+2*u],9.3,BLACK,G,32),[shell])
    # Flat land under the two rear brake hose keepers. The M8 fastener
    # in the bracket is centered on (2830,108) in lc_brake_pipes.
    cut(box('bracket seat',(ax-35,81,423.6),(ax-9,136,435),BLACK,G),[shell])
    pad = box('brake pipe pad',(ax-29.3,87,416),(ax-15,129,423.62),BLACK,G,.85)
    cut(tube('pad hole',[(ax-20,108,414),(ax-20,108,426)],4.2,BLACK,G,14),[pad])
    # Rising breather on the LH tube, between the pressing and the link.
    p = c+X*12+Y*275+Z*45
    turn('breather boss',p,Z,[(-9,4),(-9,10),(-1,10),(0,9),(0,4)],BLACK,20)
    cut(tube('vent',[p-14*Z,p+2*Z],4,BLACK,G,16),[shell])
    turn('breather fitting',p,Z,[(0,3.6),(0,8.5),(6.5,8.5),(6.5,3.6)],BOLT,6)
    turn('nipple',p,Z,[(6.4,3),(6.4,5.2),(15,5.2),(15,3)],OXIDE,14)
    hose = [p+v for v in ((0,0,10),(0,0,26),(6,5,40),(17,26,50),
                        (24,47,60),(25,55,78),(25,55,90))]
    tube('breather hose',curve(hose,6),5.5,RUBBER,G,14,transport=True)
    for a in (hose[0],hose[-1]-Z*5):
        turn('hose band',a,Z,[(0,5.4),(0,6.6),(5.2,6.6),(5.2,5.4)],OXIDE,16)
    turn('vent valve',hose[-1],Z,[(-1,.1),(-1,5.6),(8,6),(8,9),
         (15,9),(16.3,7),(16.3,.1)],PLATE,20)


def ears(ax,side,z0,ga,ia):
    """Paired channel cheeks, relieved around the joint and axle bore."""
    from lc_brakes import slab, ring
    for upper,q in ((False,ga),(True,ia)):
        h = 1 if upper else -1
        x,y,z = q
        # Radius of the small wrapped saddle is inside the wall but
        # outside the bore. The split leaves room for the rubber bush.
        arc = [(ax+41*math.cos(t),z0+h*41*math.sin(t))
               for t in np.linspace(.33,2.87,15)]
        nose = [(x-22,z+h*12),(x-14,z+h*21),(x+3,z+h*24),
                (x+17,z+h*18),(x+23,z+h*6)]
        path = nose+[(ax+33,z0+h*49)]+arc+[(ax-44,z0+h*31),(x-23,z-h*8)]
        outline = fillet(np.array(path),4.5,3)
        holes = [ring((x,z),7.65,24)]
        if upper:
            holes.append(ring((x+10,z-50),11.4,22))
        for k in (-1,1):
            a,b = sorted((side*(y+k*25.35),side*(y+k*29.9)))
            ear = slab('link ear',outline,holes,a,b,BLACK,.8,False)
            if upper and k>0:
                # The bolt for each ABS lead sits on the inboard face
                # of the outer cheek. Clear the eye and its folded stay.
                m = np.array([x+29,side*317.98,z-21])
                d = side*Y
                cut(tube('ABS eye seat',[m-6*d,m],12.77,BLACK,G,22),[ear])
                cut(tube('ABS stay bore',[m-.2*d,m+4*d],4.28,BLACK,G,18),[ear])
                turn('ABS stay boss',m,d,[(0,4.28),(0,11.5),(5,11.5),
                     (6,10.5),(6,4.28)],BLACK,24)
        # Connect the cheeks at the rear of the tube. Keep the end open
        # toward the rod and leave the 14 mm pivot pin free to turn.
        p = np.array([ax,side*y,z0])
        top = 87 if upper else 56
        web = prism('link return',np.array([(-27,29),(-27,top),(-19,top+4),
              (19,top+4),(27,top),(27,29)]),0,4.5,BLACK,G,.9,False,
              lambda a,b,t:p+np.outer(a,Y)+np.outer(b,h*Z)+np.outer(32-.43*(b-42)+t,X))
        if upper:
            m = p+Z*64
            cut(tube('return piercing',[m+X*25,m+X*43],10,BLACK,G,20),[web])

def carrier(ax,y0,z0):
    c = np.array([ax,y0,z0])
    # The union of the pinion nose and the deep crown clearance is
    # hollow all the way to the seal. Ribs land between the ten nuts.
    gasket = turn('carrier gasket',c,F,[(53.61,122),(53.61,149.3),
            (54.26,149.3),(54.26,122)],RUBBER,80)
    skin = [(65,127),(69,124.6),(77,119),(92,110),(105,98),(119,81),
            (136,65),(152,55),(172,49),(191,46),(209,46)]
    core = turn('carrier casting',c,F,[(54.27,121.8),(54.27,148.8),
            (55.6,150),(64.2,150),(66.6,147.6),(66.6,130),(65,129.4)]
            +skin+[(215,45),(218,43),(219,40.8),(219,34),
            (206,34),(205,36),(182,36),(182,31),(152,31),(152,41),
            (126,41),(121,46),(114,56),(104,74),(90,93),(74,109),
            (65,118),(62,121.8)],PLATE,80)
    for p,long in mounts(c):
        cut(tube('clearance',[p+F*53,p+F*68],5.55,BLACK,G,18),[core,gasket])
        if long:
            turn('raised pad',p,F,[(66.2,5.6),(66.2,12),(78,11.6),
                 (79.6,10.7),(79.6,5.6)],PLATE,22)
        q = p+F*(66.65+long*13)
        turn('flat washer',q,F,[(0,5.25),(0,10.7),(1.9,10.7),
             (2.1,10.45),(2.1,5.25)],STEEL,22)
        turn('carrier nut',q,F,[(2.12,6),(2.12,8.9),(2.8,9.72),
             (10.2,9.72),(11.35,8.5),(11.35,6)],BOLT,6)
    # Cast ridges follow the neck, with feathered shoulders at both ends.
    for angle in (0,36,72,108,144,180,216,252,288,324):
        a = math.radians(angle)
        radial = Y*math.cos(a)+Z*math.sin(a)
        tangent = Z*math.cos(a)-Y*math.sin(a)
        full = angle in (36,108,144,216,288,324)
        high = (14,18,16,13,14,19,18,14,9,4,.2) if full else (10,13,10,8,6,3,.2)
        loft('pinion gusset',[[c+F*t+radial*(r+h)+tangent*w for w,h in
             ((-11,-3),(-9,.08*rise),(-6,.27*rise),(-4.2,rise),(-2.6,rise*1.06),
             (2.6,rise*1.06),(4.2,rise),(6,.27*rise),(9,.08*rise),(11,-3))]
             for (t,r),rise in zip(skin,high)],PLATE,G,sharp=45)
    # Tapered roller cups at the back and front of the pinion shaft.
    for u,v,r,R in ((126,151.9,36.2,32.7),(205.1,182.1,32.4,29.1)):
        out = 40.9 if u==126 else 35.9
        turn('bearing cup',c,F,[(u,r),(u,out),(v,out),(v,R),(u+.01*(v-u),r)],STEEL,36)
    turn('seal casing',c,F,[(206.2,22.8),(206.2,33.9),(216,33.9),
         (216,31),(214.2,30),(214.2,22.8)],OXIDE,44)
    turn('pinion oil seal',c,F,[(211,21.35),(209,23.8),(214,25),
         (215,31),(217,31),(217,22),(215.6,21.35)],RUBBER,44)
    for side in (-1,1):
        side_support(c,side)


def side_support(c,s):
    """Split cap and adjuster, fixed to the carrier, clear of the shafts."""
    # Side bearing seats are centered on the axle, not on the pinion.
    # Form two open half-shells and leave a visible line at the split.
    d = s*Y
    for sign in (-1,1):
        def p(r,a):
            return c+sign*(.24+r*math.cos(a))*X+r*math.sin(a)*Z
        loft('bearing saddle' if sign < 0 else 'bearing cap',
             [[p(r,a)+d*w for w,r in ((48.7,42.2),(48.7,51),(51,54),
               (80,54),(83.7,51),(83.7,42.2))]
             for a in np.linspace(-math.pi/2,math.pi/2,23)],PLATE,G,sharp=35)
    for h in (-1,1):
        p = c+65.5*d+h*54*Z
        turn('cap ear',p,X,[(.1,6.3),(.1,15.2),(16,14.1),
             (22,12.8),(22,6.3)],PLATE,24)
        turn('cap anchor',p,F,[(.1,6.3),(.1,15.2),(60,15.2),(60,6.3)],PLATE,24)
        # Four internal 90105-12053 heads, separate from the 10 nuts
        # on the carrier register that the viewer highlights for removal.
        turn('cap shank',p,X,[(-48,.1),(-48,5.9),(22.1,5.9),
             (22.1,12),(24,12),(24,.1)],OXIDE,18)
        turn('cap head',p,X,[(24,.1),(24,11),(31.8,11),(33,9),(33,.1)],BOLT,6)
    # The two bridges below are relieved on the inside of the cup. Their
    # broad front roots support the bearing seats inside the casting.
    for h in (-1,1):
        loft('bearing web',[[c+(40 if not k else 95+.9*(94-math.hypot(a,b)))*F+a*d+h*b*Z for a,b in
              ((49,18),(80,18),(80,50),(49,50))] for k in (0,1)],PLATE,G)
    turn('outer race',c,d,[(49,38.5),(49,42),(70.8,42),
         (70.8,35.5),(49.2,38.5)],STEEL,44)
    turn('side adjuster',c,d,[(71,28.3),(71,42),(85,42),
         (86,40.5),(86,28.3)],OXIDE,44)
    for k in range(12):
        a = k*TAU/12
        loft('adjusting lug',[[c+w*d+(math.cos(t)*X+math.sin(t)*Z)*r
             for w,r in ((85,31),(85,41),(91,41),(91,31))]
             for t in np.linspace(a-.14,a+.14,4)],OXIDE,G)
    # Retainer located in the gap between two lugs.
    p = c+d*84+Z*48
    turn('lock head',p,d,[(0,.1),(0,6.5),(8,6.5),(8,.1)],BOLT,6)
    tube('adjuster lock',[p+d*3,p+d*4+X*7-Z*4,p+d*5+X*10-Z*12],
         2.6,STEEL,G,10)

def bearing(c,d,u,v,bore,r,R):
    """Cone and rollers travel with the gear. The cup stays in the casting."""
    span = v-u
    turn('inner race',c,d,[(u,bore),(u,r-1),(u+.09*span,r-1),
         (u+.09*span,bore+2.7),(v-.08*span,bore+1.3),(v-.08*span,R-1),
         (v,R-1),(v,bore)],OXIDE,36)
    for t in np.linspace(0,TAU,16,endpoint=False):
        a = Y if d[0] else X
        normal = a*math.cos(t)+Z*math.sin(t)
        def section(f):
            lo = bore+2.8-1.4*f
            hi = r+(R-r)*f-.5
            return c+(u+f*span)*d+(lo+hi)*.5*normal,(hi-lo)*.47
        p,ra = section(.12)
        q,rb = section(.89)
        tube('roller',[p,q],[ra,rb],STEEL,G,9)


def case_bearings(c,bore):
    for d in (-Y,Y):
        turn('case journal',c,d,[(54,bore+1),(54,bore+9),(70.5,bore+9),
             (70.5,bore+1)],CAST,32)
        bearing(c,d,49.15,70.55,bore+9.1,38.5,35.5)


def pinion_bearings(c,r):
    for u,v,r0,r1 in ((126.1,151.7,36.2,32.7),(204.9,182.3,32.4,29.1)):
        bearing(c,F,u,v,r+.15,r0,r1)
    turn('bearing spacer',c,F,[(151.8,r+.2),(151.8,r+3),
         (158,r+3),(165,r+4),(171,r+4),(176,r+3),(182.2,r+3),
         (182.2,r+.2)],OXIDE,28)
    turn('oil slinger',c,F,[(219.6,21),(219.6,35),(221,36),
         (222,35),(221,33),(221,21)],OXIDE,44)

def companion(c,r):
    # 41204-35100. The rear prop shaft mates on the 243 mm datum.
    # Give the center nut a recess and align the four clearances with
    # the bolt pattern on the separate flange yoke.
    flange = turn('companion flange',c,F,[(214,r),(214,21),(226,21),
             (230,28),(233,42),(233,48),(234,49),(241.8,49),(242.92,48),
             (242.92,26),(241,25),(230,25),(227,21),(227,r)],CAST,56)
    for k in range(4):
        t = k*TAU/4+.78
        p = c+40*(Z*math.cos(t)+Y*math.sin(t))
        cut(tube('flange bore',[p+F*231,p+F*245],5.2,CAST,G,16),[flange])
        turn('flange shank',p,F,[(226,.1),(226,4.6),(242.9,4.6),(242.9,.1)],OXIDE,14)
        turn('flange head',p,F,[(226,.1),(226,7.7),(227,8.5),(232,8.5),
             (232,10),(233,10),(233,.1)],BOLT,6)
    turn('pinion washer',c,F,[(227,10.4),(227,20.5),(229.8,20.5),
         (230,20),(230,10.4)],STEEL,28)
    turn('locking hex',c,F,[(230,11.9),(230,17.1),(238,17.1),
         (239,15.6),(239,11.9)],BOLT,6)
    turn('pinion thread',c,F,[(226,.1),(226,10),(240,10),
         (241,8.8),(241,.1)],OXIDE,18)
