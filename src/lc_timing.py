"""2UZ-FE VVT-i timing drive. Geometry scaled for service orientation only.

See lc_belt for belt length and wrap. Toyota RM0010U timing belt
components and installation, RM000000SM9003X and RM000000SLB004X.
Idler arms, bearing faces, crank cover and pump ribs also reference the
US 2006/07 close-ups in IH8MUD thread 1251775. No timing marks for setting
a real engine are inferred from the geometry.
"""
import math
import numpy as np
from lc_lib import part, mesh, loft, box, prism, tube, lathe_x, lathe_v, bolt
from lc_mat import mat, BLACK, STEEL, RUBBER, DARK
import lc_belt as b

G='Engine'
TAU=math.tau
C=b.CZ
F=b.BELT_FRONT
B=b.BELT_REAR
seal=mat('Idler bearing seal',(153,71,44),.04,.49)
iron=mat('Idler bearing outer race',(112,112,107),.67,.24)
dark=mat('Rubber belt backing',(36,35,34),.03,.81)
teeth=mat('Timing belt cogs',(61,58,55),.02,.89)
alu=mat('Pump casting',(157,156,151),.70,.50)
beltcord=mat('Belt cord edge',(123,106,83),.1,.75)
steel=mat('Timing pulley steel',(137,134,115),.67,.37)
keyhole=mat('Bolt socket',(48,44,38),.73,.57)

def ring(c,n,x0,x1,r0,r1,m,sides=36):
    return lathe_x(n,(0,*c),[(r0,x0),(r1,x0),(r1,x1),(r0,x1),(r0,x0)],m,G,sides)

def radial(n,y,z,sections,m):
    # Sweep a closed rim section around an axis without filling the bore.
    return loft(n,[[(x,y+r*math.cos(a),z+r*math.sin(a)) for x,r in pr]
                   for a,pr in sections],m,G,caps=False,sharp=33)

def sprocket(i):
    y,z,r,k=b.circles(b.PUMP_Z)[i]
    count=b.GEAR if i==0 else b.GEAR*2
    ri=19.2 if i==0 else 55.18
    alpha=b.tooth(i)
    sections=[]
    # Pulley lands follow the gear pitch, with a curved tooth seat
    # under the belt tooth. Small clearance around the belt profile.
    for j in range(count):
        for s,h in ((-4,1.),(-2.36,1.),(-1.90,1.45),(-1.46,3.18),
                    (-.95,3.94),(.95,3.94),(1.46,3.18),(1.90,1.45),(2.36,1.)):
            a=alpha+(j*b.PITCH+s)/r
            sections.append((a,[(F-1.5,ri),(F-1.5,r-h),(B+.1,r-h),(B+.1,ri)]))
    radial('timing sprocket',y,z,sections+[(sections[0][0]+TAU,sections[0][1])],steel)
    if i:
        # Stepped annular spider. Its rear relief surrounds the
        # controller flange. The locator is an open-ended groove.
        from lc_lib import cut
        plate=lathe_x('cam pulley web',(0,y,z),
               [(43.51,F-2.4),(55.8,F-2.4),(56.63,F-1.62),
                (56.63,F+1.65),(55.11,F+2.1),(54.6,F+4.77),
                (53.5,F+5.08),(46.8,F+5.08),(46.46,F+4.31),
                (46.46,F-.39),(43.51,F-.39),(43.51,F-2.4)],steel,G,72)
        for u,v in b.PULLEY_HOLES:
            cut(tube('bolt holes',[(x,y+u,z+v) for x in (-336,-323)],3.26,
                     steel,G,18),[plate])
        u,v=b.PULLEY_PIN
        cut(tube('pin relief',[(x,y+u,z+v) for x in (-335,-322)],2.68,steel,G,26),[plate])
        cut(box('groove',(-334,y-2.68,z+41),(-323,y+2.68,z+v),steel,G),[plate])
        if i==4:
            # Three-window position target on LH only.
            seg=[]
            for j in range(145):
                a=TAU*j/144
                d=a*180/math.pi%360
                r2=84 if (d<90 or 120<d<180 or 240<d<330) else 76
                seg.append((a,[(-294.5,55.06),(-294.5,r2),(-292.0,r2),(-292.0,55.06)]))
            radial('cam target',y,z,seg,STEEL)
            ring((y,z),'target shoulder',-296,-294.5,55.06,57.3,steel,48)
            ring((y,z),'left guide lip',-332.2,-330.5,55,63,steel,68)
        else:
            ring((y,z),'rear guide',-295.9,-294.4,55.06,63,steel,64)
    else:
        ring((y,z),'rear flange',-295.9,-294,19.2,33,STEEL)
        ring((y,z),'hub',-294,-281,19.2,23,STEEL)
        ring((y,z),'crank nose',-332.2,-331.5,19.2,23.5,steel)
        for theta in np.array((1.92,1.92+math.pi)):
            ring((y+23*math.cos(theta),z+23*math.sin(theta)),
                 'puller hole',-331.68,-331.45,.1,2.4,DARK,12)

