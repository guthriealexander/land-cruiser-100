"""Rear sill, third-row access step and leading wheelhouse returns.
RM0010U RM0000018Y5000X distinguishes the screwed inner tread from
the clipped scuff plate. The raised step, radiused edge and diagonal
traction bars follow the 2006 US reference car. Sections below interpolate
the floor harness, existing aperture and seat profiles. They are estimates.
"""
import math
import numpy as np
from lc_lib import part,loft,lathe_v,tube,box
from lc_mat import mat,STEEL,CARPET
G='Cabin'
BEAD=mat('Step recess',(108,87,69),0,.85)
STATIONS=(2355.,2367.,2376.,2384.,2392.,2400.,2408.,2416.,2424.,2432.,2440.,2448.,2440.+42.*9/26)
def blend(a,b,x):
    k=np.clip((x-a)/(b-a),0.,1.)
    return k*k*(3-2*k)

def carpet(v,m):
    """Mould both sides over the loom takeoffs. Use the actual perimeter
    vertices for the turned-down face, including the passenger side."""
    x,y,z=v.T
    # The rise spreads over a band inside the visible binding. The metal
    # pan turns inboard just below it, leaving a channel for the rear washer
    # hose and the two separate side bundles.
    lip=np.interp(x,[2050,2085,2142,2182,2355,2367,2376,2384,2392,2400],
                    [0,625,685,720,720,730,736,733,733,734])
    z[:]+=np.maximum(0,lip-z)*blend(617,650,abs(y))
    # Return behind the seat lock and over the washer tube at the arch.
    h=690+np.interp(x,[2355,2376,2392,2400,2416,2432,2440,2448,STATIONS[-1],2470],
                        [0,13,18,30,54,65,70,75,79,74.9])*blend(563+41*(1-blend(2390,2400,x)),570+48*(1-blend(2390,2400,x)),abs(y))
    z[:]=np.where(x>=2355,np.maximum(z,h),z)
    from lc_cabin import yq
    v[(x==STATIONS[-1])&(abs(y)>588),1]*=yq(STATIONS[-1],769)/589
    for edge in (v.reshape(-1,m,3)[:,0],v.reshape(-1,m,3)[:,-1]):
        s=np.sign(edge[-1,1])
        rows=[]
        for u,a,h in edge:
            if not (930<u<=1690 or 1800<=u<=2355):continue
            v0=abs(a)
            bulge=3.5*blend(2093,2117,u)*(1-blend(2150,2190,u))
            foot=min(h-.31,606.1)
            turn=min(1,max(.05,(h-foot)/5))
            rows.append([(u,s*w,z0) for w,z0 in ((v0,h),(v0+turn,h-.75*turn),
                (769.55+bulge,h-1.8*turn),(769.76+bulge,.74*h+.26*foot),
                (769.82+bulge*blend(633,645,h),.22*h+.78*foot),(769.7,foot+.18*turn),(770,foot))])
        # Separate runs stop at the feet of the center pillar.
        for subset in ([row for row in rows if row[0][0]<1700],
                       [row for row in rows if row[0][0]>1700]):
            loft('carpet binding',subset,CARPET,G,closed=False,caps=False,sharp=45)
        rows=[]
        for pt in edge:
            x,y,h=pt
            if x not in STATIONS:continue
            rows.append(section(x,abs(y),h)*[1,s,1])
        loft('carpet arch return',rows,CARPET,G,closed=False,caps=False,sharp=44)
    return v

# At the jamb the painted flange, rubber seal, trim and carpet are
# separate objects. The outboard edge follows the leading wheel arch.
# x, shoulder height, shoulder y, lip y, lip z, seal y, seal z
CROSS=np.array([
 (2355,720,768,769.7,606.7,818,568),
 (2367,730,761,775,613,821,581),
 (2376,746,755,779,631,825,599),
 (2384,756,749,779,647,827,615),
 (2392,769,744,779,664,828,634),
 (2400,777,738,779,679,828,653),
 (2416,797,729,779,715,828,687),
 (2432,801,722,779,741,828,721),
 (2455,815,715,787,776,828,756),
 (2482,828,711,790,804,828,792),
 (2502,837,706,796,830,828,816),
 (2526,848,701,802,847,828,842),
 (2556,864,697,805,868,828,867),
 (2580,880,695,805,882,828,882),
 (2608,894,695,805,897,828,896),
 (2632,906,691,805,907,828,905),
 (2652,932,690,806,932,829,932)
],float)
def section(x,w,h):
    """Turn the leading edge out over the loom to meet the seal.
    The crown is just inboard of the door card, even at the step bend."""
    peak,c,lip,low,wall,skirt=(np.interp(x,CROSS[:,0],a) for a in CROSS.T[1:])
    d=max(0,peak-h)
    r=min(1.,max(0,(x-2355)/15))
    # Bring the inner wall up outside the cushion. Avoid the tee at J22.
    crown=min(c,max(w+4,658-0.2*max(0,x-2455)))
    start=min(crown,max(w,621-0.32*max(0,x-2455)))
    if 2400<=x<2455:
        crown=min(crown,641.)
        start=min(start,606.)
        start=min(crown,max(start,622+min(0,(x-2440)*.65)))
    if x<2400:
        crown=w+.35*(c-w);start=w+.09*(c-w)
    top=[(w,h),(start,h+.06*d),(.52*start+.48*crown,h+.57*d),
         (crown,peak-1.5*r),(crown*.7+c*.3,peak),(c,peak)]
    rim=[(c+(lip-c)*.29,peak-(peak-low)*.055),
         (c+(lip-c)*.53,peak-(peak-low)*.19),
         (c+(lip-c)*.72,peak-(peak-low)*.52),
         (c+(lip-c)*.91,peak-(peak-low)*.88),(lip,low),
         (lip+(wall-lip)*.47,low+(skirt-low)*.34),(wall,skirt)]
    if x==2355:
        top=[(768,h)]*6
        rim=[(769,h-.75),(769.55,h-1.8),(769.76,.74*h+.26*606.1),(769.82,.22*h+.78*606.1),(769.7,606.28),(770,606.1),(818,568)]
    return np.array([(x,y,z) for y,z in top+rim])

