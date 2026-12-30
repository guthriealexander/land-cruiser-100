"""Lower gate clearance and bumper step, 2006 U.S. model.

Horizontal sections are taken from this model's two traced body surfaces.
RM0000018W9000X plates B115617E01 and B115618E01, OM60B63U p. 278.
Return depths, pad, beam, mounting profiles and clearances are estimates.
The closed gate needs a separate lip, with room to pass the reinforcement
and both corner returns as the panel rotates about the lower hinge.
"""
import numpy as np

# Plan angle in degrees about x=3100, radius at the original inner lip,
# outer skin and the edge of the quarter or closed tailgate, in mm.
SECTIONS=np.array([
    (0,812.1,895.0,817.1),(5,813.8,896.8,818.9),(10,819.1,902.5,824.5),
    (14,826.2,909.9,832.2),(17,833.2,917.3,839.6),(20,841.8,926.5,849.1),
    (23,852.0,937.3,860.3),(25,859.8,945.6,869.1),(27,868.3,954.7,878.6),
    (29,877.7,964.7,889.4),(31,888.0,975.6,901.0),(33,899.2,987.5,913.8),
    (35,911.4,1000.5,927.9),(37,924.7,1014.5,943.3),(39,938.9,1029.3,959.4),
    (41,953.9,1044.4,977.2),(43,969.2,1059.6,996.2),(44,976.8,1066.9,1006.0),
    (45,984.3,1074.0,1016.2),(46,991.6,1080.8,1025.7),(47,998.5,1087.2,1035.9),
    (48,1005.1,1093.1,1045.8),(49,1011.5,1098.3,1054.3),(50,1017.3,1102.6,1063.5),
    (51,1022.2,1105.8,1071.0),(52,1026.1,1108.1,1077.1),(53,1028.8,1109.4,1082.0),
    (54,1030.5,1109.8,1084.3),(55,1031.0,1109.3,1083.5),(56,1030.4,1107.8,1080.8),
    (57,1028.6,1105.5,1074.7),(58,1025.4,1102.3,1065.9),(59,1020.9,1098.3,1055.4),
    (60,1015.2,1093.4,1044.0),(61,1008.8,1087.8,1034.1),(62,1002.2,1081.8,1024.7),
    (64,988.8,1069.0,1008.8),(66,975.5,1055.8,994.3),(68,962.6,1042.5,980.7),
    (70,950.2,1029.7,968.5),(71,944.4,1023.6,963.4),(72,938.9,1017.7,960.7),
    (73,933.8,1012.2,960.1),(74,929.0,1007.0,961.1),(75,924.6,1002.2,963.0),
    (76,920.5,997.8,965.3),(77,916.6,993.6,967.5),(78,913.0,989.8,969.2),
    (79,909.6,986.2,970.0),(80,906.4,982.8,969.4),(81,903.4,979.6,967.6),
    (82,900.7,976.7,965.4),
]).T

def fade(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3-2*t)

def top(v):
    x,y,z=v.T
    r=np.hypot(x-3100,y)
    az=np.degrees(np.arctan2(abs(y),x-3100))
    station,*radii=SECTIONS
    lip,outer,body=[np.interp(az,station,h)for h in radii]
    gap=2.5-1.45*fade(46,49,az)
    w=fade(606,647,z)*np.clip((outer-r)/(outer-lip),0,1)
    k=(body+gap-lip)*w/r
    x+=(x-3100)*k
    y+=y*k

    # A ledge below the gate, with the spare access on the sloping
    # return above it. The edge rises again under the combination lamps.
    q=abs(y)
    u=x-crown(q)
    z-=(6.4+19.1*fade(-74,-34,u))*fade(575,659,z)*fade(698,590,q)
    # Keep the service face of the little lid planar, including its lip.
    mask=fade(23,16,abs(x-X))*fade(56,37,abs(y-Y))*fade(628,642,z)
    z+=mask*(height(x)-z)
    # Press the inboard edge upwards for the spare-wheel tool shank.
    z+=fade(3926,3921,x)*fade(43,26,abs(y-Y))*fade(632,646,z)*fade(3900,3917,x)*np.maximum(655.5-z,0)
    # The inner reflector return skirts the end of the frame rail.
    y+=np.sign(y)*1.13*fade(645,630,q)*fade(617,628,q)*fade(3902,3889,x)*fade(3865,3883,x)*fade(510,527,z)*fade(583,568,z)
    # Clear the illustrated accessory receiver gussets under the valance.
    x+=25.8*fade(3948,3906,x)*fade(3850,3880,x)*fade(80,44,q)*fade(479,443,z)

