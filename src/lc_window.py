"""Inside of the side doors, approximate, in the windows-up position.

2006 US RM0010U, FRONT and REAR DOOR components and disassembly,
RM0000018PD000X / RM0000018PH000X. Crossed front arms, single rear
arm, locking and release cables, rigid outside links. The arm angles,
reduction gears, latch fork and stampings illustrate the relationships.
Do not use for measurements, spring indexing or linkage adjustment.
"""
import math
import numpy as np
from lc_lib import box,fillet,loft,mesh,tube,lathe,part,prism,curve,smooth
from lc_mat import mat,BLACK,STEEL,SATIN,RUBBER,CHROME
import lc_door_looms as loom
G='Cabin'
ZINC=mat('Galvanized regulator',(166,171,160),.68,.32)
RESIN=mat('Regulator rollers',(214,206,170),.04,.52)
PRESS=mat('Drive bracket',(85,90,86),.62,.44)
HOOK=mat('Latch coating',(49,52,51),.37,.39)
PLASTIC=mat('Lock dust cover',(190,182,157),0,.59)
CLIP=mat('Latch retainers',(155,149,93),.09,.57)
WASHER=mat('Shim steel',(90,95,101),.72,.25)

def disk(name,x,y,z,r,t,m,seg=20):
    lathe(name,[(0,-t/2),(r-1,-t/2),(r,-t/2+.7),(r,t/2-.7),(r-1,t/2),(0,t/2)],m,(x,y,z),G,seg,True)

def flange(x,y,z):
    disk('pilot',x,y,z,2.9,5.8,STEEL,12)
    lathe('flange',[(4,-1.75),(8.2,-1.75),(9,-1),(9,0),(4,0)],ZINC,(x,y,z),G,20,True)
    lathe('bolt',[(0,-6.7),(5.5,-6.7),(6.1,-6),(6.1,-1.75),(0,-1.75)],SATIN,(x,y,z),G,6,True)

def arm(a,b,y,w=22):
    """Pressed return on both sides of a slightly tapered stamped arm."""
    x,z=a;u,v=b; norm=math.hypot(u-x,v-z)
    dx=(u-x)/norm;dz=(v-z)/norm
    rings=[]
    for t,w0 in ((-9,6),(-6,10),(5,w*.51),(28,w*.50),(norm-24,w*.41),(norm-3,10),(norm+7,7),(norm+9,3)):
        rings.append([(x+dx*t-dz*b,y+h,z+dz*t+dx*b) for b,h in [
             (-w0,-2),(-w0,3),(-w0+2,3),(-w0+2,0),(w0-2,0),(w0-2,3),(w0,3),(w0,-2)]])
    loft('flanged lifting arm',rings,ZINC,G,mirror=True,sharp=39)
    tube('stiffening rib',[(x+dx*t,y-2,z+dz*t) for t in (24,norm-24)],2.2,ZINC,G,8,True)

def channel(x0,x1,y,z,bottom=False):
    def ring(x):
        return [(x,y+d,z+h) for d,h in [
            (-6,11),(6,11),(6,-11),(-6,-11),(-6,-5),(-4,-5),(-4,-9),(4,-9),
            (4,9),(-4,9),(-4,5),(-6,5)]]
    loft('sash channel' if not bottom else 'link guide',[ring(x) for x in (x0,x1)],
         PRESS if bottom else ZINC,G,mirror=True,sharp=30)
    for x in (x0+2,x1-2):
        box('end stop',(x-2,y-4,z-9),(x+2,y+4,z+9),HOOK,G,1,True)

def slider(x,y,z,arm_y):
    disk('slide roller',x,y,z,8.6,7,RESIN)
    disk('roller rivet',x,(y+arm_y)/2-2,z,4,y-arm_y+6,STEEL,12)
    disk('rivet head',x,arm_y-3,z,6.6,2.4,SATIN,16)