def shell():
    rings=[]
    for s in np.linspace(0,b.LENGTH,3*b.COUNT+1):
        def p(x,d):return (x,*b.at(s,d)[:2])
        rings.append([p(F,-b.ROOT),p(B,-b.ROOT),p(B,b.BACK-.33),
                      p(B-.28,b.BACK),p(F+.28,b.BACK),p(F,b.BACK-.33)])
    loft('reinforced backing',rings,dark,G,caps=False,sharp=35)
    # Small section of contrasting cord along the exposed edge.
    loft('cord',[[(F+dx,*b.at(s,d)[:2]) for dx,d in
                ((-.06,.2),(-.06,.70),(.11,.70),(.11,.2))]
                for s in np.linspace(0,b.LENGTH,3*b.COUNT+1)],beltcord,G,caps=False)
    profile=[(-2.07,.69),(-1.54,1.19),(-1.11,2.89),(-.66,3.53),
             (.66,3.53),(1.11,2.89),(1.54,1.19),(2.07,.69)]
    V=[];faces=[]
    for j in range(b.COUNT):
        q=len(V);n=len(profile)
        for x in (F+.07,B-.07):
            V.extend((x,*b.at(j*b.PITCH+s,-u)[:2]) for s,u in profile)
        faces += [tuple(range(q,q+n)),tuple(range(q+n,q+2*n))[::-1]]
        for l in range(n):
            a=q+l; c=q+(l+1)%n
            faces.append((a,c,c+n,a+n))
    mesh('cogs',V,faces,teeth,G,recalc=True)

def bearing(num):
    y,z,r=(b.IDLER1 if num==1 else b.IDLER2)
    p=(y,z)
    x0,x1=-331.75,-294.25
    lathe_x('roller',(0,y,z),[(r-2.9,x0),(r-.6,x0),(r,x0+.7),(r,x1-.8),
             (r-.6,x1),(14,x1),(14,x1-5),(r-4,x1-6),(r-3,x0+.4),(r-2.9,x0)],iron,G,48)
    lathe_x('outer race',(0,y,z),[(r-8,x0+5),(r-4,x0+5),(r-3,x0+4),
                               (r-3,x1-4),(r-8,x1-4),(r-8,x0+5)],STEEL,G,44)
    ring(p,'brown seal',x0+5.6,x0+9.4,15.9,r-4.55,seal,44)
    ring(p,'inner bearing race',x0+5,x1,7.2,16.1,iron)
    for rr in (18.,r-6.1):
        ring(p,'lip',x0+5.25,x0+5.6,rr-.35,rr+.35,seal)
    ring(p,'central land',x0+5.2,x1,.2,8,STEEL,22)
    if num==2:
        ring(p,'spacer',x1,-276,5,16.4,alu)
        ring(p,'seat',x0+4.2,x0+5.2,4,12.4,STEEL)
        bolt((x0+4.2,y,z),10,'x',-1,G,STEEL)
    else:
        # No.1 is on a pivoting arm. Its bolt is below the roller.
        ring(p,'bushing',-325,-293,4.6,9.6,iron,24)
        ring(p,'fastener',-326,-323,.1,6.6,BLACK,6)
        ring(p,'shaft',-327,-289,.1,3.6,STEEL,16)
        cy=-55.;cz=C+46.
        pts=[(-94,44),(-93,54),(-75,55),(-77,90),(-74,99),(-61,99),
             (-54,90),(-41,49),(-42,37),(-51,32),(-68,35),(-86,42)]
        prism('arm',np.array([(i,j+C) for i,j in pts]),-294,-283,alu,G,
              2.8,False,lambda a,c,d:np.stack([d,a,c],-1))
        ring((cy,cz),'pivot',-330,-281,6.1,13.9,alu)
        ring((cy,cz),'plate washer',-282,-278,5.5,12.5,STEEL)
        ring((cy,cz),'socket head bolt',-333,-329,.1,13.6,iron)
        ring((cy,cz),'socket',-333.25,-332.9,.1,6.42,keyhole,6)
        tube('arm foot',[(-289,-65,cz+5),(-306,-78,cz+6),(-309,-91,cz+6)],6.6,alu,G,14)
        box('rod seat',(-316,-99,cz-3),(-301,-84,cz+8),alu,G,2.1)

