"""Manifold neck and three-bolt nose of the front pipe, US VVT-i.

The pickup is between the rear runner and the three-bolt flange.
Toyota RM0000018C6000X and RM0000018YD000X plate 2, service pieces
17105-50200 and 17104-50210. Flange clocking, lead and bends
estimated. Work in the engine frame up to the first pipe bend.
"""
from math import pi,cos,sin
import numpy as np
from lc_shields import circle,stamp,outline
from lc_lib import mesh,curve,loft,cut,tube
from lc_mat import STEEL,DARK
from lc_frame import turn
from lc_exhaust_path import PORT
G='Exhaust'
DOWN=(0,0,-1)
def nut(p,d,t,h,inner,outer,material):
    """Round thread clearance through a six-sided body."""
    q=np.asarray(p,float)
    d=np.asarray(d,float)
    d/=np.linalg.norm(d)
    tang=np.cross(d,(0,1,0))
    if np.linalg.norm(tang)<.001:tang=np.cross(d,(1,0,0))
    tang/=np.linalg.norm(tang)
    normal=np.cross(d,tang)
    rim=np.arange(24)*pi/12
    def row(pos,r,hexagon):
        def radius(a):
            return r*cos(pi/6)/cos(a%(pi/3)-pi/6)if hexagon else r
        return [q+d*pos+radius(a)*(cos(a)*tang+sin(a)*normal)for a in rim]
    rings=[row(t,inner,False),row(t,outer,True),row(t+h-1.2,outer,True),
           row(t+h,outer-.85,True),row(t+h,inner,False)]
    return loft('nut',rings+[rings[0]],material,G,caps=False,sharp=28)

def sensor_boss(q,d,objects,mt):
    # Both sensors have the same tip, threaded land, shoulder and hex.
    # Keep the probe in the gas path and the flange on a machined face.
    d=np.asarray(d,float);d/=np.linalg.norm(d)
    cut(tube('opening',[q-d*11,q+d*31],10.25,STEEL,G,28),targets=objects)
    turn('boss',q,d,[(8,9.42),(8,14),(12,15.6),(17,14),
         (26.6,13.7),(27.52,13.2),(27.52,9.42)],mt,28)
    turn('sealing face',q,d,[(26.2,9.43),(26.2,14.1),(27.66,14.1),
         (27.66,9.43)],STEEL,28)
def nose(s):
    return np.array([PORT[0],PORT[1]*s,PORT[2]])
def pickup(s):
    # Place sensor 1 on the inboard side of the neck. Both the
    # machined seat and its harness termination use this datum.
    d=np.array([.82,-s*.55,.17])
    d/=np.linalg.norm(d)
    return np.array([219,280*s,687])+d*14,d
def flange(s,high,mt):
    from lc_powertrain import EXHAUST_FRONT
    p=nose(s)
    if not high:p[0]+=EXHAUST_FRONT
    loc=[(p[0]+42*cos(a),p[1]+42*sin(a)) for a in [0,2*pi/3,4*pi/3]]
    # A lightly bowed edge between each pair of pierced lugs.
    edge=[]
    for j in range(3):
        for a,r in ((0,56),(.22,48),(.65,36.9),(pi/3,34.6),(1.45,36.9),(1.87,48)):
            th=j*2*pi/3+a
            edge.append((p[0]+r*cos(th),p[1]+r*sin(th)))
    holes=[circle(*p[:2],23.6,n=36)]+[circle(x,y,5.6,n=16) for x,y in loc]
    z=p[2]-(5.2 if high else 17)
    stamp('triangular flange',outline(edge,6,5),holes,lambda x,y:z,11.2 if high else 8.3,mt,5,G)
    if high:
        turn('ring',p,DOWN,[(-9,23.7),(-9,30),(-4,31.5),(-4,23.7)],mt,32)
        turn('seal land',p,DOWN,[(5,23.6),(5,32.1),(5.34,32.1),(5.34,23.6)],STEEL,32)
    else:
        turn('weld',p,DOWN,[(16,23.6),(16,28),(17.6,28.6),(20,25.2),(20,23.6)],mt,30)
    for x,y in loc:
        o=(x,y,p[2])
        if high:
            turn('stud',o,DOWN,[(-7,.1),(-7,4.3),(-6,4.85),(33,4.85),(34.7,4),(34.7,.1)],DARK,18)
            for j in range(20,34,2):
                turn('thread',o,DOWN,[(j,4.7),(j+.72,5.05),(j+1.5,4.7)],STEEL,16)
        else:
            turn('washer',o,DOWN,[(17.24,5.45),(17.24,10.4),(19.1,10.4),(19.1,5.45)],mt,22)
            nut(o,DOWN,19.,9.6,5.45,9.25,mt)
