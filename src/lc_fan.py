"""2006 U.S. 2UZ-FE fan, fan drive and external No. 2 idler.

RM0010U RM000001BL1000X, RM000001BKZ000X, RM000000SM9003X and
RM000000SLB004X. The seven swept blades, two sets of four fasteners,
separate smooth pulley and the cast carrier follow the plates and
16361-50170, 16371-50040 and 16307-50012. Blade profiles, pitch,
fastener positions, fin count and metal section sizes are estimates.
"""
import numpy as np
from math import sin,cos,tau,pi
from lc_lib import part,mesh,loft,tube,lathe_x,bolt,cut
from lc_engine import BOLT,ALU,CAST
from lc_mat import mat,STEEL,BLACK,DARK

G='Cooling'
FWD=(-1,0,0)
IVORY=mat('Fan nylon',(210,206,177),.025,.49)
BRIGHT=mat('Coupling casting',(162,160,150),.65,.51)
PAINT=mat('Pulley e-coat',(42,42,43),.52,.35,.27)

def radial(y,z,r,a):
    return y+r*cos(a),z+r*sin(a)

def holes(y,z,r,phase=pi/4):
    for i in range(4):
        yield radial(y,z,r,phase+i*pi*.5)

def ring(y,z,name,x0,x1,ri,ro,m=BRIGHT,n=40):
    return lathe_x(name,(0,y,z),[(ri,x0),(ro,x0),(ro,x1),(ri,x1),(ri,x0)],m,G,n)

def rib(y,z,a,name,x,r1,r2,w,m):
    return loft(name,[[(xx,*radial(y+u*sin(a),z-u*cos(a),r,a))
              for xx,u in ((front,-w),(front,w),(back,w),(back,-w))]
              for r,front,back in ((r1,x[0],x[1]),(r2,x[2],x[3]))],m,G)

def carrier(y,z):
    with part('Fan bracket',G,'estimated',35,out=FWD,move='Fan pulley'):
        lathe_x('spindle',(0,y,z),[(.1,-408),(18,-408),(18,-397),(42,-397),
                (42,-392),(17,-391),(16,-366),(19,-365),(19,-349),(.1,-349)],STEEL,G,48)
        ring(y,z,'bearing shell',-378,-367,16.4,22,CAST)
        lathe_x('carrier',(0,y,z),[(18,-375),(22,-375),(25,-370),(26,-362),
                (32,-355),(37,-350),(36,-346),(18,-346),(18,-375)],ALU,G,42)
        # Crossed cast legs with a second support lug outboard.
        for u,v in [(-68,49),(-59,-18),(62,39),(39,-51)]:
            ang=np.arctan2(v,u)
            r=np.hypot(u,v)
            rib(y,z,ang,'foot',(-353,-347.3,-352,-347.3),19,r,9,ALU)
            rib(y,z,ang,'gusset',(-361,-353,-355,-351),17,r,3.5,ALU)
            ring(y+u,z+v,'boss',-354,-347.2,4.5,11,ALU,20)
            bolt((-352,y+u,z+v),8 if u<0 else 10,'x',-1,G,BOLT)
        for yy,zz in holes(y,z,33.5):
            ring(yy,zz,'stud',-420,-395,.2,3.9,STEEL,12)
        tube('strut',[(-351,y+62,z+39),(-351,y+39,z-51)],5,ALU,G,10)

def pulley(y,z,x0,x1):
    with part('Fan pulley',G,'estimated',30,out=FWD,move='Drive belt; Fluid coupling'):
        lathe_x('smooth pulley',(0,y,z),[(23,-400),(43,-400),(46,-398),
             (48,-396),(53,x0-2),(59,x0-2),(60,x0),(59,x0+2),
             (59,x1-2),(60,x1),(58,x1+1.6),(56,x1),(56,x0+1),
             (51,x0+1),(45,-394),(43,-397.4),(23,-397.4),(23,-400)],PAINT,G,64)
        for yy,zz in holes(y,z,33.5):
            cut(lathe_x('cutter',(0,yy,zz),[(.1,-405),(4.7,-405),
                            (4.7,-390),(.1,-390)],STEEL,G,16))