def damper():
    x,y,z=-308.,-92.,C+16.
    lathe_v('ram',(x,y,z),[(.2,-82),(10,-82),(11.8,-80),(12.2,-61),
             (12.2,-12),(14,-9),(14,10),(10,11),(10,14),(.2,14)],alu,G,32)
    lathe_v('rod',(x,y,z),[(.2,8),(5.1,8),(5.1,26.8),(4.6,27.4),(.2,27.4)],STEEL,G,22)
    lathe_v('dust boot',(x,y,z),[(5.4,10),(11,10),(12,11),(11.5,14),
                   (9,16),(9.9,18),(9.9,19),(7.7,21),(5.4,21),(5.4,10)],RUBBER,G,24)
    for s in (-1,1):
        yy=y+s*18
        box('flange',(x-10,min(y,yy),z-7),(x+10,max(y,yy),z+2),alu,G,2)
        lathe_v('ear',(x,yy,z),[(4.5,-8),(10,-8),(10,2),(4.5,2),(4.5,-8)],alu,G,18)
        bolt((x,yy,z-8),8,'z',-1,G,STEEL)
    box('mounting shelf',(-316,y-25,z+2),(-277,y+25,z+10),alu,G,3)
    ring((y,z+6),'retaining pin bore',x-14.2,x-13.6,.05,1.3,DARK,10)

def plate():
    # The NE plate is the guide in FRONT of the belt (SLB004X step 2).
    rows=[]
    for k in range(36):
        h=46.5 if k>33 else 51.
        for frac,r in ((0,46.5),(.055,h),(.50,h),(.555,46.5)):
            a=(k+frac)*TAU/36.
            rows.append((a,[(-335.15,34.5),(-335.15,r),(-332.75,r),(-332.75,34.5)]))
    radial('trigger wheel',0,C,rows+[(TAU,rows[0][1])],STEEL)
    lathe_x('plate hub',(0,0,C),[(19.4,-334),(26,-334),(34.7,-335.15),(36,-335.15),
             (36,-332.75),(26,-331.93),(19.4,-331.93),(19.4,-334)],iron,G,44)
    box('key',(-335,18,C-3),(-313,21,C+3),STEEL,G,.6)