def sector(x,y,z,angle):
    # Counterbalance spring and partial toothed sector sit behind the arm.
    def polar(a,r):return (x+r*math.cos(a),z+r*math.sin(a))
    base=angle-.74
    pitch=1.48/15
    points=[polar(base,60)]
    for n in range(15):
        points.extend(polar(base+(n+f)*pitch,r) for f,r in ((0,75),(.2,79.2),(.57,79.2),(.8,75)))
    points.extend(polar(a,60) for a in np.linspace(angle+.74,base+.05,20))
    prism('sector teeth',np.array(points),y-2.6,y+2.6,PRESS,G,.32,True)
    for a in (angle-.62,angle,angle+.62):
        pts=[polar(a-.38,8),polar(a-.07,68),polar(a+.07,68),polar(a+.38,8)]
        prism('sector web',np.array(pts),y-1.7,y+1.7,ZINC,G,.7,True)
    disk('gear hub',x,y,z,20,6,PRESS,28)
    spring=[]
    for a in np.linspace(0,math.tau*4.5,170):
        u,v=polar(a,8+.69*a)
        spring.append((u,y-5,v))
    tube('flat spring',spring,1.56,HOOK,G,6,True,transport=True)
    px,pz=polar(angle,91.4)
    p=[]
    for k in range(12):
        for f,r in ((0,12),(.16,15),(.56,15),(.75,12)):
            a=(k+f)*math.tau/12
            p.append((px+r*math.cos(a),pz+r*math.sin(a)))
    prism('pinion',np.array(p),y-3,y+3,ZINC,G,.21,True)
    disk('spindle',px,y+1,pz,5.4,13,STEEL)
    return px,pz

def regulator(nm):
    rear=nm=='Rear'; asm=nm+' door'
    x,z=(2109,973) if rear else (1153,922)
    pivot=(x,z)
    top=1172
    u=2244 if rear else 1435
    t=asm+' service hole cover'
    with part(asm+' window regulator',asm,'estimated',50,'4 bolts' if rear else '6 bolts','8.0',
              (0,-1,0),t+'; '+asm+' glass'):
        # Guide roller lives on the outboard face of the upper link.
        arm(pivot,(u,top),839,28)
        slider(u,851,top,839)
        if not rear:
            # The crossing pivot lies at the midpoint of both links.
            arm((u,z),(x,top),830,24)
            cx=(x+u)/2;cz=(z+top)/2
            disk('scissor boss',cx,834.5,cz,15,9,WASHER)
            disk('pivot pin',cx,834,cz,7.3,18,STEEL)
            disk('peened head',cx,824,cz,9.2,3,SATIN)
            channel(1353,1561,846,z,True)
            slider(u,846,z,830)
            slider(x,851,top,830)
            for q in (1374,1539):
                disk('mount',q,833.5,z,10,11,PRESS)
                flange(q,827.3,z)
            channel(1055,1541,851,top)
            for q in (1127,1476):
                box('sash mounting tab',(q-16,842,top+8),(q+16,848,1199),PRESS,G,2,True)
                shoe(q-19,q+19,False)
                flange(q,842,1191)
        px,pz=sector(x,851,z,math.radians(206 if rear else 198))
        # Reducer flange, motor barrel and weatherproof plug.
        disk('reducer',px,863,pz,33,14,PRESS,28)
        disk('raised cover',px,871,pz,24,4,STEEL,28)
        disk('bearing cap',px,874,pz,11,3,HOOK)
        for a in np.linspace(0,math.tau,5,endpoint=False):
            disk('staked pin',px+29*math.cos(a),870,pz+29*math.sin(a),2.9,3,SATIN,10)
        # The motor turns the worm drive tangentially to the pinion.
        q=px-34
        for lo,hi,r,m in ((-18,-3,13,BLACK),(-3,69,16,STEEL),(69,79,14,BLACK)):
            tube('drive motor',[(q,855,pz+lo),(q,855,pz+hi)],r,m,G,16,True)
        box('worm housing',(q-12,841,pz-9),(px-9,867,pz+20),PRESS,G,3,True)
        # Keep the plug out of the worm casing and the motor barrel.
        loom.device(nm[0]+'reg')
        if rear:
            lead=[(q,855,pz-9),(q-16,847,pz-25),(2055,842,862),
                  (2061,847,885),(2067,850,885)]
        else:
            lead=[(q,855,pz-9),(q-16,847,pz-22),(999,844,886),(995,845,908)]
        tube('pigtail',curve(lead,6),3.4,BLACK,G,8,True,transport=True)
        pts=[(x+u,z+v) for u,v in [(-110,-18),(-84,-62),(1,-57),(36,-13),(25,49),(-24,59),(-101,32)]]
        prism('backplate',fillet(np.array(pts,float),8,4),838,841,ZINC,G,0,True)
        disk('arm hub',x,841,z,17,14,WASHER)
        disk('centre pivot',x,844,z,8,31,STEEL)
        disk('pivot head',x,830.3,z,9.5,4,SATIN)
        for q,h,y in bolt_pattern(rear)[:4]:
            disk('mounting ear',q,832,h,10,12,PRESS)
            flange(q,y-.7,h)
    if rear:
        # The channel comes out with the rear glass. No separate front
        # scissor or front glass-to-regulator bolts belong on this door.
        with part('Rear door glass channel',asm,'estimated',50,'part of rear glass','',(0,0,1),t):
            channel(1934,2314,851,top)
            box('channel bed',(1936,842,1182),(2312,848,1204),ZINC,G,2,True)
            shoe(1942,2306,True)