def arch(q,s,pill):
    """Use the same tessellation as the forward edge of the quarter trim."""
    rows=[]
    for x,y,z in q:
        if z<934:
            r=section(x,y,z)
        else:
            # Blend into the inner wall of the weatherstrip track behind
            # the lower anchor and tongue. Keep its bulb free to compress.
            w=np.interp(z,[934,950,980,1050,1100,1152,1161,1190,1232],
                         [829,826,810,793,788,760,756,742,731])
            w=max(w,y+1)
            target=np.interp(z,[934,980,1050,1152,1227,1243],[2660,2655,2647,2622,2606,2606])
            t=np.linspace(0,1,13)
            r=np.c_[x+(target-x)*t+2*np.sin(np.pi*t),y+(w-y)*t,np.full(13,z)]
        # A shallow local draw passes in front of the rising courtesy
        # switch branch, which stays on the steel side of the trim.
        u,a,b=r.T
        amount=blend(861,895,b)*(1-blend(954,999,b))
        u-=amount*blend(753,786,a)*(1-blend(806,828,a))*36
        rows.append(r*[1,s,1])
    loft('quarter return',rows,pill,G,closed=False,caps=False,sharp=51)

def scuff(nm,x0,x1,pill,dark):
    rear=nm=='Rear'
    xs=np.r_[np.linspace(x0,x1,21),2342.,2355.] if rear else np.linspace(x0,x1,30)
    def row(x):
        w=np.interp(x,[2299,2320,2342,2355],[0,8.8,14.6,17.8]) if rear else 0
        a=np.interp(x,[2330,2342,2355],[548,553,575]) if rear else 540
        return [(x,y,z) for y,z in ((770,606),(771,609),(773,611),
                (787,610.4),(796+w,609),(799+w,607),(802+w,600),
                (803+w,a+3),(802+w,a),(799+w,a),(797+w,601))]
    loft('sill cap',[row(x) for x in xs],pill,G,mirror=True,sharp=33)
    for y in (776,783,790):
        u=x0+60;v=x1-60
        box('rib',(u,y,607.8),(v,y+3,612),dark,G,.86,True)

def step(pill):
    # A separate, shallow injection-moulded tread set on the raised
    # carpet. Short paired grip grooves are parallel across the plate.
    with part('Rear step plate','Floor','estimated',36,out=(0,0,1),move='Rear door scuff plate #'):
        def ring(t,h):
            pts=[]
            for x,y,r,a in ((2199,662,8,180),(2334,662,8,270),(2321,739,21,0),(2212,739,21,90)):
                for k in np.linspace(a,a+90,9):
                    b=math.radians(k)
                    pts.append((x+(r-t)*math.cos(b),y+(r-t)*math.sin(b),h))
            return pts
        loft('moulded tread',[ring(2,720.42),ring(.2,721.8),ring(0,724.4),
             ring(.9,726.2),ring(2.7,726.8),ring(4.1,726.8),ring(5.7,725.7)],
             pill,G,mirror=True,sharp=33)
        for j in range(7):
            for i in range(10):
                x=2206+13*i+(j%2)*6.5
                y=664+12.8*j
                if ((x-2205)**2+(y-706)**2<15**2 or (x-2328)**2+(y-706)**2<15**2
                    or j==6 and (x<2211 or x>2323)):continue
                tube('tread groove',[(x-3.4,y-3.8,725.81),(x+3.4,y+3.8,725.81)],
                     .98,BEAD,G,7,True,squash=(1,.33))
        for x in (2205,2328):
            lathe_v('screw',(x,706,725.8),[(.1,-.2),(4.8,-.2),(4.1,.31),(.1,.31)],STEEL,G,16,True)
            for a,b in ((2,.38),(.38,2)):
                box('drive',(x-a,706-b,726.03),(x+a,706+b,726.24),BEAD,G,.08,True)

def belt(pill):
    # Carry the webbing into the reinforced slot in the quarter return.
    loft('lower escutcheon',[[(x,y,850+(x-2508)*.29+g)
         for y,g in ((685,1),(687,4),(694,5),(704,5),(710,3),(711,-1),
                     (710,-2),(687,-2))] for x in (2480,2483,2532,2535)],
          pill,G,mirror=True,sharp=48)