def backplates():
    # EPC 11-06, 117456 (05/2005 on). Each rear plate has one bolt
    # plus a second, narrower No.2 plate with a separate pair of bolts.
    # The stud on RH takes the cap nut on the RH front cover. LH uses
    # the stud on the CMP pickup. No angular setup mark is implied.
    from lc_lib import cut,fillet
    stamp=mat('Timing shield',(72,71,66),.64,.44)
    for s,side in ((1,'L'),(-1,'R')):
        y,z=b.CAM_Y*s,b.CAM_Z
        co,si=b.rear_plane(s)
        loc=lambda u,v:b.rear_point(s,u,v)
        yz=lambda u,v,x:np.stack([x,*loc(u,v)],-1)
        mounts=b.rear_mounts(s)
        main='Rear timing belt plate '+side
        second='Rear No.2 timing belt plate '+side
        def bolt_pad(p,front,back):
            cut(tube('through bore',[(front-.5,*p),(back+.5,*p)],3.38,stamp,G,18))
            ring(p,'drawn pad',front-.55,front+.13,3.4,7.81,stamp,20)
            ring(p,'bolt shank',front-.64,back-.04,.1,2.91,STEEL,14)
            bolt((front-.55,*p),6,'x',-1,G,STEEL)
        with part(main,G,'estimated',30,'bolt','7.5',(-1,0,0),second):
            # Broad pressing, open on one side with separate rolled
            # returns along the legs. Round clearance for the controller.
            uv=[(57.8*math.cos(t),57.8*math.sin(t))
                for t in np.linspace(math.pi/2,-math.pi/2,39)]
            uv.extend([(-10,-58),(-13,-68),(-8,-84),(16,-84),(74,-75)])
            # Clear the sync pickup and its lead on LH. RH has no
            # pickup on this cover and the outer corner remains square.
            uv.extend([(86,-60),(83.5,-28),(83.5,-21),(92,-17)] if s>0
                      else [(90,-60)])
            uv.extend([(92,21),(85,52),(67,65),(42,76),(26,82)])
            uv.extend([(12,82),(6,74),(4,64),(0,62)] if s>0 else
                      [(17,84),(-7,84),(-13,68),(-10,58)])
            prism('rear shield',fillet(np.array(uv),3,4),-281.2,-279,stamp,G,
                  frame=yz)
            for u,v in ((0,-82.6),) if s>0 else ((0,-82.6),(0,82.6)):
                loft('rolled edge',[[(-281,*loc(u+d,v+e)),(-281,*loc(u+d,v-e)),
                     (-287,*loc(u+d,v-e)),(-287,*loc(u+d,v+e))]
                     for d,e in ((-4,.8),(4,1.3),(14,1.32),(19,.8))],stamp,G)
            # Raised beads stop clear of the locating pads.
            for v0 in (-47,36):
                tube('rib',[(-281.1,*loc(a,v0)) for a in (59,63,68,72)],
                     1.36,stamp,G,9)
            bolt_pad(mounts[0],-281.2,-279)
            for p in mounts[1:]:
                cut(tube('securing eye',[(-283,*p),(-278,*p)],3.55,stamp,G,18))
            if s>0:
                from lc_elec import CMP
                cut(tube('sensor stud eye',[CMP+np.array((k,-11,-10))
                    for k in (2,12)],3.89,stamp,G,18))
            if s<0:
                p=(-159.,896.)
                cut(tube('stud eye',[(-283,*p),(-278,*p)],3.45,stamp,G,18))
                # A different stud from the one that mounts C31 at LH.
                ring(p,'shoulder',-282.8,-281.17,3.,7.,STEEL,18)
                ring(p,'hexagon',-288.3,-282.4,2.9,5.79,STEEL,6)
                ring(p,'stud',-349.9,-279.04,.12,2.84,STEEL,18)
                for x in range(-349,-340):
                    ring(p,'thread crest',x,x+.54,2.78,2.99,steel,16)
            # Curved upper return of the rear shield. Clear the LH
            # pulse plate through a full revolution.
            rows=[(a,[(-315,86.8),(-315,89.3),(-281.8,89.3),
                    (-281.8,81.5),(-284,81.5),(-284,86.8)])
                  for a in np.linspace(.35,math.pi-.36,52)]
            loft('outer lip',[[(x,y+r*math.cos(a),z+r*math.sin(a))
                    for x,r in pr] for a,pr in rows],stamp,G)
            for u,v in ((27,-76),(67,-47)) if s>0 else ((24,75),(53,57)):
                yy,zz=loc(u,v)
                a=math.atan2(zz-z,yy-y)
                if .41<a<math.pi-.41:
                    tube('lip brace',[(-282,*loc(u,v)),(-282.58,y+83*math.cos(a),
                         z+83*math.sin(a))],2.12,stamp,G,8)
        with part(second,G,'estimated',30,'2 bolts','7.5',(-1,0,0),
                  'Camshaft timing pulley '+side):
            # Axial relief matters. A narrow lip around the seal could
            # not slide over the drive flange after removing the pulley.
            arc=np.linspace(-math.pi/2,math.pi/2,59)
            loft('return', [[(x,*loc(r*math.cos(a),r*math.sin(a)))
                   for x,r in ((-289.3,55.12),(-289.3,56.8),(-284,56.8),
                   (-284,64),(-283.41,65.6),(-281.28,65.6),(-281.28,55.12))]
                   for a in arc],stamp,G)
            for p in mounts[1:]:
                ring(p,'ear',-284,-281.28,3.55,9.9,stamp,24)
                bolt_pad(p,-284,-279)