def lock(nm):
    rear=nm=='Rear'
    asm=nm+' door'
    from lc_checks import striker as center
    x0,y0,z=center(nm)
    x,y=x0-24,y0-22
    from lc_doors import cable_seat
    xx,yy=cable_seat(rear)
    # The fixed, vertical post of the U-shaped body striker sits in the
    # open throat of the latch plate. No kinematics assigned to the pawl.
    with part(asm+' lock',asm,'estimated',40,'3 screws','5.0',(0,-1,0),
              asm+' service hole cover; '+asm+' latch cables'):
        frame=lambda a,b,d: np.stack([d,y+a,z+b],-1)
        plan=[(-12,-31),(-7,-49),(24,-49),(38,-37),(38,41),(25,52),(-5,48),(-12,31),
              (-12,22),(5,22),(10,18),(10,-18),(5,-22),(-12,-22)]
        prism('lock face',fillet(np.array(plan,float),3,4),x+5,x+9,ZINC,G,.6,True,frame)
        prism('latch spacer',fillet(np.array(plan,float),4,4),x-4,x+4.8,HOOK,G,.7,True,frame)
        for u,v in ((3,34),(3,-34),(26,-34)):
            pt=np.array([x+9.1,y+u,z+v])
            tube('torx screw',[pt,pt+[2,0,0]],6.4,SATIN,G,20,True)
            poly=[(u+(3.4 if i%2 else 2)*math.cos(a),v+(3.4 if i%2 else 2)*math.sin(a))
                  for i,a in enumerate(np.linspace(0,math.tau,12,endpoint=False))]
            prism('star socket',np.array(poly),x+11,x+11.5,BLACK,G,0,True,frame)
        yb=y+(24 if rear else 29)
        pts=[(x+a,z+b) for a,b in ((-8,-45),(-49,-48),(-69,-23),(-62,18),(-65,34),
                                   (-53,53),(-23,61),(1,46),(0,21),(-11,13),(-12,-18),(-3,-28))]
        prism('latch stamping',fillet(np.array(pts,float),7,4),yb-8,yb+8,ZINC,G,1.2,True)
        # Show the fork in the released position. With a rigid door
        # group, a closed claw would sweep through the fixed striker.
        # Leave the inner side open for the post at the start of travel.
        poly=[(x+a,y+b) for a,b in ((-32,-3),(-28,-14),(-9,-13),(-8,1),
               (-5,6),(1,7),(7,5),(8,-10),(12,-11),(12,9),(8,14),
               (-19,14),(-30,8))]
        prism('fork',fillet(np.array(poly,float),2,4),z-6,z+6,HOOK,G,.45,True,
              frame=lambda a,b,d:np.stack([a,b,d],-1))
        tube('fork pin',[(x-20,y,z-14),(x-20,y,z+14)],5,STEEL,G,14,True)
        box('fork support',(x-31,y-7,z-19),(x-12,y+26,z-10),PRESS,G,2,True)
        for q,h in ((x-38,z+43),(x-18,z+31),(x-34,z-23)):
            disk('swaged rivet',q,yb-9,h,5.5,3,SATIN,16)
        from lc_door_keys import links
        links(rear,x,y,z,yb)
        for sg in (1,-1):
            h=z+29+sg*11
            tube('cable lever',[(xx+8.49,yy,h),(xx+17,yb,h-7),(x-37,yb-6,z+24)],4.2,PRESS,G,9,True)
            # Leave the mouth of the barrel seat open to the cable.
            # Both stamped ears bear on the nickel-plated nipple.
            for s in (-1,1):
                disk('barrel seat',xx,yy+4.77*s,h,5.6,2,RESIN)
            box('seat', (xx+4.14,yy-5.2,h-3.6),(xx+8.5,yy+5.2,h+3.6),PRESS,G,.75,True)
        mx,my=(2541,868) if rear else (1619,856)
        # Housed lock actuator with a separate harness connection.
        p=np.array([(mx+u,z-55+v) for u,v in [(10,-13),(26,-20),(55,-12),(61,9),(55,34),(32,53),(12,39),(-4,19)]],float)
        for l,r,m in ((0,13,PLASTIC),(-3,0,HOOK),(-12,-3,RESIN)):
            prism('actuator case',fillet(p,7,4),my+l,my+r,m,G,1.4,True)
        disk('actuator cover',mx+36,my-13,z-45,21,4,PLASTIC)
        disk('worm boss',mx+36,my-16,z-45,7,4,PRESS)
        for u,v in ((18,35),(18,-6),(52,12)):
            disk('case stake',mx+u,my-14,z-55+v,2.6,4,SATIN,10)
        loom.device(nm[0]+'lock')
        if not rear:
            tube('link protector',[(x-61,yb-10,888),(x-29,yb-10,897)],10.6,BLACK,G,14,True)
            lathe('protector clip',[(0,-2),(5.5,-2),(5.5,0),(2.3,0),(2.3,5),(0,5)],
                  CLIP,(x-49,yb-21,891),G,14,True)
        else:
            # The child protector is on the inboard return of the
            # LH and RH jambs, below the latch mouth.
            from lc_door_seals import child
            child(x,y,z)

