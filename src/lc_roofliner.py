"""Roof trim on the US 2006 Land Cruiser. RM000001CM3000X.

The headliner wraps over the weatherstrips and upright trims. Openings
and bends are estimated from the outer roof and adjoining modeled parts.
The contour is not a panel pattern or a side-curtain installation guide.
"""
import numpy as np
from lc_lib import part,loft,mesh,triangulate,resample
from lc_mat import DARK
from lc_roofrack import level,xy_to_uv,ROOFF,rect,smooth
from lc_rear_duct import roof_height

G='Cabin'
def side_shape():
    # x, edge of main cloth, inside foot of weatherstrip or garnish, height
    # Adjacent tabs and clips are on the garnish side of the return.
    table=np.array([
        [1206,604,616.65,1679],[1216,604,617.2,1665],[1224,604,618.5,1655],[1245,605,613,1624],
        [1265,606,612,1616],[1309,610,617,1621],[1358,612,620,1632],
        [1403,615,620,1644],[1448,617,619,1652],[1496,617,619,1656],
        [1546,617,619,1659],[1596,617,619,1661],[1646,617,619,1662],
        [1696,617,619,1664],[1745,617,619,1665],[1774,617,619,1667],
        [1819,620,618,1669],[1860,621,618,1671],[1880,622,618,1672],
        [1942,622,617,1674],[2008,622,617,1675],[2079,622,617,1676],
        [2156,617,616,1676],[2238,617,616,1677],[2324,617,615,1677],
        [2411,617,615,1677],[2499,617,616,1674],[2551,617,616,1672],
        [2569,617,623,1678],[2598,617,662,1679],[2650,617,662,1678],
        [2740,615,662,1677],[2870,612,661,1674],[2990,610,659,1671],
        [3110,609,657,1668],[3197,608,655,1666],[3218,608,652,1675],
        [3245,606,622,1722.8],[3273,602,618,1722.8],[3300,592,610,1722.8],
        [3321,586,580,1722.8],[3351,573,560,1722.8],[3388,561,547,1722.8],
        [3420,551,546,1722.8]],float)
    x=np.unique(np.r_[np.arange(1206,3420,14),table[:,0],
                       1210,1733,1784,1796,1843,1858,1918,1936,1952])
    y,b,z=[np.interp(x,table[:,0],q) for q in table.T[1:]]
    roof=level(x,y)-roof_height(x,y)
    panel=smooth(1705,1732,x)*(1-smooth(1858,1874,x))
    pad=smooth(1865,1918,x)*(1-smooth(1954,2010,x))
    quarter=smooth(2555,2610,x)*(1-smooth(3170,3240,x))
    end=smooth(3203,3240,x)
    low=np.minimum(b-6.5,b-9-22*panel-20*pad+3*(quarter+end))
    low+=3*smooth(3342,3395,x)
    stop=z+6-panel*3-pad*1.6
    stop=stop*(1-panel)+1683.65*panel
    stop=stop*(1-pad)+1678.43*pad
    stop=stop*(1-end)+z*end
    shape=[]
    for xi,yi,hi,bi,zi,t,l,m,p,a in zip(x,y,roof,b,z,low,stop,panel,pad,end):
        # Carry the soft rolled edge from the rail into the seal.
        height=hi-l
        middle=(1-a)*(t+3)+a*(bi-1)
        r=[(yi,hi),(yi+3.4,hi-.055*height),(yi+4.9,hi-.14*height),
           (yi+2.9,hi-.25*height),(yi-3,hi-.38*height),
           (middle*.68+yi*.32,hi-.62*height),(middle-1.2,hi-.84*height),
           (t,hi-.93*height),(t-.85,l+1.45),(t,l),(t+4,l-.12),
           (bi-2,l+.2),(bi,l)]
        r[-3]=(min(t+4,bi-2.9),l-.12)
        r[-2]=(min(bi-1.5,max(t+4.25,bi-5.2)),zi+1.65+max(m,p)*(l-zi-1.65))
        turn=smooth(1752,1774,xi)*(1-smooth(1835,1852,xi))
        r[-1]=(bi,zi+.05+turn*(l-zi))
        shape.append([(xi,v,h) for v,h in r])
    return np.asarray(shape)