def drive():
    backplates()
    for i,side in ((2,'R'),(4,'L')):
        with part('Camshaft timing pulley '+side,G,'estimated',25,
                  '4 bolts','8.1',(-1,0,0),'Camshaft timing pulley bolts '+side):
            sprocket(i)
        with part('Camshaft timing pulley bolts '+side,G,'estimated',25,
                  '4 bolts','8.1',(-1,0,0),'Timing belt'):
            from lc_camdrive import socket
            y,z,_,_=b.circles(b.PUMP_Z)[i]
            for u,v in b.PULLEY_HOLES:
                p=(y+u,z+v)
                ring(p,'seat',F-3.14,F-2.47,2.8,5.18,STEEL,20)
                socket('pulley drive recess',np.array([F-7.05,*p]),np.array([-1,0,0]),
                       4.02,5.,4.97,STEEL)
                ring(p,'shank',F-3.28,F+10.04,.1,2.69,STEEL,16)
                for x in np.arange(F+4.5,F+9.87,1.):
                    ring(p,'thread',x,x+.45,2.65,2.94,steel,16)
    with part('Timing belt',G,'estimated',25,'','',(-1,0,0),
              'Timing belt cover No.1; Timing belt cover No.2; Timing belt cover No.3; Crankshaft position sensor rotor; Timing belt tensioner'):
        shell()
    for i in (1,2):
        with part('Timing belt idler No.'+str(i),G,'estimated',25,'bolt','34.5',(-1,0,0),'Timing belt'):
            bearing(i)
    with part('Timing belt tensioner',G,'estimated',25,'2 bolts','26',(0,0,-1)):
        damper()
    with part('Crankshaft timing pulley',G,'estimated',25,'key','',(-1,0,0),'Timing belt'):
        sprocket(0)
    with part('Crankshaft position sensor rotor','Engine electrical','estimated',25,
              'keyed guide on the front side of the belt','',(-1,0,0),'Timing belt cover No.1'):
        plate()
def cover_front():
    # Lower shield. Leave the damper hub aperture open and tuck the
    # transition for the pickup to the vehicle's left of the hub.
    from lc_lib import cut
    yz=lambda a,c,d:np.stack([d,a,c],-1)
    pts=[(-92,101),(-114,62),(-109,47),(-72,45),(-64,13),(-68,-33),
         (-48,-57),(-21,-70),(23,-69),(54,-49),(66,-23),(68,13),
         (85,29),(116,43),(109,76),(76,100),(66,113),(27,119),
         (-6,137),(-25,137),(-43,106),(-65,98)]
    p=np.array([(y,C+z) for y,z in pts])
    prism('cover',p,-344,-338,BLACK,G,2,False,yz)
    cut(lathe_x('cutter',(0,0,C),[(.1,-353),(55,-353),(55,-332),(.1,-332)],BLACK,G,58))
    lathe_x('rolled rim',(0,0,C),[(29,-358),(36,-358),(43,-357),(48,-354),
        (56,-345),(61,-344),(61,-339),(54,-339),(46,-351),(41,-353),
        (33,-353),(32,-348),(29,-348),(29,-358)],BLACK,G,64)
    for y,z in [(-95,61),(-44,-54),(53,-46),(86,54)]:
        p=(y,C+z)
        ring(p,'cover boss',-346,-338,3.8,11,BLACK,22)
        ring(p,'sleeve',-347,-338,3.4,6.5,iron,22)
        bolt((-347,*p),6,'x',-1,G,STEEL)
    # Shallow relief behind the LH return clears the C3 receiver.
    # Leave the outer skin, boss face and fastener in place.
    from lc_elec import CKP,C3_D
    cut(tube('receiver relief',[CKP-C3_D*14,CKP+C3_D*14],11.55,BLACK,G,28))
    for dx in (0,4.1):
        # Raised lip along the top edge.
        curve=[(-344.3,y,C+z-dx) for y,z in [(-108,69),(-95,93),
          (-79,96),(-59,96),(-41,104),(-25,134),(-6,134),(27,116),
          (66,110),(80,93),(106,74)]]
        tube('rib',curve,1.56,BLACK,G,9)
    box('scale recess',(-348,-23,C+84),(-342,21,C+100),BLACK,G,2)
    box('scale field',(-348.4,-22,C+86),(-348,20,C+98),DARK,G)
    ring((56,C+77),'casting boss',-350,-342,.2,3.5,BLACK,16)

