"""Muffler passage cutaway based on NCF147E p. 81, 156EG01/07/08.

Earlier engine technical background only. The installed center pipe is
a service assembly. The perforation pattern, tubes, chamber and flap
dimensions and angle are diagrammatic, not 2006 factory dimensions.
"""
import math
import numpy as np
from lc_lib import tube,mesh,triangulate,loft
from lc_mat import STEEL,BLACK
from lc_shields import circle
from lc_exh_joint import barrel
from lc_frame import turn
G='Exhaust'
X,Y,Z=np.eye(3)
HINGE=178.
HEIGHT=52.
TOP=28.6

def p(t,h=0,w=0):
    return np.array([1560.+t,-362.+w,404.+.036*t+h])

def shell(name,profile,h,mt,n=40):
    # Sections stay vertical at the two baffles and at the seat.
    a=np.arange(n)*math.tau/n
    wall=np.sin(a[:,None])*Y+np.cos(a[:,None])*Z
    return loft(name,[p(t,h)+r*wall for t,r in profile+[profile[0]]],mt,G,caps=False)

def duct(a,b,h,mt):
    return shell('tube',[(a,21),(a,23),(b,23),(b,21)],h,mt)

def wall(name,edge,holes,fn,mt,step):
    uv,tri=triangulate([edge]+holes,step)
    n=len(uv)
    verts=[fn(u,v,q)for q in (0,1)for u,v in uv]
    margin=set()
    for face in tri:
        for x,y in zip(face,face[1:]+face[:1]):
            if (y,x)in margin:margin.remove((y,x))
            else:margin.add((x,y))
    fs=list(tri)+[tuple(a+n for a in face[::-1])for face in tri]
    fs.extend((x,y,y+n,x+n) for x,y in margin)
    return mesh(name,verts,fs,mt,G,38,recalc=True)

def perforated(h,mt):
    # Two banks of real, radial apertures, open to the middle chamber.
    # Unroll the cylinder to lay out the hole rims, then wrap both skins.
    for half in (0,math.pi):
        a=np.linspace(0,22*math.pi,21)
        rim=[(303,t)for t in a]+[(374,t)for t in a[::-1]]
        holes=[circle(x,(j+.5)*22*math.pi/5,4.95,n=10)
               for x in (313,329,346,363) for j in range(5)]
        def roll(t,v,inside):
            u=half+v/22.
            return p(t,h)+(23-2*inside)*(math.sin(u)*Y+math.cos(u)*Z)
        wall('ports',rim,holes,roll,mt,5.7)

def inner(mt,rim):
    # The central tube opens in the rear chamber. Gas passing either
    # through its ports or back through the bypass enters the lower tube.
    for h in (0.,-52.):
        duct(-3.51 if h==0 else 224,303.03,h,mt)
        perforated(h,mt)
        duct(373.97,500 if h==0 else 488,h,mt)
    shell('bell',[(219,24),(219,26),(221,26),(225,23),(225,21),(222,21.4)],-52,rim)
    # Offset outlet sweeps up to the round tail joint without piercing
    # the end cap. The joint is straight where the clamp bears on it.
    path=[p(488,-52),p(499,-52),p(512,-49),p(527,-41),p(543,-26),
          p(555,-14),p(567,-6),p(581,-1.3),p(592,-.1),p(604),
          (2180.,-362.,426.4),(2187.,-362.,426.4),(2194.8,-362.,426.4)]
    barrel('outlet',path,[23.]*10+[23.4,25.44,25.44],mt,21.)
    for t in (268.,410.):
        edge=[(121.6*math.cos(a),86.9*math.sin(a))for a in np.arange(44)*math.tau/44]
        holes=[circle(0,h,23.63,n=36) for h in (-52.,0.,52.)]
        wall('partition',edge,holes,lambda y,z,q:p(t+q*2.42,z,y),mt,14.)
        for h in (-52.,0.,52.):
            shell('collar',[(t-2.2,23.37),(t-2.2,24.9),(t+4.4,24.9),(t+4.4,23.37)],h,rim)
    duct(181.,446.,HEIGHT,mt)
    shell('intake',[(442.,21.),(443.,23.),(449.,26.),(452.,26.),
          (452.,24.45),(450.,24.45),(445.,21.)],HEIGHT,rim)
    # The mouth is upstream of the crossover tube in side elevation.
    # The flap opens forward, away from this machined seat.
    shell('seat',[(180.12,20.8),(180.12,23.42),(184.7,23.42),
          (188.,22.),(188.,20.8)],HEIGHT,rim)
    axis=p(HINGE,HEIGHT+TOP)
    for sign in (-1,1):
        q=axis+sign*19.*Y
        turn('pivot ear',q,Y,[(-2.1,2.78),(-2.1,4.7),(2.1,4.7),(2.1,2.78)],mt,18)
        loft('support',[[q+X*x+Y*y+Z*z for x,z in
             [(1.,-3.),(3.45,1.),(10.,-3.),(12.,-16.),(9.,-17.)]]
             for y in (-1.95,1.95)],mt,G)

def valve(mt,spring):
    q=p(HINGE,HEIGHT+TOP)
    face=p(HINGE,HEIGHT)
    turn('valve',face,X,[(-1.9,.1),(-1.9,16.5),(-2.1,19.),
         (-1.84,21.8),(-1.1,23.),(1.75,23.),(1.75,.1)],mt,36)
    turn('stamp',face,X,[(-2.42,13.45),(-2.42,15.1),(-1.85,15.1),(-1.85,13.45)],mt,32)
    turn('hinge',q,Y,[(-23,.1),(-23,2.18),(23,2.18),(23,.1)],mt,20)
    for sign in (-1,1):
        e=q+sign*13*Y
        turn('knuckle',e,Y,[(-1.52,2.16),(-1.52,3.75),(1.52,3.75),(1.52,2.16)],mt,18)
        loft('arm',[[e+y*Y+x*X+z*Z for x,z in
            [(-1.84,-1),(1.57,-1),(1.57,-14),(-1.84,-14)]]
            for y in (-1.4,1.4)],mt,G)
    turns=np.linspace(0,math.tau*7,90)
    coil=[q+3.54*(math.cos(a)*X+math.sin(a)*Z)+y*Y
          for a,y in zip(turns,np.linspace(-10.4,10.4,len(turns)))]
    tube('spring',coil,.68,spring,G,8,transport=True)