def edges(cloth):
    shape=side_shape()
    x,y=shape[:,0,:2].T
    for sign in (-1,1):
        loft('headliner return',np.asarray(shape)*[1,sign,1],cloth,G,
             closed=False,caps=False,sharp=58)
    boundary=np.c_[x,y]
    # Curved front header to the windshield, rear edge under the tail trim.
    a=xy_to_uv(boundary[:1])[0,1]
    v=np.linspace(a-4,ROOFF.V-a+4,103)
    u=20-13.5*smooth(478,560,abs(v-ROOFF.V*.5))
    front=ROOFF(np.c_[u,v])[:,:2]
    rear=np.c_[np.full(49,3420.),np.linspace(-y[-1],y[-1],49)]
    return np.vstack([boundary[::-1],front,boundary*[1,-1],rear[1:-1]])


def lining_z(p):
    x,y=p.T
    # Leave room for BR1 above the visor corner in the front header.
    rise=smooth(1243,1273,x)*(1-smooth(1303,1334,x))
    flank=smooth(159,201,y)*(1-smooth(227,267,y))
    return level(x,y)-roof_height(x,y)-4.45*rise*flank

def fixtures(cloth):
    # Rolled returns at the lamp and switch openings. The two near
    # the outside mirrors carry wires to the vanity lights.
    loops=[]
    def seat(a,b,z):
        low=np.minimum(lining_z(b)-.38,z)
        loops.append(a)
        loft('turnunder',[np.c_[a,lining_z(a)],np.c_[b,low]],cloth,G,caps=False)
    for x,y,w,d,r,e in [(3120,0,52,56,7,-6),(2380,0,52,99,7,-6),
                         (2680,0,24,24,1,-5)]:
        a=resample(rect(x,y,w+2.3,d+2.3,r+2,10),5)
        b=a.copy()
        b[:,0]=x+(a[:,0]-x)*(w+.44)/(w+2.3)
        b[:,1]=y+(a[:,1]-y)*(d+.44)/(d+2.3)
        seat(a,b,float(level(x,y))-44+e)
    # R8 has a narrow inner case. The springs catch the flat lip,
    # with the harness and two lamp sockets on the roof side.
    outer=resample(rect(2325,425,35,51,10,10),4)
    ledge=(outer-[2325,425])*[30.5/35,46/51]+[2325,425]
    inner=(outer-[2325,425])*[28.84/35,43.4/51]+[2325,425]
    loops.append(outer)
    heights=lambda xy,z:np.c_[xy,np.full(len(xy),z)]
    loft('rear control recess',[np.c_[outer,lining_z(outer)],heights(ledge,1786.72),
        heights(inner,1786.06),heights(inner,1789.7)],cloth,G,caps=False)
    for sign in (1,-1):
        y=193*sign
        a=resample(rect(1232.5,y,13,11,3.4,7),2.4)
        b=(a-[1232.5,y])*.92+[1232.5,y]
        seat(a,b,float(level(1232,y))-53)
        loops.append(rect(1224,544*sign,8.5,6.3,4.3,6))
        for x,u in [(1207,573),(1295,585)]:
            v=u*sign
            a=np.linspace(0,2*np.pi,36,endpoint=False)
            q=np.c_[np.cos(a),np.sin(a)]
            seat(q*18.55+[x,v],q*17.38+[x,v],float(level(x,v))-49)
    # The front console is wider at the rear. Follow its taper all the
    # way around to the hinge side of the sunglasses holder.
    path=np.array([(1176,86),(1192,94),(1298,105),(1324,97)])
    a=resample(np.vstack([path,path[::-1]*[1,-1]]),5)
    b=a.copy()
    b[:,0]=np.clip(b[:,0],1177.3,1322.7)
    b[:,1]=np.clip(b[:,1],-103.9,103.9)
    seat(a,b,float(level(1240,0))-44-23+(b[:,0]-1180)*.19)
    return loops