def pump_support():
    # Front of 15100-50040. Delivery gallery runs diagonally down
    # the vehicle-left side. Cast rib and passage positions are estimated.
    for y,z,y1,z1 in ((0,47,5,89),(9,49,52,93),(-12,48,-40,81),
                       (36,33,82,24),(-34,-38,-62,-54),(34,-34,84,-49)):
        tube('web',[(-276,y,C+z),(-279,(y+y1)*.5,C+(z+z1)*.5),(-276,y1,C+z1)],
             [2.1,2.75,2.3],alu,G,9)
    # RM000000PXQ002X, RM0000017FU001X. C3 is seated in the
    # casting beside the NE plate. Do not attach the pickup to the
    # removable belt cover. Boss depth and supporting webs are estimates.
    from lc_elec import CKP,C3_D,C3_UP
    from lc_frame import turn
    offset=np.array([1.,0.,0.])
    p=CKP
    d=C3_D
    u=C3_UP
    turn('pickup well',p,d,[(-12.8,7.4),(-12.8,9.2),(-10.5,10.3),
          (2.5,10.3),(2.5,7.65),(-12.8,7.4)],alu,28)
    turn('pickup mount',p+offset*18,d,[(-10,3.1),(-10,8.7),
          (2.5,8.7),(2.5,3.1),(-10,3.1)],alu,24)
    for a in (-1,1):
        tube('receiver web',[p+offset*7-d*6+a*6*u,p+offset*15-d*6+a*7*u,
             p+offset*30-d*5+a*6*u,p+offset*53-d*4+a*6*u],[2.3,4,5.4,6.8],alu,G,14)
    ring((0,C),'seal boss',-280.97,-277,29.65,34.5,alu,60)
    ring((b.IDLER2[0],b.IDLER2[1]),'idler boss',-275.82,-259,5.1,18.6,alu,32)
    ring((-55,C+46),'pivot boss',-277.88,-258,5.3,15.3,alu,32)
    for y,z in [(-95,61),(-44,-54),(53,-46),(86,54)]:
        ring((y,C+z),'mount',-282,(-275.6 if y==53 else -266),3.5,8,alu,18)
    for y,z,yy,zz in ((-5,92,96,9),(0,84,99,0),(62,12,103,-17)):
        tube('cast gallery',[(-275,y,C+z),(-275,yy,C+zz)],6.5,alu,G,14)
    for y,z in [(-37,10),(-17,49),(13,49),(44,23),(43,-9),(-12,-51)]:
        tube('rib',[(-276,y,C+z),(-279,y*.76,C+z*.76)],3.15,alu,G,8)

def wp():
    # Smooth drum across the entire back of the timing belt.
    r=b.PUMP_RADIUS
    y,z=0.,b.PUMP_Z
    x0,x1=-331.5,-294.
    lathe_x('pulley',(0,y,z),[(11,x0+4),(r-7,x0+4),(r-4,x0),(r-.5,x0),
        (r,x0+.6),(r,x1),(r-3.1,x1),(r-3.1,x0+7.7),(11,x0+8),(11,x0+4)],iron,G,54)
    ring((y,z),'bearing',x0+3.5,x1+2.5,7.,16.2,steel)
    ring((y,z),'shaft',x0-1.4,x1+.35,.1,9.4,STEEL)
    ring((y,z),'dimple',x0-1.56,x0-1.3,.1,3.6,iron,18)
    for a in (0.,2.094,4.188):
        ring((22*math.cos(a),z+22*math.sin(a)),'spot weld',x0+3.7,x0+4.06,.1,2.,steel,14)