X,Y=3938.,22.
G='Bumpers'

def crown(y):
    return 3995-.000246*y*y+6.2e-11*y**4

def height(x):
    return 655.-.696*(x-X)

def edge(dx,dy,r):
    from lc_lib import fillet
    return fillet(np.array([(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]),r,6)+[X,Y]

def surface(v,z):
    return np.c_[v,height(v[:,0])+z]

def bevel(v,z):
    # The underside flares around the angled handle, leaving the
    # two tab seats and the whole upper perimeter undisturbed.
    limit=fade(19,10,abs(v[:,1]-Y))*fade(X-4,X-10,v[:,0])
    v=v.copy()
    v[:,0]-=limit*max(0.,-z-3.12)*1.11
    return surface(v,z)

def molding(bumper):
    from lc_gate_shell import coordinates,passage
    from lc_lib import loft
    from lc_mat import PAINT2
    coordinates(bumper,top)
    passage(bumper,(X,Y,655),(14.6,29.2),22,vertical=True,corners=4.3)
    # Returned walls and the landing for the removable lid.
    loft('Rear bumper access seat',[bevel(edge(a,b,r),h) for a,b,r,h in [
        (15.2,29.9,4.8,-.21),(14.48,29.08,4.2,0),(14.12,28.75,3.9,-.62),
        (14.12,28.75,3.9,-2.65),(13.86,28.44,3.8,-3.13),(11.6,26.3,3.45,-3.13),
        (11.25,26.,3.2,-3.5),(11.25,26.,3.2,-4.89),(11.95,26.7,3.8,-4.89),
        (11.95,26.7,3.8,-4.36),(14.95,29.69,4.45,-4.36),(15.2,29.9,4.8,-.21)]],
        PAINT2,G,caps=False,sharp=43)
    lid()

def lid():
    from lc_lib import part,loft
    from lc_mat import PAINT2,DARK
    with part('Spare wheel carrier lid','Rear body','estimated',24,
              'No.1 access hole cover in the step',out=(.57,0,.82)):
        loft('spare access',[surface(edge(a,b,r),h) for a,b,r,h in [
           (13.22,27.7,3.45,-3.02),(13.53,28.06,3.7,-2.66),
           (13.53,28.06,3.7,-.83),(13.31,27.94,3.5,-.34),
           (12.88,27.37,3.15,.05),(12.1,26.46,2.8,.16)]],PAINT2,G,sharp=46)
        for side in (-1,1):
            y=Y+side*24.4
            loft('edge clip',[[[X+x,y+side*t,height(X+x)-h] for t,h in
                [(-1.45,2.93),(.4,2.93),(.5,5.9),(1.35,6.34),(.25,8.1),(-.84,8.1)]]
                for x in (-4.1,4.1)],DARK,G)
        # Finger/tool recess in the trailing lip.
        loft('lid notch',[[[X+x,Y+y,height(X+x)+h] for x,h in
             ((12.3,.18),(13.32,-.17),(13.52,-.91),(13.65,-1.7),(12.18,-.48))]
             for y in (-4,4)],DARK,G)

def pad():
    from lc_lib import loft
    from lc_mat import RUBBER,mat
    tread=mat('Bumper tread',(44,43,43),.13,.55)
    # Four continuous ribs. Bias the inner edge down toward the aperture
    # and roll the corners of the tread down into the painted shelf.
    def pos(y,d,h):
        return (crown(y)+d,y,h)
    station=[(-624,.16),(-621,.48),(-615,.81),(-605,.97)]
    station+=[(v,1.) for v in np.linspace(-594,594,77)]
    station+=[(605,.97),(615,.81),(621,.48),(624,.16)]
    prof=[(-37.,641.25),(-36.4,644.7),(-35,646.05),(-32,646.7),
          (-7.8,646.3),(-5.68,645.2),(-4,643.4),(-1.5,639.1),
          (-.6,635.2),(-1.55,634.05),(-4.15,634.2),(-9,640.6)]
    loft('Rear step pad',[[pos(y,-19+(d+19)*w,h+1.25*(y/616)**4)
         for d,h in prof]for y,w in station],RUBBER,G,sharp=43)
    for j in range(4):
        x=-32.1+j*7.1
        loft('Step pad rib',[[pos(y,x+d,646.27-j*.13+h+1.25*(y/616)**4)
             for d,h in ((-2.21,-.7),(-1.85,.85),(-1.2,1.51),(1.2,1.51),(1.85,.86),(2.25,-.6))]
             for y in np.linspace(-594,594,79)],tread,G,sharp=36)

def structure():
    from lc_lib import part,loft,bolt,lathe_v
    from lc_mat import BLACK,STEEL
    # Shown together on B115618E01. The thin strip and the wider
    # stamped step are serviced separately, as are the two brackets.
    def leading(y):
        return 3882-42*(y/640)**2
    def bottom(y):
        return 622.93+3.32*fade(110,525,abs(y))
    def headroom(y):
        return 1.-fade(30,59,abs(y-19.))
    def section(y):
        b=bottom(y)
        l=leading(y)
        t=headroom(y)
        # Shallow recess at the center under the hoist extension.
        h=b+7.25-4.25*t
        return [(l+u+max(0,1-u/38)*20*t,y,z) for u,z in
            [(0,b),(.2,h),(2.7,h),(3,h-1.73),(36,h-1.73),
              (36,h),(38,h),(38,b),(35,b),(34,b+1.25),(3.5,b+1.25),(3,b)]]
    with part('Back step reinforcement','Rear body','estimated',30,
              'See the separate extension brackets',out=(1,0,0),move='Rear bumper cover'):
        loft('back step pressing',[section(y)for y in np.linspace(-640,640,161)],BLACK,G,sharp=41)
    with part('Rear bumper reinforcement','Rear body','estimated',30,
              'Two bolts and two clips',out=(1,0,0),move='Rear bumper cover'):
        rails=[]
        for y in np.linspace(-640,640,161):
            z=bottom(y)+7.46-4.25*headroom(y)
            x=leading(y)
            rails.append([(x+u+max(0,1-u/38)*20*headroom(y),y,z+h)
                          for u,h in ((.5,0),(.5,2.3),(3,2.3),(8,3.55),(31,3.55),
                                      (35,2.3),(38,2.3),(38,0),(34,0),
                                      (30,1.45),(8,1.45),(4,0))])
        loft('bumper channel',rails,STEEL,G,sharp=41)
        # Two bolted lands and two retainers, B115618E01. Follow the
        # fall of the cover in two directions. The shanks are schematic.
        for side in (-1,1):
            for y,top,dx,dy in ((466,655.82,-.607,-.126),(554,649.02,-.631,-.181)):
                x=leading(y)+25.
                b=bottom(y)+10.8
                w=7.35 if y==466 else 5.8
                p=np.linspace(0,2*np.pi,20,endpoint=False)
                def ring(r,h,tilt):
                    u,v=r*np.cos(p),r*np.sin(p)
                    return np.c_[x+u,side*(y+v),h+tilt*(dx*u+dy*v)]
                if y==466:
                    bolt((x,side*y,b),7,'z',1,G,STEEL,'Bolt')
                    loft('bolt seat',[ring(6.3,b+4.8,0),ring(7.1,b+6,0),
                          ring(w,top-1.12,1),ring(w-.7,top,1)],BLACK,G)
                else:
                    loft('clip',[ring(w,b,0),ring(w,b+1.3,0),ring(3.3,b+1.65,0),
                        ring(3.3,top-1.78,1),ring(w-.2,top-1.35,1),ring(w,top,1)],
                        BLACK,G)
    with part('Rear bumper extension mounting bracket','Rear body','estimated',31,
              'Two nuts to the back step on each bracket',out=(1,0,0),move='Rear bumper cover'):
        # Match the outside curve of the step. Keep the heel on the rail.
        ribs=[]
        for y in np.linspace(566,628,10):
            x=leading(y)-.42
            ribs.append([(u,y,h)for u,h in
               ((x,626.1),(x,643),(x-12.5,643),(x-12.5,635),(x-20,629.7),
                (3785,629.7),(3780,636),(3780,630.5),(3783,625.98))])
        loft('extension flange',ribs,BLACK,G,mirror=True,sharp=35)
        for y in (578,604):
            x=leading(y)-7.8
            lathe_v('clamp',(x,y,643),[(1.3,0),(5.5,0),(5.5,1.25),(1.3,1.25),(1.3,0)],
                    STEEL,G,16,True)
            bolt((x,y,644.25),6,'z',1,G,STEEL,'Nut',True)