def headliner(pill,cloth):
    edge=edges(cloth)
    moon=rect(1567.5,0,220,419,49,12)
    loops=[edge,moon,
           rect(2884,0,165,565,21,9),
           rect(1994,580,74.9,31.8,4),rect(1994,-580,74.9,31.8,4)]
    loops=[resample(q,12) if i>0 else q for i,q in enumerate(loops)]
    loops+=fixtures(cloth)
    uv,f=triangulate([xy_to_uv(q) for q in loops],23)
    p=ROOFF(uv)
    p[:,2]=lining_z(p[:,:2])
    mesh('hl',p,[a[::-1] for a in f],cloth,G,50)
    # Three set clips behind the transverse rear trim, released
    # before the right rear cooler duct (RM000001CM4000X step 40).
    # See RM0000018PT000X step 9(a). Locations are estimates.
    from lc_lib import lathe_v
    for u,v in ((3401,-307),(3401,0),(3401,307)):
        h=float(level(u,v)-roof_height(u,v))
        lathe_v('clip',(u,v,h),[(.1,-3.6),(6.7,-3.6),(8,-2.7),(8,-1),
                (4,-1),(4,5.5),(2,8),(.1,8)],pill,G,14)
    # Rolled binding around the moonroof aperture.
    layers=[]
    for w,h,e in [(220.6,419.6,.45),(219.7,418.7,1.2),
                  (218,417,1),(216,415,-.45),(215,414,-3),
                  (215,414,-8),(216,415,-10.5),(220,419,-13)]:
        q=resample(rect(1567.5,0,220,419,49,12),9)
        q[:,0]=(q[:,0]-1567.5)*w/220+1567.5
        q[:,1]*=h/419
        layers.append(np.c_[q,level(*q.T)-roof_height(*q.T)-e])
    loft('binding',layers,pill,G,caps=False,sharp=52)


def shade(pill,cloth):
    import lc_roofslider
    lc_roofslider.shade(pill,cloth)

def grip(x,z,pill):
    from lc_lib import pipe,tube
    # The side supports follow the headliner roll. A raised pull with a
    # covered mount at either end is visible above both side doors.
    side=side_shape()
    xx=side[:,0,0]
    def inner(c,h):
        a=np.searchsorted(xx,c)
        t=(c-xx[a-1])/(xx[a]-xx[a-1])
        p=side[a-1]*(1-t)+side[a]*t
        return np.interp(h,p[::-1,2],p[::-1,1])
    r=z-3
    ends=[]
    for sign in (-1,1):
        u=x+90*sign
        edge=resample(rect(u,r,19.1,15,6.4,7),3.5)
        y0=np.array([inner(a,b) for a,b in edge])
        anchor=y0.min()
        ends.append(anchor)
        if x>2800:y0-=1.4
        arcs=[]
        for k,f in ((y0-.75,1),(y0-2.8,1),(anchor-11,.94),(anchor-14,.85),(anchor-15,.8)):
            a=u+(edge[:,0]-u)*f
            v=r+(edge[:,1]-r)*f
            arcs.append(np.c_[a,np.broadcast_to(k,len(a)),v])
        loft('mount',arcs,pill,G,mirror=True,caps=False,sharp=48)
        mesh('mount face',arcs[-1],[tuple(reversed(range(len(edge))))],pill,G,mirror=True)
        # The cover is removable from the passenger compartment.
        plug=rect(u+sign*10,r-.5,6.25,9,3,5)
        e=plug[:,0]
        v=plug[:,1]
        q=np.full(len(plug),anchor)
        loft('plug',[np.c_[e,q+off,v] for off in (-12.5,-15.4)],pill,G,mirror=True)
        tube('hinge',[(u-5*sign,anchor-12,r-4),(u-5*sign,anchor-12,r+4)],
             7.9,pill,G,14,True)
    a,b=ends
    # Sweep a rounded flattened handle between the angled end pads.
    p=[(x-85,a-11,r),(x-83,a-22,r-5),(x-74,a-36,r-11),
       (x-58,a-44,r-15),(x-30,a-46,r-16),
       (x+30,b-46,r-16),(x+58,b-44,r-15),(x+74,b-36,r-11),
       (x+83,b-22,r-5),(x+85,b-11,r)]
    pipe('handle',p,9.6,pill,G,16,True,6)