def upper_covers():
    # 11308-50030 (LH), 11304-50020 (RH). The domes are deeper
    # than the lower belt passages. Molded ribs and tabs are visual
    # estimates. Left includes the pickup wire slot and C31 support.
    # The nut for the cooler pipe is independent of these four fixings.
    from lc_lib import cut,fillet,pipe
    yz=lambda a,c,d:np.stack([d,a,c],-1)
    shell=mat('Molded timing cover',(44,43,40),.04,.48)
    for s,side in ((1,'L'),(-1,'R')):
        center=b.CAM_Y*s,b.CAM_Z
        y,z=center
        def wing(u,v):return (s*u,v)
        # Inner step aligns with No.2, the lower edge masks the
        # rising belt run. The belt must stay behind this apron.
        pts=[(109,917),(106,888),(140,850),(146,815),(145,805),
             (174,806),(183,817),(199,812),(216,816),
             (242,831),(239,847),(258,856),(293,884),(310,914),
             (310,939),(151,958)]
        if s<0:pts[1:5]=[(102,883),(115,850),(118,818),(127,807)]
        edge=fillet(np.array([wing(u,v) for u,v in pts],float),6)
        with part('Timing belt cover No.3 '+side,G,'estimated',40,out=(-1,0,0),
                  move='Oil cooler pipe' if s==1 else ''):
            # Continuous front face and molded return flange. Keep the
            # rear 3 mm free for the gasket against the timing backplate.
            lathe_x('upper cap',(0,y,z),[(.1,-374.6),(32,-374.6),(45,-373.5),
                (48,-371.5),(52,-365),(53,-356),(57,-353.5),(60,-352.6),
                (66,-352.6),(72,-352),(80,-350.5),(84,-348.6),
                (86,-345),(86,-318.45),(83,-318.45),(83,-345),
                (81,-346.5),(64,-348.9),(55,-348.9),(50,-352),
                (48.5,-363),(45,-369),(41,-370.8),(.1,-370.8)],shell,G,58)
            # Trim back the skirt where the two belt runs leave each pulley.
            cut(box('run clearance',(-341.7,y-93,z-97),(-302,y+94,z+19),shell,G))
            ring(center,'dome band',-367,-363,50,53.24,shell,52)
            ring(center,'high rib',-374.8,-372,39,41.5,shell,50)
            if s<0:ring(center,'inspection boss',-377,-374.51,.1,21,shell,48)
            prism('apron',edge,-348.6,-345.3,shell,G,1,False,yz)
            cut(lathe_x('hollow',(0,y,z),[(.1,-351),(54,-351),(54,-336),(.1,-336)],shell,G,51))
            pipe('ridge',[(-348.8,s*u,v) for u,v in [(111,913),(110,888),
                  ((143 if s==1 else 120),852),((150 if s==1 else 125),818),
                  ((148 if s==1 else 131),811),(167,811),(187,822),
                  (202,819),(234,836),(237,850),(252,859),(294,893)]],
                  1.82,shell,G,9,step=4)
            for k in (825,840,856,874):
                x=197 if k<830 else 226
                tube('rib',[(-345.1,s*(149 if s==1 else 130),k),(-345.1,s*x,k)],1.16,shell,G,8)
            for a in (.41,1.18,1.92,2.49):
                u,v=math.cos(a)*s,math.sin(a)
                pipe('return web',[(xx,y+q*u,z+q*v) for xx,q in
                    ((-352,68),(-350,83),(-343,86),(-322,86))],1.63,shell,G,9,step=4)
            # Distinct four attachments on each side, through metal sleeves.
            mounts=[(308,970),(184,1013),(287,870),(173,839)] if s==1 else [
                     (306,878),(179,1011),(201,822),(159,896)]
            for idx,(u,v) in enumerate(mounts):
                yy=s*u
                cap=s<0 and idx==3
                loc=(yy,v)
                rear=-339 if idx==3 else -318
                face=-355.5 if idx==3 else -351.5
                if idx!=3:
                    tabx=y+(yy-y)*.82
                    tabz=z+(v-z)*.82
                    tube('tab',[(-344.,tabx,tabz),(-344.,yy,v)],10,shell,G,13,False,(1,.6))
                ring(loc,'mounting eye',face,rear,3.6,9.55,shell,21)
                ring(loc,'sleeve',face-.6,rear,3.12,5.5,iron,18)
                ring(loc,'flange',face-1.45,face-.6,3.15,7.2,STEEL,20)
                bolt((face-1.45,yy,v),6,'x',-1,G,steel,'cap nut' if cap else 'bolt')
                if cap:
                    lathe_x('dome',(face,yy,v),[(.1,-10),(2.5,-9.75),(4.3,-7.7),(4.3,-5),(.1,-5)],STEEL,G,17)
            if s<0:
                cut(tube('stud relief',[(k,-159.,896.) for k in (-350,-343)],3.51,shell,G,18))
            if s==1:
                # Grommet in the LH cover opening, lead to the two clips.
                cut(lathe_x('pickup port',(-359,139,887),[(.1,-12),(11.3,-12),(11.3,23),(.1,23)],shell,G,21))
                ring((139,887),'grommet seat',-361.1,-356.9,7.4,13.1,shell,20)
                box('riser',(-358,127,898.3),(-347,151,902),shell,G,1.3)
                box('tab',(-380,122,915),(-347,126,945),shell,G,1.3)
                box('tab',(-382,124,936),(-365,143,942),shell,G,1.3)
                # Two wire retainers on this cover. The small clamp for the
                # sensor is separate from the harness clamps.
                for u,v in ((159,974),(178,995)):
                    ring((u,v),'wire pad',-357,-343,3.3,6.5,shell,18)
                    tube('riser',[(-351,u,v),(-348,u+9,v-5)],5,shell,G,12)
                    box('jaw',(-369,u-4,v-2),(-354,u+4,v+2),BLACK,G,1.2)
                ring((174,891),'pipe attachment',-380.9,-350,3.5,7.4,shell,21)
        with part('Timing belt cover No.3 gasket '+side,G,'estimated',40,out=(-1,0,0),
                  move='Timing belt cover No.3 '+side):
            loft('packing',[[(-316.6+d,y+(87.5+p)*s*math.cos(a),z+(87.5+p)*math.sin(a))
                   for d,p in ((-1.53,-1.4),(-1.53,1.5),(1.49,1.5),(1.49,-1.4))]
                   for a in np.linspace(.37,math.pi-.37,50)],RUBBER,G)
            # The raised rubber tongue is captured by the molded skirt.
            tube('lip',[(-317.55,y+86*s*math.cos(a),z+86*math.sin(a))
                        for a in np.linspace(.38,math.pi-.38,50)],.83,RUBBER,G,10)