def clutch(y,z):
    with part('Fluid coupling', G,'estimated',30,out=FWD,move='Drive belt; Fan shroud'):
        # Shaft, rear flange, finned body, front annulus and bimetal spring
        lathe_x('shaft',(0,y,z),[(.1,-431),(20,-431),(21,-414),(39,-408),
                    (42,-407),(42,-400.2),(22,-400.2),(22,-410),(.1,-410)],STEEL,G,40)
        for yy,zz in holes(y,z,33.5):
            cut(lathe_x('cutter',(0,yy,zz),[(.1,-421),(4.45,-421),
                            (4.45,-397),(.1,-397)],STEEL,G,16))
        for yy,zz in holes(y,z,33.5):
            bolt((-407,yy,zz),8,'x',-1,G,BOLT,'Mounting nut')
        lathe_x('body',(0,y,z),[(.1,-472),(26,-472),(28,-468),(55,-465),
               (73,-457),(84,-457),(86,-454),(86,-436),(64,-436),(51,-429),
               (26,-429),(20,-425),(.1,-425)],BRIGHT,G,56)
        ring(y,z,'joint',-449,-447,85,87,CAST)
        ring(y,z,'disk',-452,-449,83,91,ALU)
        ring(y,z,'rim',-458,-452,77,81)
        for i in range(42):
            a=tau*i/42
            rib(y,z,a,'vane',(-477,-464,-480,-456),29+i%2*9,79,1.32,BRIGHT)
            rib(y,z,a,'vane',(-437,-424,-437,-421),46,85,1.14,BRIGHT)
        for i in range(8):
            yy,zz=radial(y,z,86,tau*(i+.5)/8)
            bolt((-452,yy,zz),5,'x',-1,G,STEEL)
        for yy,zz in holes(y,z,94,0):
            tube('ear',[(-458,*radial(y,z,72,np.arctan2(zz-z,yy-y))),(-458,yy,zz)],
                     10.5,BRIGHT,G,12)
            ring(yy,zz,'nut pad',-466,-454,4.1,10,BRIGHT,16)
            ring(yy,zz,'stud',-482,-461,.3,3.5,STEEL,14)
        ring(y,z,'spring well',-483,-469,22,25)
        ring(y,z,'insert',-477,-469,3,22,DARK)
        ring(y,z,'pin',-484,-473,.3,3,STEEL,18)
        spiral=[(-481,*radial(y,z,r,r*.95)) for r in np.linspace(2,20,131)]
        loft('coil spring',[[(x+dx,yy+dy*cos(r*.95),zz+dy*sin(r*.95))
             for dx,dy in ((-2,-.54),(2,-.54),(2,.54),(-2,.54))]
             for (x,yy,zz),r in zip(spiral,np.linspace(2,20,131))],STEEL,G)

def fan(y,z):
    with part('Fan',G,'estimated',30,out=FWD,move='Fluid coupling'):
        lathe_x('ring',(0,y,z),[(83,-476),(103,-476),(107,-489),(111,-489),
            (111,-456),(107,-456),(105,-465),(103,-466.3),(83,-466.3),
            (83,-476)],IVORY,G,72)
        for yy,zz in holes(y,z,94,0):
            cut(lathe_x('cutter',(0,yy,zz),[(.1,-490),(4.1,-490),
                           (4.1,-464),(.1,-464)],STEEL,G,16))
        for yy,zz in holes(y,z,94,0):
            ring(yy,zz,'nut seat',-477,-476,4.2,9,ALU,18)
            bolt((-477,yy,zz),7,'x',-1,G,BOLT,'Blade nut')
        for i in range(36):
            a=tau*i/36
            if i%9:
                rib(y,z,a,'rib',(-480,-475,-486,-475),88,108,1.7,IVORY)
        # Closed tapered sections on a curved span. Leading and trailing
        # edges have different sweep and roll off at both tip corners.
        for i in range(7):
            rings=[]
            for w in [*np.linspace(0,.96,16),.98,.994,1.0]:
                base=tau*i/7-.08+.08*w+.065*w*w
                sec=[]
                for a in np.linspace(0,tau,24,endpoint=False):
                    u=cos(a)
                    r=108+w*(151-7*u**6-3*u)
                    x=-482-10*w+u*(18+6*w)+6*(1-u*u)+sin(a)*(2.7-w)*min(1,(1.002-w)*32)
                    ang=base+u*(.287-.096*w)+.023*(1-u*u)
                    sec.append((x,*radial(y,z,r,ang)))
                rings.append(sec)
            # End the curved tip with a short strip between corresponding
            # edge points. An n-gon cap would span the arc as a flat plate.
            v=np.vstack(rings)
            f=[(i*24+j,i*24+(j+1)%24,i*24+(j+1)%24+24,i*24+j+24)
               for i in range(len(rings)-1) for j in range(24)]
            for i in (0,(len(rings)-1)*24):
                for j in range(12):
                    f.append(tuple(dict.fromkeys((i+j,i+j+1,i+23-j,i+(24-j)%24))))
            mesh('blade',v,f,IVORY,G,40,recalc=True)

def idler(y,z,x0,x1):
    with part('Drive belt idler pulley','Engine','estimated',35,out=FWD,
              move='Drive belt; Drive belt idler cover plate'):
        lathe_x('shell',(0,y,z),[(18,x0+4),(31,x0+4),(35,x0),(39,x0),
              (39,x1),(36,x1),(34,x1-13),(18,x1-14),(18,x0+4)],PAINT,G,46)
        ring(y,z,'bearing',x0+1,x1-4,6.4,19,STEEL,36)
        ring(y,z,'dust seal',x0+.1,x0+1,10,17,BLACK,36)
    with part('Drive belt idler cover plate','Engine','estimated',35,out=FWD,move='Drive belt'):
        lathe_x('plate',(0,y,z),[(6.2,x0-3),(18,x0-3),(28,x0-1),
                (32,x0+2),(30,x0+3),(27,x0+.4),(17,x0-1),
                (6.2,x0-1),(6.2,x0-3)],PAINT,G,40)
        bolt((x0-3,y,z),12,'x',-1,G,BOLT)

def make(y,z,x0,x1):
    carrier(y,z)
    pulley(y,z,x0,x1)
    clutch(y,z)
    fan(y,z)