def visors(pill,cloth):
    # OM60B63U p.107 and RM000001CM3000X, last plate. Two overlapping
    # blades per side. The vanity face on the main visor faces the roof
    # when stowed. The smaller blade stays in front when the main one
    # swings against the side glass. Pivot axes lie on the blade plane.
    from lc_lib import pipe,box,tube,lathe_v,fillet
    from lc_mat import BLACK,mat
    ink=mat('Visor label ink',(63,61,58),.05,.51)
    sticker=mat('Visor label',(223,222,210),0,.71)
    stripe=mat('Visor label band',(230,186,58),.01,.55)
    def plane(x,y,h=0):
        return 1734.9+.271*(x-1232)-.054*(y-193)+h
    def local(x,y,offset=0):
        return (x,y,plane(x,y,offset))
    def surface(name,points,d0,d1,m,roll=1.4):
        p=np.asarray(points)
        a=(p.min(0)+p.max(0))*.5
        margin=np.ptp(p,axis=0)*.5
        loops=[]
        r=min(roll,.45*(d1-d0))
        for off,k in ((d0,r),(d0+r*.43,r*.27),(d0+r,0),
                      (d1-r,0),(d1-r*.43,r*.27),(d1,r)):
            q=a+(p-a)*(1-k/margin)
            loops.append(np.c_[q,plane(*q.T,off)])
        loft(name,loops,m,G,mirror=True,sharp=47)
    def pad(name,x,y,w,r,t,a,b,m):
        surface(name,rect(x,y,w,r,t,6),a,b,m)
    def base(second):
        x,y=(1295,585) if second else (1207,573)
        h=float(level(x,y))-44
        lathe_v('mount',(x,y,h),[(.1,-9),(13,-9),(16,-7),(17,-2),
                (16.85,2),(.1,2)],pill,G,28,True)
        for s in (1,-1):
            p=(x+6,y+s*8,h)
            lathe_v('screw',p,[(.1,-10.2),(3.75,-10.2),(4.25,-9.5),
                    (4.25,-7.55),(2.12,-7.55),(2.12,5),(.12,6)],DARK,G,14,True)
        if not second:
            lathe_v('cap',(x,y,h),[(.1,-12.1),(10,-12.1),(13,-11.5),
                    (14.35,-9.2),(14.35,-8),(12.9,-8),
                    (12.9,-10.72),(.1,-10.72)],cloth,G,24,True)
        return x,y,h
    with part('Double visor','Roof trim','estimated',30,'2 screws',
              out=(0,0,-1),move='Sun visor'):
        surface('second blade',rect(1285,362,64,153,12,10),-16,-8.2,cloth,3.7)
        x,y,h=base(True)
        pipe('stem',[(x-5,y,h-5),(x-10,y,h-15),
                     (1270,566,1709),local(1247,541,-12),
                     local(1238,519,-12),local(1238,497,-12)],4.6,pill,G,14,True,6)
    with part('Sun visor','Roof trim','estimated',30,'Cap, two screws and plug',
              out=(0,0,-1)):
        outline=np.array([(1217,164),(1217,176),(1245,176),(1245,211),
                      (1217,211),(1217,475),(1241,475),(1241,516),
                      (1256,527),(1339,527),(1355,512),(1355,179),
                      (1341,164)],float)
        surface('main blade',fillet(outline,5.4,6),-34,-21.1,cloth,4.9)
        # Closed lid and recess above the mirror; the visible face below
        # has the warning label, represented without safety text.
        pad('vanity trim',1286,348,43,101,7,-21.4,-18.8,pill)
        pad('mirror cover',1286,348,39.4,96,5,-19,-17.6,cloth)
        pad('lift lip',1322,348,3,23,1.5,-17.8,-17.1,DARK)
        pad('label',1290,336,26,74,3,-34.4,-33.8,sticker)
        pad('band',1269,336,4,72,1,-34.75,-34.3,stripe)
        for j in range(6):
            pad('print',1278+j*5.7,346,.58,49-j%3*5,.4,-34.7,-34.2,ink)
        angle=np.linspace(0,2*np.pi,25,endpoint=False)
        icon=[]
        for r in (10.8,12.8):
            a=1293+r*np.cos(angle);b=279+r*np.sin(angle)
            icon.append(np.c_[a,b,plane(a,b,-34.64)])
        loft('pictogram',icon,ink,G,caps=False,mirror=True)
        x,y,h=base(False)
        # Feed to the vanity switch through the fixed base and outboard
        # stem. The vehicle harness terminates at this plug.
        box('plug',(1209.5,541,1688),(1222.5,555,1693.55),BLACK,G,1.2,True)
        outline=rect(1216,548,6.5,7,1.9,6)
        seat=rect(1216,548,4.65,5.15,1.5,6)
        loft('socket',[np.c_[a,np.full(len(a),z)] for a,z in
              [(outline,1692.6),(outline,1697.2),(seat,1697.2),(seat,1692.7)]],
              BLACK,G,caps=False,mirror=True)
        pipe('lead',[(1216,548,1690),(1216,556,1686),
             (1209,569,1685),(1207,573,1688)],2.2,BLACK,G,10,True,5)
        pipe('shaft',[(x-5,y,h-4),(x-6,y,h-14),(1207,564,1678),
                  (1224,548,1683),local(1232,533,-27),
                  local(1232,507,-27),local(1232,457,-27)],5.3,pill,G,14,True,6)
        tube('pivot',[local(1232,170,-27),local(1232,219,-27)],3.85,pill,G,18,True)
    with part('Visor holder','Roof trim','estimated',30,'1 screw',
              out=(0,0,-1),move='Sun visor'):
        x,y=1232,193
        z=plane(x,y,-27)
        # C-shaped snap around the exposed inner pivot. Leave the
        # opening below the pin at the deployment side.
        shape=[(-10,28),(10,28),(10,16),(7,13),(7,1),(6,-2),(4,-4),
               (2.8,-4),(2.8,-3.5),(4.5,-1.7),(4.5,1.2),(3,3.9),
               (0,4.6),(-3,3.9),(-4.5,1.5),(-4.6,-1.5),(-6,-1.5),
               (-7,3),(-7,14),(-10,17)]
        loft('holder',[[(x+a,y+v,z+b-.054*v) for a,b in shape]
              for v in (-8,8)],pill,G,mirror=True,sharp=42)
        lathe_v('screw',(x,y,z),[(.1,14),(4,14),(4,16),(2,16),
                (2,32),(.1,33)],DARK,G,14,True)

