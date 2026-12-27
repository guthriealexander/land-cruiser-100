"""Side-door hinges, sliding checks, wire boots and the adjacent jambs.

Toyota 2006 RM0010U RM0000018PC000X and RM0000018PG000X, plate 2.
BRM080E DI-4 gives two same-side hole spacings. The pin axes, offsets,
check profiles, aperture shapes and position of the hinge leaves are
estimated from the fitted panels and original-equipment part photos.
Coordinates are for the LH side in millimetres, mirrored on the RH side.
"""
import math
import numpy as np
from lc_lib import part, mesh, loft, tube, prism, box, bolt, lathe_v, fillet, triangulate, smooth
from lc_mat import BLACK, RUBBER, SATIN, STEEL, PAINT, DARK, BRASS
from lc_shields import circle,outline
from lc_frame import turn
import lc_points as M

G='Openings'
X,Y,Z=np.eye(3)
def data(name):
    if name=='Front':
        return (694,892,800),749,(686,838,835),(660,836,922),(812,898)
    return (1771,905,800),1827,(1788,852,867),(1756,848,933),(825,908)

def radiused(a,b,c,d,r):
    return outline([(a,c),(b,c),(b,d),(a,d)],r,8)

def plate(name,edge,holes,h,t,mat,axis='x'):
    """Folded hardware flange with a wall on each hole."""
    uv,faces=triangulate([edge,*holes],10)
    n=len(uv)
    v=np.vstack([np.c_[uv,np.full(n,d)] for d in (h,h+t)])
    if axis=='x':v=v[:,[2,0,1]]
    if axis=='y':v=v[:,[0,2,1]]
    ends=set()
    for f in faces:
        for i,j in zip(f,f[1:]+f[:1]):
            if (j,i) in ends:ends.remove((j,i))
            else:ends.add((i,j))
    f=[q[::-1] for q in faces]+[tuple(i+n for i in q) for q in faces]
    f.extend((i,j,j+n,i+n) for i,j in sorted(ends))
    mesh(name,v,f,mat,G,42,True,True)

def wheel(name,p,d,a,b,r,R,m=STEEL,n=20):
    turn(name,p,d,[(a,r),(a,R),(b,R),(b,r)],m,n,True)

def pin(p,d,a,b,r,m=STEEL):
    turn('spindle',p,d,[(a,.1),(a,r*.9),(a+.55,r),(b-.55,r),(b,r*.86),(b,.1)],m,18,True)

def bar(name,a,b,width,height,m):
    a,b=np.array(a,float),np.array(b,float)
    x,y,z=b-a
    v=np.array((-y,x,0))*width/(2*math.hypot(x,y))
    loft(name,[[p+v*s+Z*t*height/2 for s,t in
                 ((1,1),(1,-1),(-1,-1),(-1,1))] for p in (a,b)],m,G,mirror=True)