def striker(x,y,z):
    frame=lambda a,b,d:np.stack([d,y+a,z+b],-1)
    plate=[(-33,-23),(-31,-31),(-20,-38),(-3,-34),(10,-23),(10,23),(-3,34),(-20,38),(-31,31),(-33,23)]
    prism('striker plate',fillet(np.array(plate,float),7,4),x-4,x+2,ZINC,G,1.5,True,frame)
    prism('anti rattle pad',fillet(np.array(plate,float),5,4),x+2,x+4,HOOK,G,.44,True,frame)
    for h in (-24,24):
        c=np.array((x-5,y-10,z+h))
        tube('screw',[c-[1,0,0],c+[2.1,0,0]],7.5,SATIN,G,20,True)
        p=[(-10+(4 if i%2 else 2.6)*math.cos(a),h+(4 if i%2 else 2.6)*math.sin(a))
            for i,a in enumerate(np.linspace(0,2*math.pi,12,endpoint=False))]
        prism('star recess',np.array(p),x-6.4,x-6,BLACK,G,0,True,frame)
    path=[(x-3,y-22,z-14),(x-19,y-22,z-14),(x-24,y-22,z-9),
          (x-24,y-22,z+9),(x-19,y-22,z+14),(x-3,y-22,z+14)]
    tube('striker',curve(path,2.8),4.85,STEEL,G,12,True,transport=True)

def land(x,rear):
    """Return a point inside the traced lower fold of the glass."""
    if rear:
        y=855.1-(x-1936)*.00445
        z=1211.1+(x-1936)*.006
    else:
        y=856.3+(x-1127)*.0085 if x<1300 else 857.7
        z=1203.8+(x-1127)*.006
    return y,z

