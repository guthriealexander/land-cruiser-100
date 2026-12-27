"""Roof cooling ducts, US 2006 with rear A/C.

Toyota figure 875650A shows the three overhead pieces. The No.1 duct runs behind the right rear garnish (RM0000018PS000X,
RM0000018PT000X step 9). No.2 and the two branches take air to the
five registers shown by RM000001CM3000X. The contours, clip
locations and junction geometry are estimates, not measured duct sizes.
"""
import numpy as np
from lc_lib import part,loft,box,lathe_v,mesh
from lc_mat import BLACK,mat,RUBBER
from lc_roofrack import level

A='Air conditioning'
M=mat('Rear cooler duct',(48,50,53),.03,.62)
X,Y,Z=np.eye(3)
P=lambda *v:np.array(v,float)

def rounded(w,t,r):
    r=min(w-.8,t-.8,r)
    a=np.tile(np.linspace(0,np.pi/2,5),4)+np.repeat(np.arange(4)*np.pi/2,5)
    return (np.c_[np.cos(a),np.sin(a)]*r+
            np.repeat([[w-r,t-r],[-w+r,t-r],[-w+r,-t+r],[w-r,-t+r]],5,axis=0))

def section(origin,width,depth,w,t,r=6,skin=1.6):
    def surface(k):
        uv=rounded(w-k,t-k,r-k)
        return origin+uv[:,:1]*width+uv[:,1:]*depth
    return np.stack([surface(0),surface(skin)])

def conduit(label,stations,material=M,mirror=False):
    a=np.array(stations)
    rings=np.concatenate((a[:,0],a[::-1,1],a[:1,0]))
    loft(label,rings,material,A,mirror=mirror,caps=False,sharp=48)

def collar(label,station,d,r,mirror=False):
    # Foam lip between two slip joints. Inner and outer loops
    # follow the same profile as the end of the duct.
    p,q=station
    u=p-q
    a=np.array([p+u*r,p-.5*u])
    conduit(label,[a+d*k for k in (0,1)],RUBBER,mirror)

def follow(stations):
    # Curved faces conform to the recess above the headlining.
    s=np.asarray(stations)
    x,y=s[...,0],s[...,1]
    s[...,2]+=level(x,y)
    return s

def upright():
    with part('Rear cooler air duct',A,'estimated',65,'5 clips',
              out=(0,1,-.1),move='Quarter trim panel, upper R; Quarter trim panel R'):
        # Vertical slip outlet to the back of the right rear pillar.
        path=[]
        for x,y,z,w,t,angle in [
            (3595,-781,1166,41.5,44.5,0),(3595,-781,1172,41.5,44.5,0),
            (3591,-781,1187,40.2,42,3),(3576,-786,1209,39,33,6),
            (3536,-796,1252,36,22,12),(3501,-785,1308,35,19,17),(3481,-764,1400,35,19,17),
            (3476,-729,1520,35,18,17),(3467,-709,1590,35,18,21),
            (3448,-678,1650,34,17.5,29),(3416,-650,1697,33,16.6,32),
            (3382,-631,1729,34,15,44),(3363,-617,1746,35,12,61),
            (3355,-604,1755,37,10,74),(3353,-592,1759,38,8.4,79),
            (3351,-564,1760.68,38,6.9,86),(3350,-547,1761.55,38,6.22,87)]:
            a=np.deg2rad(angle)
            path.append(section(P(x,y,z),X,Y*np.cos(a)-Z*np.sin(a),w,t))
        conduit('pillar duct',path)
        collar('foam',path[1],-Z*1.62,.9)
        collar('joint',path[-1],-Y*6,.33)
        # A face clip is fitted from under the upper return. Four more
        # retain the upright on the pillar. Positions follow the RM plate.
        for x,y,z,s in ((3502,-794,1252,-1),(3572,-794,1252,1),
                         (3431,-708,1585,-1),(3491,-712,1624,1)):
            q=P(x+s*9,y+13,z)
            box('tab',q-[11,9,12],q+[11,8,12],M,A,2)
            loft('clip',[[(q[0]+r*np.cos(a),q[1]+h,q[2]+r*np.sin(a))
                          for a in np.linspace(0,2*np.pi,14,endpoint=False)]
                         for h,r in [(-15,2.1),(-11,4.4),(8,4.4),(8,8.5),
                                     (9.4,8.5),(11.1,7.6),(11.1,3.5),(12.2,3.1)]],
                 BLACK,A,sharp=38)
        q=P(3400,-582,1760)
        box('tab',q-[14,11,2],q+[10,11,2],M,A,2)
        lathe_v('clip',q,[(.1,-6),(4,-6),(4,-4),(8,-4),(8,-2),(4,-2),
                         (4,5),(2,8),(.1,8)],BLACK,A,14)


