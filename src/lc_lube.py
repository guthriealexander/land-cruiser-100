"""Lower sump and spin-on filter, US 2UZ-FE VVT-i.

Assembly and fastener counts from RM0010U PXQ002X plate 13 and SJW002X
step 5. The sump rail follows the seal diagram. Geometry is illustrative,
including the two nut locations, threads, the can seam and wrench flats.
"""
import numpy as np
from lc_lib import part,mesh,tube,bolt,loft,lathe_v,offset,ccw
from lc_mat import mat,STEEL,BLACK,DARK,RUBBER,ALLOY
from lc_frame import turn
from lc_shields import stamp,outline,circle
from lc_controls import label
G='Engine'
DOWN=(0,0,-1)
Z=(0,0,1)
PAN=mat('Oil sump enamel',(47,45,44),.58,.36)
CAN=mat('Oil filter enamel',(28,30,35),.34,.28,.24)
INK=mat('Filter screen print',(209,212,211),.12,.53)
WASH=mat('Drain washer coating',(73,114,128),.55,.58)
def rim_pattern():
    def plan(p):
        q=np.array(p,dtype=float)
        return np.c_[(q[:,0]-21)*2.26-247,(82-q[:,1])*1.76]
    rail=plan([(21,70),(29,60),(52,57),(76,57),(99,51),(110,28),
           (129,16),(156,16),(185,15),(198,29),(199,55),(199,84),
           (197,108),(182,128),(164,148),(141,151),(116,151),(90,148),
           (80,131),(68,112),(44,111),(26,105)])
    edge=ccw(outline(plan([(17,65),(28,54),(92,53),(102,45),(104,25),(123,12),
               (187,10),(203,24),(204,109),(166,154),(86,155),
               (68,118),(22,115),(16,96)]),16,5))
    return rail,edge,offset(edge,20)

def sump(EX,EZ,plated):
    # The rear bowl is much deeper than the narrow forward tongue.
    z=EZ(806)
    seat=EZ(706)
    # The floor boss, punched hole, seal and plug share one estimated
    # local station. With the engine installed this leaves a straight
    # approach ahead of the fixed beam through the No.3 service door
    # (RM000000PXT002X, A115998), clear of the internal strainer.
    px=64.
    rail,edge,inner=rim_pattern()
    with part('No.2 oil pan',G,'traced',40,out=DOWN,move='Oil pan drain plug'):
        # Stamped rail and fastener clearance holes. The upper face seals
        # against No.1. Hardware is attached to this removable pan.
        stamp('sump rim',edge,[inner]+[circle(x,y,3.8,n=12) for x,y in rail],
               lambda x,y:seat,EZ(701)-seat,PAN,10,group=G)
        for i,(x,y) in enumerate(rail):
            lathe_v('seat',(x,y,seat),[(3.6,.1),(7.4,.1),(7.4,-1),(3.6,-1)],plated,G,14)
            if i in (1,20):
                turn('nut',(x,y,seat),DOWN,[(1,3),(1,6.1),(6.3,6.1),(6.3,3)],plated,6)
                lathe_v('shank',(x,y,seat),[(.1,-9),(2.8,-9),(3,1),(.1,1)],STEEL,G,10)
            else:bolt((x,y,seat-1),6,'z',-1,G,plated,'bolt')
        # Continuous pressed wall. Match the two floor perimeters at
        # constant thickness, and keep clear of the pickup and axle tube.
        floor=ccw(outline([(-54,-49),(-39,-82),(-24,-98),(93,-98),(130,-64),
                      (135,-54),(135,89),(120,98),(-42,97),(-54,72)],17,5))
        # Assign the two irregular outlines the same ordered stations.
        # The large overhang stays near the rail. A smooth blend eases
        # the forward tongue into the bowl without curling the wall.
        center=np.array([38.,0.])
        def roll(points):
            src=points-center
            return np.roll(points,-np.argmin(np.abs(np.arctan2(src[:,1],src[:,0]))),axis=0)
        def stations(points):
            ring=np.vstack([points,points[0]])
            s=np.cumsum(np.r_[0,np.linalg.norm(np.diff(ring,axis=0),axis=1)])
            return ring,s/s[-1]
        inner=roll(inner)
        _,guide=stations(inner)
        ring,scale=stations(roll(floor))
        base=np.c_[np.interp(guide[:-1],scale,ring[:,0]),np.interp(guide[:-1],scale,ring[:,1])]
        rings=[]
        for a,b in [(0,0),(.025,.047),(.085,.14),(.37,.39),(.67,.64),
                    (.84,.82),(.92,.92),(.975,.977),(1,1)]:
            xy=(1-a)*inner+a*base
            portion=np.clip((-inner[:,0]-51)/82,0,1)
            portion=portion*portion*(3-2*portion)
            h=seat-(seat-z)*(b+(max(.18*b,(b-.78)*4.545455)-b)*portion)
            rings.append(np.c_[xy,h])
        loft('sump draw',rings,PAN,G,caps=False,sharp=57)
        stamp('sump floor',base,[circle(px,0,6.4)],lambda x,y:z,3.1,PAN,9,group=G)
        for x in (-11,41,84):
            for s in (-1,1):
                tube('emboss',[(x-8,78*s,z+.5),(x-9,59*s,z),(x-6,46*s,z),
                     (x,44*s,z),(x+6,46*s,z),(x+9,59*s,z),(x+8,78*s,z+.5)],
                    2.2,PAN,G,7,transport=True)
        lathe_v('drain boss',(px,0,z),[(6.15,-2),(10,-2),(15,0),(13,4),(9,9),(6,9),(6,-2)],PAN,G,24)
    with part('Oil pan drain plug',G,'traced',39,out=DOWN):
        lathe_v('body',(px,0,z),[(.1,-4),(10.6,-4),(10.6,-3.6),(5.9,-3.6),
              (5.9,10),(5,11),(.1,11)],plated,G,20)
        # 14 mm across flats. The gasket can be seen between the flange
        # and the rim even with the plug installed.
        turn('bolt',(px,0,z),DOWN,[(3.8,.1),(3.8,8.15),(9.6,8.15),(10.1,7.5),(10.1,.1)],plated,6)
        lathe_v('flange',(px,0,z),[(6.1,-3.65),(10.5,-3.65),(10.75,-4.6),(9,-5.2),(6.1,-5.2)],plated,G,25)
    with part('Engine oil drain plug gasket',G,'estimated',39,out=DOWN,move='Oil pan drain plug'):
        lathe_v('gasket',(px,0,z),[(6.2,-2),(10.6,-2),(10.8,-2.2),(10.8,-3.45),
            (10.5,-3.6),(6.2,-3.6),(6.2,-2)],WASH,G,28)