def rear_header(pill):
    from lc_lib import box
    with part('Roof headlining rear trim','Roof trim','estimated',35,
              'Five trim retainers',out=(0,0,-1)):
        # RM000001CM4000X step 1. Five retainers on the removable
        # piece, separate from the three lining clips hidden behind it.
        profile=np.array([(3360,-1.9),(3362,-.8),(3367,-.9),
                          (3377,-3.4),(3398,-8.1),(3415,-11.2),
                          (3430,-14),(3436,-16),(3440,-20.7),
                          (3438.55,-21.9),(3434,-17.8),(3430,-15.9),
                          (3415,-13.0),(3398,-10.2),(3377,-5.5),
                          (3367,-3.35),(3361,-3.1)])
        y,x=np.meshgrid(np.linspace(-540,540,39),profile[:,0],indexing='ij')
        z=level(x,y)-roof_height(x,y)+profile[:,1]
        loft('rear header',np.stack([x,y,z],axis=2),pill,G,sharp=43)
        for y in (-428,-173,0,173,428):
            z=float(level(3428,y)-roof_height(3428,y))
            box('claw seat',(3423,y-10,z-14.7),(3436,y+10,z-9),pill,G,1.2)
            lathe_profile=np.array([(-10.5,3),(-8,3),(-7,4.7),(-6,4.7),
                                    (3,4.2),(4.4,5),(8,2.5)])
            a=np.linspace(0,2*np.pi,12,endpoint=False)
            loft('clip',[[[3429+r*np.cos(t),y+r*np.sin(t),z+h] for t in a]
                         for h,r in lathe_profile],DARK,G)