def inlet():
    # No.2 turns forward inside the roof, alongside the rear lamp loom.
    # A shallow bend stays inboard of the carrier's paired rear fixings.
    stations=[]
    for a in np.linspace(0,np.pi/2,12):
        f=a*2/np.pi
        q=P(3296+54*np.cos(a),-546.4+54*np.sin(a),1761.55+5.7*np.sin(a))
        w=P(np.cos(a),np.sin(a),.093*np.sin(a))
        t=Y*(1-f)*.045-Z
        stations.append(section(q,w,t,38-3*f,6.2+.7*f))
    for x,y,z,w,t in [
        (3268,-493,1769,35,7.3),(3232,-498,1769.5,35,6.35),
        (3195,-512,1769.6,35,6.2),(3160,-527,1769.4,35,6.25),
        (3132,-535,1771.5,35,6.55),(3100,-533,1774.45,36,8.25),
        (3060,-522,1778,38,9.5),(3034,-506,1781.4,40,10.4),
        (3009,-493,1783.2,42,11.4)]:
        stations.append(section(P(x,y,z),Y+Z*.092,-Z,w,t))
    conduit('supply',stations)
    collar('joint',stations[0],P(0,5,.35),.49)


def roof_height(x,y):
    return 44-10*(np.abs(y)/690)**4

def step(x,y):
    return 1.26+(np.interp(x,[2709,2716,2729,2748,2780,2824,2874,2890,
                        2983,3017,3033,3048,3059],
                     [1.25,2,8,23,43,54,55.3,52,
                      17.6,7,3.55,1.75,1.25])-1.25) * (
                      1-.975*np.clip((np.abs(y)-489)/89,0,1)**1.7)

def slot(w,h,r):
    return rounded(w,h,r)

def plate(template,holes,place,mat,name,mirror=False,spacing=15):
    from lc_lib import triangulate,resample
    contours=[resample(t,spacing*.7) for t in [template,*holes]]
    p,f=triangulate(contours,spacing)
    mesh(name,place(*p.T),[q[::-1] for q in f],mat,A,55,mirror)