def spin_on():
    # Seating face and axis are shared with the water-to-oil cooler.
    from lc_cooling import OC as p,OD as d
    with part('Oil filter',G,'estimated',40,out=tuple(d)):
        turn('seal',p,d,[(0,27),(0,31.8),(2,32.3),(4,31.7),(4,27)],RUBBER,36)
        # Stamped base plate with oil inlets and threaded central return.
        face=np.cross([0,0,1],d);face/=np.linalg.norm(face)
        side=np.cross(d,face)
        holes=[circle(0,0,9.3,n=25)]+[circle(np.cos(a)*17.2,np.sin(a)*17.2,3.1,n=10)
            for a in np.linspace(0,2*np.pi,8,endpoint=False)]
        def frame_uv(xy,t):
            return (p+d*t)+xy[:,0,None]*face+xy[:,1,None]*side
        from lc_lib import triangulate
        uv,tri=triangulate([circle(0,0,35,n=42)]+holes,6)
        mesh('filter base',frame_uv(uv,2.65),[a[::-1] for a in tri],STEEL,G)
        turn('neck',p,d,[(1,9),(1,11),(3,11),(12,10.5),(12,9)],ALLOY,24)
        turn('crimp',p,d,[(2.3,33),(2.1,37.6),(3.2,39.4),(6,39.6),
           (7,38.3),(7.4,36),(5.8,34),(2.3,33)],CAN,42)
        # Fluted end on a 14-sided service cup.
        k=np.linspace(0,2*np.pi,56,endpoint=False)
        normal=face*np.cos(k[:,None])+side*np.sin(k[:,None])
        facets=1/np.cos(np.remainder(k+np.pi/14,np.pi/7)-np.pi/14)
        shell=[]
        for t,r,w in [(5,37.8,0),(8,37.9,0),(66,37.9,0),(70,37.5,.3),
                (75,36.5,.95),(91,36.5,1),(94,35.5,.93),(96,32,.6),
                (97,29,.22),(98.2,22,0),(98.5,8,0),(98.5,.7,0)]:
            shell.append(p+d*t+normal*(r*(1+(facets-1)*w))[:,None])
        loft('canister',shell,CAN,G,sharp=23,caps=False)
        turn('end',p,d,[(97,.1),(97,1),(98.5,1),(98.5,.1)],CAN,14)
        # Bend each character over the can. The original 90915-20004 is
        # shown here. The part list also gives the service replacement.
        down=np.array([-.15,0,-1.])
        toward=down-d*np.dot(d,down);toward/=np.linalg.norm(toward)
        right=np.cross(toward,d)
        for word,t,h,w in [('TOYOTA',52,5.5,39),('OIL FILTER',43,3.6,41),('90915-20004',33,5.5,57)]:
            obj=label(word,(0,0,0),h,w,INK,(1,0,0),(0,1,0),G)
            for v in obj.data.vertices:
                a=v.co.y*1000/38
                q=p+d*(t+v.co.x*1000)+(toward*np.cos(a)+right*np.sin(a))*38.15
                v.co=(q[1]/1000,q[0]/1000,q[2]/1000)
            obj.data.update()

# RM000000SMU003X plate 13, SMR003X step 25 and the shapes of the
# 15301-50080 stick and 11452-50121 guide. The path is illustrative.
LEVEL=np.array([-9.,128.,565.])
SLOPE=np.array([-.06,1.,.75])
SLOPE/=np.linalg.norm(SLOPE)
TOP=np.array([-170.,382.,1055.59])