def lead(objects,name,kind):
    # Shallow rolled return leaves space for the exposed pin, its leaf
    # and the folded outer flange while the door is opening.
    _,a,_,_,_=data(name)
    for ob in objects:
        t=ob.data
        count=len(t.vertices)//4
        for i,v in enumerate(t.vertices):
            y,x,z=v.co*1000
            # Clearance between the two upper door frame returns at the
            # first few degrees of opening, where the roof tapers inward.
            apex=smooth(1678,1734,x)*(1-smooth(1816,1887,x))*smooth(997,1185,z)
            if kind=='edge' and i<count:apex=0
            if apex:v.co.y+=apex*(-.005 if name=='Front' else .005)
            k=smooth(536,606,z)*(1-smooth(1084,1142,z))*(1-smooth(a-5,a+27,x))
            if not k:continue
            extra=41.5 if kind=='inner' else (0,35.8,41.5,41.5)[i//count]
            v.co.x+=math.copysign(extra*k*.001,y)
        t.update()

def latch_relief(objects,name):
    if name!='Front':return
    for ob in objects:
        t=ob.data
        for v in t.vertices:
            y,x,z=v.co*1000
            if x<1610 or x>1715:continue
            edge=smooth(1610,1673,x)*(1-smooth(1698,1715,x))
            edge*=smooth(550,620,z)*(1-smooth(1160,1190,z))
            v.co.y-=.010*edge*(1-smooth(862,890,abs(y)))
        t.update()

def service_return(objects,name):
    _,b,(_,y,z),_,_=data(name)
    for ob in objects:
        t=ob.data
        for v in t.vertices:
            u,a,h=v.co*1000
            f=(1-smooth(b+78,b+105,a))*(1-smooth(36,58,abs(h-z)))
            v.co.x-=math.copysign(f*.017,u)
        t.update()


def returns(objects,name,seal=False):
    """Seat the latch pockets, windshield post and sill return.

    The body mesh and the weatherstrip have separate section counts.
    Roll the return under the sail panel and ease the B-post below
    the upper window frame as the door clears its first few degrees.
    """
    for ob in objects:
        t=ob.data
        p=np.empty(len(t.vertices)*3,dtype=np.float32)
        t.vertices.foreach_get('co',p)
        y,x,z=(p.reshape(-1,3)*1000).T
        sign=np.sign(y)
        yy=np.abs(y)
        def ramp(a,b,w):
            u=np.clip((w-a)/(b-a),0,1)
            return u*u*(3-2*u)
        def span(a,b,c,d):
            return ramp(a,b,x)*(1-ramp(c,d,x))
        if not seal:
            y-=sign*np.maximum(0,yy-835)*span(1680,1716,1810,1845)*(1-ramp(545,595,z))
            y-=sign*np.maximum(0,yy-818)*(1-ramp(697,742,x))*ramp(1084,1136,z)*(1-ramp(1180,1208,z))
            y-=sign*18*span(1085,1203,1241,1324)*ramp(1560,1618,z)
            y-=sign*np.maximum(0,yy-854)*span(2310,2398,2640,2710)*ramp(521,638,z)*(1-ramp(1100,1235,z))
        if not seal or name=='Front':
            relief=14*ramp(798,828,z)*(1-ramp(968,985,z)) if not seal else 0
            x+=(1.5+relief)*span(1650,1683,1710,1742)*ramp(548,620,z)*(1-ramp(1152,1210,z))
            if seal:
                # Roll the hem inside the garnish. Flattening all seven
                # rows to one plane collapses the compressed bulb.
                section=span(1600,1650,1710,1760)*ramp(540,600,z)*(1-ramp(1160,1190,z))
                low=np.repeat(np.array([802.7,800.8,800.8,802.5,803,803.7,804]),len(y)//7)
                mid=np.repeat(np.array([792,775,775,792,797,801,804]),len(y)//7)
                c=ramp(747,789,z)*(1-ramp(973,1043,z))
                rib=low+c*(mid-low)
                rib+=(np.minimum(yy,804)-rib)*ramp(1064,1125,z)
                y-=sign*(yy-rib)*section
                x-=3.4*span(1650,1682,1712,1740)*ramp(650,685,z)*(1-ramp(776,815,z))
            y-=sign*8*span(1690,1723,1815,1850)*ramp(1020,1114,z)*(1-ramp(1185,1240,z))
            x-=(39 if seal else 23)*span(655,701,794,900)*ramp(1080,1150,z)*(1-ramp(1250,1338,z))
        if not seal or name=='Rear':
            x+=((17 if seal else 8)+7*ramp(718,790,z))*span(2260,2360,2650,2720)*ramp(550,627,z)*(1-ramp(1210,1280,z))
            y-=sign*10*span(2290,2370,2650,2720)*ramp(550,628,z)*(1-ramp(1220,1300,z))
        t.vertices.foreach_set('co',(np.stack((y,x,z),axis=-1)*.001).astype(np.float32).ravel())
        t.update()

def opening(objects,name,seal=False):
    """Roll the pillar flange inside the leading edge of the open door."""
    rear=name=='Rear'
    for ob in objects:
        t=ob.data
        count=len(t.vertices)//(7 if seal else 4)
        for i,v in enumerate(t.vertices):
            y,x,z=v.co*1000
            u=abs(y)
            j=i//count
            w=smooth(469,525,z)*(1-smooth(1084,1167,z))
            if not w:continue
            a=1-smooth(688,749,x)
            b=smooth(1706,1722,x)*(1-smooth(1799,1849,x)) if rear or not seal else 0
            if seal:
                cap=(813,787,787,805,811,817,819)[j]+(7 if rear else 0)
            else:
                cap=(819,812,812,790)[j]+(7 if rear else 0)
            if not seal and x>1550:
                if not rear:
                    cap=(862,862,860,843)[j]
                else:
                    k=smooth(802,815,z)*(1-smooth(955,976,z))
                    cap=(861,859,857,843)[j]-k*(35,35,35,22)[j]
            if seal and rear and x<1840:
                # The two center-pillar connectors lie inside this flange.
                gap=(33-.35*(x-1758))*smooth(554,685,z)
                gap*=(1-smooth(992,1145,z))*(1-smooth(1798,1840,x))
                v.co.y+=gap*.001
            d=max(0,u-cap)
            v.co.x-=math.copysign(d*w*max(a,b)*.001,y)
            if rear and not seal and x<1845:
                blend=smooth(552,603,z)*(1-smooth(1040,1128,z))
                blend*=1-smooth(1798,1845,x)
                xx=(1788,1789,1795,1795)[j]
                yy=(831,832,825,802)[j]
                v.co.y+=blend*(xx-x)*.001
                v.co.x+=blend*(math.copysign(yy*.001,y)-v.co.x)
        t.update()

def studs(name,label):
    h='cd' if name=='Front' else 'lm'
    other=0 if label=='upper' else 1
    x,y,z=M.SIDE[h[other]]
    if name=='Rear' and not other:
        return y,[(x,z),(x,z-31)],True
    return y,[(x,z),(x+(-31 if name=='Front' and other else 31),z)],False

def yseat(plate_y,pts,dx,dy,material):
    x,z=zip(*pts)
    edge=radiused(min(x)-10,max(x)+10,min(z)-12,max(z)+12,7)
    holes=[circle(a,c,4.65) for a,c in pts]
    plate('flange',edge,holes,plate_y+dx,dy,material,'y')

def socket(p,d):
    # A rounded end allows the flexible conduit to articulate clear
    # of the sheet metal, with its own flanged grommet at each end.
    wheel('skirt',p,d,.1,2.8,7.85,14.8,RUBBER)
    turn('neck',p,d,[(.24,.1),(.24,8.1),(2.7,8.1),(4,4.3),(9,4.3),(9,.1)],RUBBER,18,True)
    cap=[(13+7.72*math.cos(a),7.72*math.sin(a)) for a in np.linspace(0,math.pi,14)]
    turn('swivel',p,d,cap,RUBBER,18,True)

def reinforcement(name):
    # Return of the stamped A/B pillar behind the check and hinges. The
    # rear loom exits through the web above the check mounting boss.
    rear=name=='Rear'
    face=833 if rear else 819
    if rear:
        edge=[(1760,594),(1770,585),(1792,590),(1812,612),(1812,665),
              (1796,692),(1796,1050),(1788,1097),(1751,1097),
              (1741,1030),(1741,918),(1758,803),(1759,701)]
        holes=[circle(1776,893,12.8,18)]
    else:
        edge=[(644,602),(664,580),(711,583),(745,618),(745,677),
              (701,701),(668,772),(668,934),(733,976),(733,1023),
              (692,1061),(679,1092),(648,1092),(640,1044),(640,656)]
        holes=[]
    plate('reinforcement',outline(edge,5),holes,face-1.7,1.7,PAINT,'y')
    # Fold the inboard edge onto the opening frame.
    if rear:
        box('flange',(1789,822,684),(1792,832,1040),PAINT,G,.75,True)
    else:
        box('flange',(646,810,614),(648,818.8,1073),PAINT,G,.6,True)
    for level in ('upper','lower'):
        plane,sites,nut=studs(name,level)
        xs,zs=zip(*sites)
        for h in (min(zs)-10.9,max(zs)+10.9):
            box('rib',(min(xs)-6,face-1,h-1),(max(xs)+6,plane-3.9,h+1),PAINT,G,.55,True)
        for side in (-1,1):
            gap=11.4 if nut else 9.45
            x=max(xs)+gap if side>0 else min(xs)-gap
            box('rib',(x-.45,face-1,min(zs)-7.5),(x+.45,plane-3.9,max(zs)+7.5),PAINT,G,.55,True)
    _,_,a,c,_=data(name)
    x,y,z=a
    for h in (z-18,z+18):
        box('gusset',(x-27.5,face-2,h-.85),(x-24, y-11, h+.85),PAINT,G,.65,True)
    x,y,z=c
    for h in (z-16,z+16):
        box('gusset',(x-4.8,face-2,h-.85),(x-1, y-13, h+.85),PAINT,G,.65,True)
    # A rolled rim reinforces the harness pass-through.
    if rear:
        for h in (z-16,z+16):
            box('lip',(1746,face-1,h-1),(1752,831,h+1),PAINT,G,.6,True)

def body(name):
    reinforcement(name)
    if name=='Rear':latch_mount()
    _,_,a,c,_=data(name)
    for place in ('upper','lower'):
        y,pts,nuts=studs(name,place)
        yseat(y,pts,-4.2,4,PAINT)
        for x,z in pts:
            if not nuts:wheel('thread',(x,y,z),Y,-12,-4.2,4.05,7.4)
    # Locally reinforced check bolt seat. Place the grommet above it.
    x,y,z=a
    plate('check seat',radiused(y-14,y+14,z-20,z+20,5),[circle(y,z,4.6)],x-27,4,PAINT)
    wheel('thread',a,X,-33,-27,4.05,8.8)
    x,y,z=c
    plate('passage',radiused(y-17,y+17,z-18,z+18,6),[circle(y,z,12.8)],x-4,3.75,PAINT)
    wheel('grommet',c,X,-6,-.4,8.75,12.35,RUBBER)
    wheel('skirt',c,X,-5.8,-4.2,10.1,15.4,RUBBER)
    socket(c,X)

def leaf_sites(name,label):
    (x,y,_),b,_,_,_=data(name)
    _,pts,nuts=studs(name,label)
    z=sum(q[1] for q in pts)/2
    return (x,y,z),[(y-24,z-24),(y-24,z+24)]

def jamb(name):
    _,b,(_,y,z),(_,v,w),(lo,hi)=data(name)
    grommet=circle(v,w,12.75)
    holes=[grommet,radiused(y-16,y+16,z-7,z+7,4)]
    holes.extend(circle(y,z+s*24,3.65) for s in (-1,1))
    for lab in ('upper','lower'):
        _,sites=leaf_sites(name,lab)
        holes.extend(circle(a,c,4.65) for a,c in sites)
        for a,c in sites:wheel('thread',(b,a,c),X,2,10,4.1,7.2)
    plate('front face',radiused(lo,hi,606,1082,7),holes,b,2,PAINT)
    for y0,y1 in [(lo,lo+1.6),(hi-1.6,hi)]:
        box('hem',(b+1.6,y0,615),(b+12,y1,1076),PAINT,G,.65,True)
    wheel('grommet',(b,v,w),X,.25,4.75,8.85,12.45,RUBBER)
    wheel('lip',(b,v,w),X,2.1,4.6,9.4,14.7,RUBBER)
    socket((b,v,w),-X)


def hinge(name,label):
    asm=name+' door'
    p,holes=leaf_sites(name,label)
    x,y,z=p
    _,b,_,_,_=data(name)
    plane,studset,nuts=studs(name,label)
    with part(f'{asm} hinge, {label}',asm,'estimated',45,out=(0,1,0)):
        yseat(plane,studset,0,4.6,PAINT)
        for u,v in studset:
            q=(u,plane,v)
            if nuts:
                pin(q,Y,-13,.4,3.85)
                bolt((u,plane-4.35,v),8,'y',-1,G,STEEL,'nut',True)
            else:
                pin(q,Y,-11.5,4.9,3.87)
                bolt((u,plane+4.6,v),8,'y',1,G,PAINT,'bolt',True)
        # Fixed center knuckle carries the pin. Both outer knuckles turn
        # with the front face of the door.
        v=sum(u for u,w in studset)/2
        bar('fixed leaf',(v,plane+3,z),p,13,21,PAINT)
        wheel('barrel',p,Z,-13.3,13.3,4.1,7.6,PAINT,24)
        pin(p,Z,-23.5,23.5,3.9)
        for s in (-1,1):
            wheel('rivet head',p,s*Z,21.2,23.8,3.45,6.3,BRASS)
            wheel('bush lip',p,s*Z,13.3,13.7,4.3,7.9,BRASS)
    with part(f'{asm} hinge leaf, {label}',asm,'estimated',45,out=(-1,0,0)):
        a=y-24
        hole=[circle(k,l,4.55) for k,l in holes]
        plate('mount',radiused(a-12,a+12,z-36,z+36,9),hole,b-4.5,4.3,PAINT)
        for u,v in holes:
            pin((b,u,v),X,-5,9.5,3.8)
            bolt((b-4.5,u,v),8,'x',-1,G,PAINT,'bolt',True)
        for s in (-1,1):
            wheel('ear',p,s*Z,13.9,20.8,4.15,7.5,PAINT,22)
            bar('leaf web',(x+6,y-2.7,z+17.3*s),(b-3,y-16,z+11*s),10,5.6,PAINT)

def check(name):
    asm=name+' door'
    _,b,a,_,_=data(name)
    x,y,z=a
    base=asm+' check'
    L=b-x
    # The stop block lies just beyond the guide when fully open.
    px,py,_=data(name)[0]
    v=math.radians(66)
    s,c=math.sin(v),math.cos(v)
    d=7+math.hypot(px+c*(b-px)-s*(y-py)-x,py+s*(b-px)+c*(y-py)-y)
    with part(base+' bracket',asm,'estimated',52,out=(1,0,0),move=base+' cover'):
        plate('anchor',radiused(y-11,y+11,z-15,z+15,4),[circle(y,z,4.65)],x-22.8,4.6,DARK)
        pin(a,X,-32,-18,3.85)
        bolt((x-18.2,y,z),8,'x',1,G,STEEL,'bolt',True)
        for side in (-1,1):
            box('clevis',(x-21,y-9,z+8*side-1.5),(x+2,y+9,z+8*side+1.5),DARK,G,1,True)
        pin(a,Z,-11.4,11.4,3.87)
        for side in (-1,1):
            wheel('flared end',a,side*Z,9.5,11.7,3,5.8,STEEL)
    with part(base+' cover',asm,'estimated',52,out=(1,0,0)):
        # U-shaped, open around the arm and the lower contact face.
        for side in (-1,1):
            box('shield',(x-22.65,y-13,z+side*16.8-1.4),(x+4,y+13,z+side*16.8+1.4),BLACK,G,1.2,True)
            box('edge',(x-22.65,y+side*12.6-1,z-15.7),(x-5,y+side*12.6+1,z+15.7),BLACK,G,.9,True)
            box('catch',(x-17.7,y+side*11.45-1.5,z-3.4),(x-14.3,y+side*11.45+1.5,z+3.4),BLACK,G,.8,True)
    with part(base,asm,'estimated',52,out=(0,-1,0),
              move=base+' bracket; '+base+' guide',
              strut=[a,(b,y,z)]):
        wheel('eye',a,Z,-5.3,5.3,4.15,9.1,BLACK)
        # Radiused detents and a cushioned positive stop.
        dims=[(7,6.6),(13,6.1),(26,5.6),(.7*L,6.7),(L,7.0),
              (.55*(d-L)+L-4,6.4),(.55*(d-L)+L,4.9),
              (.55*(d-L)+L+4,5.9),(d-9,7),(d-2,5.2),
              (d+4,5.1),(d+18,6.4),(d+25,6)]
        loft('arm',[[(x+t,y+q*r,z+h) for q,h in
              ((-1,-2.7),(-.75,-3.8),(.75,-3.8),(1,-2.7),
               (1,2.7),(.75,3.8),(-.75,3.8),(-1,2.7))]
              for t,r in sorted(dims)],BLACK,G,mirror=True)
        box('stop',(x+d+24,y-10,z-10),(x+d+32,y+10,z+10),RUBBER,G,2.6,True)
        box('backing',(x+d+31.8,y-11,z-9),(x+d+34.4,y+11,z+9),STEEL,G,1.1,True)
        pin(a,X,d+33,d+38,3.75)
    with part(base+' guide',asm,'estimated',52,out=(0,-1,0),
              move=asm+' service hole cover'):
        edge=radiused(y-20,y+20,z-34,z+34,6)
        holes=[radiused(y-15,y+15,z-6,z+6,3)]
        plate('flange',edge,holes,b+2.25,2.35,STEEL)
        for side in (-1,1):
            v=z+side*24
            pin((b,y,v),X,-10.5,3,2.93)
            bolt((b-.15,y,v),6,'x',-1,G,STEEL,'nut',True)
            box('guide housing',(b+4.5,y-17,v-10),(b+21.5,y+17,v+10),STEEL,G,3.0,True)
            box('block',(b+3.8,y-17.5,z+side*10-5),(b+19.5,y+17.5,z+side*10+5),BLACK,G,1,True)
        for side in (-1,1):
            box('retainer',(b+4.6,y+side*18.75-1,z-19),(b+20,y+side*18.75+1,z+19),STEEL,G,.85,True)

def boot(name):
    asm=name+' door'
    _,b,_,p,_=data(name)
    x,y,z=p
    x+=13
    p=(x,y,z)
    a=(b-13,y,z)
    with part(asm+' wire sleeve','Wiring','estimated',52,
              out=(1,0,0),strut=[p,a]):
        length=a[0]-x
        lo,hi=6,length-6
        profile=[(0,8.18),(.55,9.4),(3,9.4),(5,10)]
        for u,v in zip(np.linspace(lo,hi,13),np.linspace(lo,hi,13)[1:]):
            profile.extend([(u,10.1),(u+.29*(v-u),13.1),(u+.6*(v-u),13.1)])
        profile.extend([(hi,10.1),(length-3,9.4),(length-.55,9.4),(length,8.18)])
        turn('bellows',p,X,profile,RUBBER,14,True)

def hardware(name):
    hinge(name,'upper')
    hinge(name,'lower')
    check(name)
    boot(name)


# The front pillar is ahead of the door glass. Measured from sections
# through the modeled windshield and door opening. Columns give height,
# front return, rear return and nominal glass-side lateral position.
PILLAR=np.asarray([
    (1203,648,703,782),(1225,665,720,781),(1250,684,746,780),
    (1300,735,801,769),(1350,792,854,757),(1400,850,905,745),
    (1450,907,962,732),(1500,966,1022,720),(1550,1024,1083,708),
    (1600,1084,1148,696),(1630,1119,1186,688),(1660,1153,1227,681),
    (1680,1176,1245,676)],float)

def column(z):
    a,b,v=[float(np.interp(z,PILLAR[:,0],row)) for row in PILLAR.T[1:]]
    u=smooth(1480,1580,z)
    return a+11*u,b,v-5*u

def front_trim(material):
    with part('Front pillar garnish','Trim','estimated',35,out=(0,-1,0),move='Pillar assist grip'):
        skin=[(0,-6),(.05,-24),(.16,-40),(.33,-51),(.57,-56),
              (.78,-52),(.93,-43),(1,-25)]
        track=skin+[(u,v+3.2) for u,v in skin[::-1]]
        sections=[]
        for h in np.linspace(1203,1680,51):
            a,b,y=column(h)
            sections.append([(a+u*(b-a),y+v,h) for u,v in track])
        loft('garnish',sections,material,G,mirror=True,sharp=48)
        for u,v in (skin[0],skin[-1]):
            ribbon=[]
            for h in np.linspace(1203,1680,32):
                a,b,y=column(h)
                ribbon.append((a+(b-a)*u,y+v+1.5,h))
            tube('edge',ribbon,1.68,material,G,8,True,transport=True)

def front_grip(material):
    # RM0010U ATU001X step 31. Two screws under the two plugs.
    with part('Pillar assist grip','Trim','estimated',40,out=(0,-1,0)):
        feet=[]
        for h in (1397,1510):
            a,b,y=column(h)
            p=np.array((a+.57*(b-a),y-58.8,h))
            feet.append(p)
            turn('pad',p,-Y,[(0,.1),(0,14),(2,16),(7,16),(13,14),(15,11),
                    (15,8),(4,8),(4,.1)],material,24,True)
            turn('screw',p,-Y,[(4,.1),(4,6.5),(5,6.5),(8,5),(8,.1)],STEEL,16,True)
            turn('plug',p,-Y,[(12,.1),(12,7.5),(15,7.5),(15.8,6),(15.8,.1)],material,20,True)
        a,b=feet
        line=[a+(b-a)*u-Y*d+X*r for u,d,r in
             ((.05,8,1),(.095,23,2),(.172,44,4),(.258,51,6),(.50,52,7),
              (.742,51,6),(.828,44,4),(.905,23,2),(.95,8,1))]
        tube('grip',line,[11.5,12.4,12.3,11.5,11,11.5,12.3,12.4,11.5],
             material,G,20,True,transport=True)

def striker(name):
    # Centers of the fixed attachment faces. On the rear door, keep the
    # latch and the child lock above the rise of the wheel arch.
    return (2640,885,945) if name=='Rear' else (1710.4,845,905)

def latch_mount():
    x,y,z=striker('Rear')
    yz=[(y+u,z+v) for u,v in ((-35,-31),(-25,-40),(6,-36),(10,-25),
        (10,4),(3,22),(-4,36),(-22,40),(-35,31))]
    plate('striker land',outline(yz,5),
          [circle(y-10,z+h,4.7,16) for h in (-24,24)],x+4.2,2.5,PAINT)
    for h in (-24,24):
        wheel('thread',(x,y-10,z+h),X,6.6,18,4.25,8.5)
    for h in (-34,34):
        box('return',(x+6,y-27,z+h-1),(x+49,y-5,z+h+1),PAINT,G,.85,True)
    box('flange',(x+6,y-30,z-32),(x+36,y-28,z+32),PAINT,G,.85,True)

def trim_return(objects,name):
    # Passenger-side end plate of the instrument panel beam.
    if name!='Front':return
    for ob in objects:
        t=ob.data
        for v in t.vertices:
            y,x,z=v.co*1000
            if y>0 or x>917 or z<1028:continue
            r=smooth(754,797,x)*(1-smooth(853,917,x))
            r*=smooth(1028,1062,z)*(1-smooth(1127,1150,z))
            v.co.x-=r*.017
        t.update()

def arch(objects):
    """Roll the rear door hem around the sill and the quarter-window corner."""
    for ob in objects:
        t=ob.data
        for v in t.vertices:
            y,x,z=v.co*1000
            if x<2280:continue
            sill=smooth(2280,2342,x)*(1-smooth(2400,2445,x))
            sill*=(1-smooth(555,652,z))*(1-smooth(921,945,abs(y)))
            roof=smooth(2515,2565,x)*smooth(1490,1633,z)*(1-smooth(693,731,abs(y)))
            v.co.y-=.014*sill+.012*roof
        t.update()