def shoe(x0,x1,rear):
    """Support the pane along its actual curved edge in the closed pose."""
    profiles=[]
    for x in np.linspace(x0,x1,13 if rear else 5):
        y,z=land(x,rear)
        profiles.append([(x,b,c) for b,c in [
           (842,z-11),(845,z-13),(y+3,z-6),(y+3.5,z+.65),
           (y+2.8,z+.65),(y+.2,z-.42),(y-1,z-.4),(y-3.8,z+5),
           (y-6,z+5),(845,z-6),(842,z-6)]])
    loft('glazing shoe',profiles,RUBBER,G,mirror=True,sharp=48)

def inner_return(objects,key):
    """Turn the inner sheet inboard behind the regulator sash."""
    start,stop=(1912,2326) if key=='Rear' else (1027,1568)
    for sign,ob in zip((1,-1),objects):
        for v in ob.data.vertices:
            y,x,z=v.co*1000
            if z<1088 or z>1248 or x<start-90 or x>stop+84:continue
            gain=smooth(start-90,start,x)*(1-smooth(stop,stop+84,x))
            k=gain*smooth(1088,1148,z)*(1-smooth(1208,1248,z))
            target=814+max(0,z-1188)*.12
            v.co.x+=sign*min(0,target-abs(y))*k*.001
        ob.data.update()
        # The reinforcement ends at the belt rail. Its lower opening is
        # behind the inner pressing and the service-hole cover.
        loom.passage(ob,((start+stop)*.5,sign*855,1006),
                     ((stop-start)*.5+3,146),49,True,corners=32)

def belt_return(parts,nm):
    rear=nm=='Rear'
    x0,x1,z=(1886,2346,1211) if rear else (1013,1584,1204)
    for s,ob in zip((1,-1),parts):
        loom.passage(ob,((x0+x1)*.5,s*846,z),((x1-x0)*.5,28),48,True,corners=8)
    rings=[]
    for x in np.linspace(x0,x1,21):
        y,z=land(x,rear)
        edge=y-6
        rings.append([(x,u,h) for u,h in [
            (806,z-9),(806,z-4),(812,z-2),(823,z-1),(edge-4,z+5),
            (edge,z+6),(edge-2,z+2),(821,z-6),(814,z-9)]])
    loft('inner glass sweep',rings,RUBBER,G,mirror=True,sharp=47)

def bolt_pattern(rear):
    x,z=(2109,973) if rear else (1153,922)
    sites=[(x+u,z+w,826) for u,w in ((-93,-13),(11,-34),(17,27),(-47,42))]
    if not rear:sites.extend([(1374,922,828),(1539,922,828)])
    return sites

def service_seats(objects,rear,cover=False):
    """Give each fastener a pressed land under the water shield."""
    sites=bolt_pattern(rear)
    for ob in objects:
        for v in ob.data.vertices:
            y,x,z=v.co*1000
            if z<810 or z>1140:continue
            u=abs(y)
            for q,h,seat in sites:
                d=math.hypot(x-q,z-h)
                if d>55:continue
                k=1-smooth(24,55,d)
                if cover:
                    u-=max(0,u-(seat-7.6))*k
                else:
                    u+=((seat-.3)-u)*k
            if rear and cover:
                # Roll the leading edge of the water shield toward the
                # inside of the door just above the speaker seal.
                gain=(1-smooth(1938,1968,x))*smooth(860,890,z)*(1-smooth(929,951,z))
                u-=3*gain
            if not rear and not cover:
                # The forward arm crosses the service-hole lip. Keep
                # that return behind the vapor barrier and ahead of the
                # scissor rib in its fully closed position.
                d=abs(z-922-(1435-x)*250./282.)*.75
                strip=(1-smooth(22,50,d))*smooth(1170,1227,x)*(1-smooth(1450,1485,x))
                collar=1-smooth(56,90,math.hypot(x-1230,z-987))
                seat=min(math.hypot(x-q,z-h) for q,h,_ in sites)
                u-=max(0,u-824.5)*max(strip,collar)*smooth(23,36,seat)
            v.co.x=math.copysign(u*.001,y)
        ob.data.update()
    if not cover:
        for x,z,y in sites:
            loom.open_pair(objects,(x,y,z),(3.7,3.7),12)