def port():
    from lc_lib import cut
    d=SLOPE
    turn('guide casting',LEVEL,d,[(-30,.1),(-30,11),(6,13),(18,10),(18,.1)],ALLOY,22)
    cut(tube('cutter',[LEVEL-71*d,LEVEL+48*d],6.75,STEEL,G,20))
    # The side wall carries a short threaded boss for the stay.
    turn('ear',(-39,128,582),(0,1,0),[(-2,3.4),(-2,11),(28,9),
         (28,3.4)],ALLOY,16)

def hollow(name,points,inner,outer,metal,group=G,segments=18):
    # Parallel-transport section frame, with annular end faces.
    p=np.asarray(points,float)
    a=np.gradient(p,axis=0)
    a/=np.linalg.norm(a,axis=1)[:,None]
    frames=np.zeros_like(a)
    frames[0]=np.cross(a[0],np.eye(3)[np.argmin(np.abs(a[0]))])
    frames[0]/=np.linalg.norm(frames[0])
    for j in range(1,len(a)):
        r=a[j-1]+a[j]
        frames[j]=frames[j-1]-r*(2*(frames[j-1]@r)/(r@r))
    phi=np.linspace(0,2*np.pi,segments,endpoint=False)[None,:,None]
    section=frames[:,None]*np.cos(phi)+np.cross(a,frames)[:,None]*np.sin(phi)
    profile=np.concatenate([p[:,None]+outer*section,(p[:,None]+inner*section)[::-1]])
    return loft(name,np.concatenate((profile,profile[:1])),metal,group,caps=False)

def dipstick():
    from lc_lib import box,curve,cut
    j=LEVEL
    d=SLOPE
    path=curve([j-d*28,j,j+d*25,(-16,182,596),(-24,252,609),
        (-27,320,612),(-31,365,635),(-42,381,693),(-92,382,785),
        (-144,383,884),(-163,377,961),(-170,382,1032),TOP],5)
    # The two ends stay coaxial with the port and the grip. A free spline
    # can otherwise flare beside the shoulder and run into both seals.
    t=(path-j)@d
    low=np.clip((31-t)/12,0,1)[:,None]
    path+=low*(j+t[:,None]*d-path)
    high=np.clip((path[:,2]-TOP[2]+38)/12,0,1)[:,None]
    path[:,:2]+=high*(TOP[:2]-path[:,:2])
    with part('Oil dipstick guide',G,'estimated',50,out=(0,.43,1),
              move='Engine oil dipstick'):
        hollow('guide tube',path,3.88,5.75,DARK)
        turn('rolled flange',j,d,[(11,5.65),(11,6.3),(18.3,6.3),(19,8.8),
             (25,8.8),(26,5.65)],STEEL,20)
        turn('flared end',TOP,Z,[(-26,5.8),(-26,6.7),(-10,8.6),(-2,8.9),
             (-1,9.9),(2,9.9),(2,7.5),(-8,7.4),(-20,5.8)],DARK,20)
        # Welded support below the bend, from tube to pan boss.
        turn('support eye',(-39,156.2,582),(0,1,0),[(0,4.3),(0,10),(3.6,10),
             (3.6,4.3)],DARK,18)
        box('support',(-35,156.3,576),(-17.5,159.7,589),DARK,G,1.3)
        bolt((-39,160,582),8,'y',1,G,STEEL)
    with part('Dipstick guide O-ring',G,'estimated',50,out=(0,.43,1),move='Oil dipstick guide'):
        turn('seal',j,d,[(8+1.6*np.cos(a),round(6.22-.36*float(np.sin(a)),5))
             for a in np.linspace(0,np.pi*2,12,endpoint=False)+np.pi*7/12],RUBBER,24)
    with part('Engine oil dipstick',G,'estimated',40,out=(0,.08,1)):
        tube('blade',np.vstack([j-d*114,j-d*76,j-d*68,j-d*42,path,TOP+[0,0,9]]),
            2.42,STEEL,G,8,False,(1,.22),transport=True)
        for k in (108,80):
            tube('level mark',[j-d*k,j-d*(k-1.3)],2.55,DARK,G,10,False,(1,.32))
        turn('grip seal',TOP,Z,[(-16,.1),(-16,3.2),(-5,3.2),(.2,3.64),(2.3,6.9),
             (2.2,10),(6,10),(7,8.2),(14,8.2),(18,6),(28,6),(28,.1)],BLACK,20)
        for zz in (14,19,24):
            turn('rib',TOP,Z,[(zz-1,5.5),(zz-1,8),(zz+1,8),(zz+1,5.5)],BLACK,20)
        x,y,z=TOP
        box('T grip',(x-25.2,y-8.25,z+26),(x+25.2,y+8.25,z+40),BLACK,G,6.6,False,5)
        label('ENGINE OIL',TOP+[0,0,40.18],4.6,40,INK,
              right=(-1,0,0),up=(0,1,0),group=G)
