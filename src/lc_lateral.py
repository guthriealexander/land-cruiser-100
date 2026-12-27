"""48740-60080 rear lateral control rod, J hanger and axle clevis.

Retain the frame datum in BRM080E DI-9. Pivot directions, washer and
bolt sides follow RM0010U RM000001AEK000X (also RM000001EH4000X).
The formed ends, estimated axle seat and sleeve dimensions are based
on the installed US assembly. They are not fabrication measurements.
"""
import math
import numpy as np
from lc_lib import box, cut, prism, tube, loft
from lc_mat import BLACK, DARK, RUBBER, STEEL
import lc_points as M

G='Suspension'
X,Y,Z=np.eye(3)
def plate(yz,x,t):
    prism('ear',np.array(yz),x,x+t,BLACK,G,.86,False,
          lambda y,z,x:np.stack([x,y,z],-1))

def frame():
    # J is published in the unpitched frame. The two folded cheeks
    # face fore and aft. The open side looks inboard along the rod.
    x,y,z=M.FRAME['J']
    y=-y
    p=np.array([x,y,z])
    for s in (-1,1):
        a=x+(26.0 if s>0 else -31.8)
        high=572.45-3.2*s
        yz=[(y-37,high),(y-37,z-8),(y-23,z-30),(y-10,z-33),
            (y+13,z-33),(y+32,z-14),(y+33,z+28),(y+26,high)]
        plate(yz,a,5.8)
        cut(tube('pivot hole',[p+X*(a-x-1),p+X*(a-x+7)],7.8,BLACK,G,22))
    loft('return',[[(u,v,h) for v,h in
         ((y-37,z-8),(y-31,z-8),(y-31,k),(y-37,k))]
         for u,k in ((x-30,575.2),(x+30,568.9))],BLACK,G)
    cut(tube('window',[(x,y-44,z+58),(x,y-26,z+58)],13.8,BLACK,G,22))

def axle(p):
    from lc_frame import turn
    # Bolt head at the rear and captive threads at the forward ear.
    # Both eye axes run along the vehicle, including at the axle.
    x,y,z=p
    for s in (-1,1):
        a=x+(26 if s>0 else -32)
        plate([(y-35,z+24),(y-22,z-19),(y-12,z-30),(y+29,z-34),
               (y+44,z-19),(y+45,z+25),(y+28,z+36),(y-14,z+36)],a,6)
        cut(tube('pivot hole',[p+X*(a-x-1),p+X*(a-x+7)],9.2,BLACK,G,24))
        cut(tube('window',[p+X*(a-x-1)+Y*28,p+X*(a-x+7)+Y*28],8,BLACK,G,20))
    box('bridge',(x-29,y-13,z+30),(x+29,y+28,z+35),BLACK,G,.9)
    box('heel',(x-29,y+33,z-18),(x+29,y+38,z+18),BLACK,G,1.2)
    turn('threaded boss',p,-X,[(31.6,9),(31.6,16),(34,16),
         (34,13.2),(45,13.2),(45,9)],STEEL,6)
    # Shaped saddle on top of the axle tube with an open forward stem.
    # Keep the inside of the tube clear around the axle shaft.
    section=[(2889,367),(2891,399),(2874,422),(x-34,z+35),
             (x-27,z+32),(x-27,z-28),(x-56,z-32)]
    for yy in (y-16,y+34):
        prism('web',np.array(section),yy,yy+5,BLACK,G,1.2)
    for f in (-1,1):
        edge=[(2885,401),(2875,419),(x-26,z+35),(x-25,z+29)]
        if f<0:edge=[(2887,370),(2887,364),(x-27,z-32),(x-27,z-26)]
        prism('flange',np.array(edge),y-16,y+39,BLACK,G,1.2)
    cut(tube('access hole',[p-52*X-26*Y,p-52*X+62*Y],14,BLACK,G,20))

def eye(p):
    from lc_frame import turn
    turn('eye',p,X,[(-21,19),(-21,25),(-18.5,26),
         (18.5,26),(21,25),(21,19)],BLACK,32)
    turn('cushion',p,X,[(-22,10.9),(-22,18),(-20,18.8),
         (20,18.8),(22,18),(22,10.9)],RUBBER,30)
    turn('sleeve',p,X,[(-25.5,7.2),(-25.5,10.7),(25.5,10.7),(25.5,7.2)],STEEL,24)

def rod(j,ja):
    from lc_frame import turn
    d=ja-j
    u=d/np.linalg.norm(d)
    tube('tube',[j+u*21,ja-u*21],14.7,BLACK,G,22)
    turn('marking',j,u,[(116,14.65),(116,14.87),(164,14.87),(164,14.65)],DARK,22)
    for p,n in ((j,X),(ja,-X)):
        eye(p)
        turn('pin',p,n,[(-32,.1),(-32,6.86),(48,6.86),(50,5.8),(50,.1)],STEEL,22)
        turn('flange',p,n,[(-35,.1),(-35,13.2),(-34,15.6),(-32.45,15.6),(-32.45,.1)],STEEL,24)
        turn('bolt',p,n,[(-44,.1),(-44,10.5),(-42.5,12),(-34.6,12),(-34.6,.1)],STEEL,6)
    turn('washer',j,X,[(32,7.3),(32,15.8),(35,15.8),(35,7.3)],STEEL,24)
    turn('hexagon',j,X,[(35,7),(35,12),(46,12),(47,10.5),(47,7)],STEEL,6)