def middle_cover():
    # RM000000SLB004X step 7. Front bridge below the water inlet.
    # Clear the water outlet above, fan bracket and both belt runs.
    from lc_lib import cut,fillet
    yz=lambda a,c,d:np.stack([d,a,c],-1)
    pts=[(-141,832),(-115,811),(-87,784),(-36,772),
         (-8,782),(28,762),(105,787),(124,807),(146,823),
         (149,871),(108,902),(74,912),(40,919),
         (-30,919),(-77,913),(-95,900),(-142,874)]
    p=fillet(np.array(pts,float),8)
    prism('shield',p,-344.7,-340.8,BLACK,G,1.15,False,yz)
    # Short lips stand forward of the timing loop, away from the pulleys.
    tube('edge',[(-342,y,z) for y,z in [*p,p[0]]],2.55,dark,G,10)
    for y,z in [(-41,899),(-74,818)]:
        ring((y,z),'pillar',-348.5,-334,4.6,12,BLACK,20)
        cut(lathe_x('tool',(0,y,z),[(.1,-350),(4.55,-350),(4.55,-330),(.1,-330)],BLACK,G,18))
        bolt((-349,y,z),8,'x',-1,G,steel)
    for y in (-103,104):
        box('detent',(-340.9,y-6,857),(-334,y+6,873),dark,G,2)
    ring((0.,b.PUMP_Z),'rib',-346.2,-343.8,34.5,38,BLACK,40)