def grille(x,y,b,d,pill,cloth,side):
    # Local u runs along the long axis of the register. Tilt the rear
    # faces toward the third row per OM60B63U p.200 and cargo-area photos.
    h=float(level(x,y))-roof_height(x,y)
    if not side:h-=step(x,y)
    # The molded edge follows the roof roll at the outboard registers.
    def to_world(u,v,z):
        a,b=(x+u,y+v) if side else (x+v,y+u)
        z=h+z+(.34*v if not side else -.136*v+.02*u)-(.00025*v*v if side else .00012*u*u)
        return np.stack(np.broadcast_arrays(a,b,z),axis=-1)
    def profile(label,layers,m):
        rings=[]
        for w,t,r,z in layers:
            a=slot(w,t,r)
            rings.append(to_world(*a.T,z))
        loft(label,rings+[rings[0]],m,A,caps=False,mirror=side,sharp=44)
    def prism(label,u0,v0,u1,v1,z0,z1,m):
        a=np.array([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
        loft(label,[to_world(*a.T,z) for z in (z0,z1)],m,A,mirror=side)
    # A rolled surround, dark recess, adjustable vanes and thumb tab.
    profile('garnish',[(b,d,7,-2.7),(b,d,7,-5),(b-1,d-1,6,-7.45),
              (b-3,d-3,5,-8.15),(b-12,d-8,4,-8.15),
              (b-13,d-9,4,-7.4),(b-13,d-9,4,-2.6)],pill)
    u,v=b-13,d-9
    profile('air port',[(u+1,v+1,4,-3),(u+1,v+1,4,-7.3),
              (u-2,v-2,3,-7.35),(u-2,v-2,3,5),(u+1,v+1,4,5)],BLACK)
    count=12 if side else 16
    for a in np.linspace(4-u,u-4,count):
        prism('guide vane',a-.89,-v+2.35,a+.89,v-2.35,-6.45,3.1,pill)
    for a in np.linspace(-v+3.95,v-3.95,4):
        prism('louver',-u+2.1,a-.84,u-2.1,a+.84,-8.4,-6.6,cloth)
    prism('slider',-9,-4,9,4,-12,-8.1,pill)
    for k in (-6,-3,0,3,6):
        prism('grip',k-.55,-2.85,k+.55,2.85,-12.8,-11.8,cloth)
    # Four retainers per outlet (RM000001CM3000X, last plate).
    for a in (7-b,b-7):
        for c in (12-d,d-12):
            p=to_world(a,c,-4)
            lathe_v('stud seat',p,[(2.3,.6),(5.2,.6),(5.2,10.4),
                                  (2.3,10.4),(2.3,.6)],pill,A,12,side)
            lathe_v('screw',p,[(.1,1),(1.9,1.4),(1.9,10.4),(4,10.4),
                              (4,11.6),(3,12.4),(.1,12.4)],BLACK,A,12,side)

def beam(pill,cloth):
    with part('Rear A/C duct and registers',A,'estimated',53,
              'Three registers, four screws each',out=(0,0,-1),move='Roof headlining'):
        inlet()
        # Transverse plenum with a soft cloth return around the three
        # rear outlets. The branch ducts enter at the front corners.
        def shade(x,y):
            return np.c_[x,y,level(x,y)-roof_height(x,y)-step(x,y)]
        plate(slot(175,579,22)+[2884,0],
              [slot(29,94,6)+[2942,y] for y in (-306,0,306)],
              shade,cloth,'formed housing',spacing=17)
        path=[]
        for y in np.linspace(-551,551,39):
            # The transverse chamber is deeper between the two side supports.
            l=np.clip((abs(y)-428)/61,0,1)
            v=-32+12*l
            r=P((2756,v),(3009,v),(3013,v-6),(3013,-46),
                (3002,-51),(2984,-54),(2902,-83),(2875,-86),
                (2826,-86),(2795,-76),(2766,-59),(2756,-51))
            path.append(np.c_[r[:,0],np.full(len(r),y),r[:,1]])
        rings=follow(path)
        loft('transverse plenum',rings,M,A,sharp=38)
        for y in (-306,0,306):
            grille(2942,y,99,32,pill,cloth,False)
        # Seven duct retainers on the 2005-build arrangement.
        for x,ys in [(2760,(-434,-171,171,434)),(3006,(-427,0,427))]:
            for y in ys:
                p=P(x,y,level(x,y)-39)
                sign=-1 if x<2800 else 1
                q=p+X*18*sign
                box('tab',q-[22,10,1.25],q+[22,10,1.25],M,A,.8)
                lathe_v('clip',p+X*29*sign,[(.1,-4.6),(5,-4.6),(8,-3.6),
                        (8,-1.25),(4,-1.25),(4,6.3),(2,9),(.1,9)],BLACK,A,14)
    with part('Rear A/C side register',A,'estimated',50,'4 screws',
              out=(0,0,-1),move='Roof headlining'):
        grille(1994,580,76,34,pill,cloth,True)
    branch()

def branch():
    with part('Rear cooler air duct, roof branch',A,'estimated',50,
              'No.3 on right and No.4 on left',out=(0,0,-1),move='Roof headlining'):
        # Each forward leg changes from a vertical register throat to
        # a flatter transfer passage toward the main transverse plenum.
        paths=[]
        for x,y,h,w,t in [
            (1922,580,-19,26,7.5),(1944,580,-19,26,7.5),
            (2005,580,-19,26,7.5),(2042,580,-19,26,7.5),
            (2069,580,-19,26,7.5),(2099,579,-21,24,8.4),
            (2140,578,-24,23,8.4),(2190,578,-26,23,8.4),
            (2300,578,-26,24,8.4),(2390,577,-26,24,8.4),
            (2488,550,-26,25,8.4),(2595,524,-26,26,8.4),
            (2691,511,-26,28,8.4),(2755.5,510,-29,30,8.6)]:
            paths.append(section(P(x,y,h),Y,Z,w,t))
        a=follow(paths)
        side_tube(a)
        loft('front return',[a[0,0],a[0,0]+X*1.6],M,A,mirror=True)
        collar('gasket',a[-1],-6*X,.55,True)

def side_tube(a):
    # The wide lower wall is open above the face louver. The rounded
    # upper wall and both short side walls continue into the flat neck.
    ticks=np.concatenate((a[:,0],a[::-1,1],a[:1,0]))
    n,m=len(ticks),ticks.shape[1]
    f=[]
    for i in range(n-1):
        for j in range(m):
            if j==14 and (i<4 or n-7<=i<n-3):continue
            p,q=i*m+j,i*m+(j+1)%m
            f.append((p,q,q+m,p+m))
    mesh('side duct',ticks.reshape(-1,3),f,M,A,46,True,True)
    p=P(1994,580)
    outer=P((1922,560),(2069,560),(2069,600),(1922,600))
    for t in (26.5,24.9):
        plate(outer,[slot(58,17.3,4)+p],lambda x,y:np.c_[x,y,level(x,y)-t],
              M,'throat',True,9)
    h=float(level(*p))-roof_height(*p)
    def mouth(w,t,r,z):
        u,v=slot(w,t,r).T
        x,y=p[0]+u,p[1]+v
        return np.c_[x,y,h-.136*v+.02*u-.00025*v*v+z]
    def lip(w,t,r,z):
        a=slot(w,t,r)+p
        return np.c_[a,level(*a.T)-z]
    profile=[lip(60,19,5,26.1),mouth(63,24,3,6),mouth(63.7,25.6,3,5.35),
             mouth(61.2,23.6,3,5.35),lip(58,17.3,4,25.1)]
    loft('socket',profile+[profile[0]],M,A,caps=False,mirror=True)
    for u in (-69,69):
        for v in (-22,22):
            point=P(1994+u,580+v,h-.136*v+.02*u-.00025*v*v+8.76)
            lathe_v('boss',point,[(2.5,0),(5.6,0),(5.6,6.9),(2.5,6.9),
                                 (2.5,0)],M,A,14,True)