def barrel(name,path,r,mt,inner=21.7):
    # Swept wall with open ends. Parallel transport avoids flipping
    # the frame halfway through the bend.
    p=np.array(path,float)
    if name=='front pipe':
        # Sweep in installed space. Both the catalyst and hanger ends
        # stay fixed, the inlet moves with the exhaust manifold.
        from lc_powertrain import exhaust
        from lc_exhaust_path import delta
        p[:,2]-=delta(p[:,0])
        p[:,0]+=exhaust(p[:,0])
        # Land square on the catalyst inlet, whose bore is parallel to X.
        from lc_powertrain import ramp
        p[:,2]+=(p[-1,2]-p[:,2])*ramp((p[:,0]-563.)/24.)
    t=np.gradient(p,axis=0)
    t/=np.linalg.norm(t,axis=1)[:,None]
    a=np.zeros_like(t)
    a[0]=[0,1,0]
    a[0]-=t[0]*(a[0]@t[0])
    a[0]/=np.linalg.norm(a[0])
    for i in range(1,len(a)):
        h=t[i-1]+t[i]
        a[i]=a[i-1]-h*(2*(a[i-1]@h)/(h@h))
    b=np.cross(t,a)
    n=28
    w=np.arange(n)*2*pi/n
    unit=np.cos(w[None,:,None])*a[:,None]+np.sin(w[None,:,None])*b[:,None]
    outer=p[:,None]+np.broadcast_to(r,len(p))[:,None,None]*unit
    inside=p[:,None]+inner*unit
    rings=np.vstack((outer,inside[::-1]))
    if name=='front pipe':rings[:,:,2]+=delta(rings[:,:,0])
    f=[]
    for k in range(len(rings)):
        j=(k+1)%len(rings)
        for u in range(n):
            v=(u+1)%n
            f.append((k*n+u,k*n+v,j*n+v,j*n+u))
    return mesh(name,rings.reshape(-1,3),f,mt,G,42,recalc=True)
def collector(s,col,mt):
    # Four ports join a common tube, then a rear elbow.
    turn('front cap',col[0],(-1,0,0),[(-4,.1),(-4,24.7),(5,24.7),
        (12,23.8),(17,21),(20,17),(22,12),(23,5),(23,.1)],mt,28)
    turn('rolled seam',col[0],(-1,0,0),[(.5,24.2),(1,26.1),(4,26.5),
        (5,25),(5,24.2)],mt,28)
    path=col+[(165,284*s,742),(184,285*s,735),(201,286*s,722),
        (214,283*s,706),(219,280*s,687),(221,276*s,668),
        (222,273*s,654),tuple(nose(s)+[0,0,7])]
    duct=barrel('collector',path,[24.5,27,28.4,28.8,29,29,28.4,28,27.9,27,26,26],mt)
    p,d=pickup(s)
    turn('bead',path[5],np.array(path[6])-path[4],[(0,28.4),(1.5,30.3),
        (3.5,30.2),(4.5,28.4)],mt,32)
    sensor_boss(p,d,[duct],mt)
    flange(s,True,mt)
    return duct
def pipe_nose(s,pts,mt):
    flange(s,False,mt)
    points=[(x,y*s,z)for x,y,z in pts[:-1]]
    x,y,z=pts[-1]
    barrel('front pipe',curve(points+[(x-12,y*s,z),(x-.31,y*s,z)],11),24,STEEL)
