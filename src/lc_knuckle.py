"""UZJ100 steering knuckles. Illustrated spindle section and forged yoke.

The two tapers face down, with room behind both eyes for nuts and cotter
pins. RM0000018RY000X, RM0000018S0000X, RM0000018S1000X, RM0000018RX000X.
Form checked against 43201-60020 and 43202-60020. Contours and bush sizes
are estimates. Do not infer wheel alignment, tool sizes or press fits.
"""
import numpy as np
from lc_lib import part,cut,tube,loft,curve,lathe
from lc_frame import turn,rrect
from lc_mat import DARK,STEEL,BRASS,BLACK,RUBBER,mat
from lc_rig import HUB
G='Suspension'
A='Front suspension'
X=np.array([1.,0,0])
Y=np.array([0.,1,0])
Z=np.array([0.,0,1])
PAD=mat('Knuckle machined face',(142,141,139),.68,.48)
IRON=mat('Knuckle forging',(59,57,53),.49,.57)
def neck(kz):
    p=kz(690)
    # Along the wheel side of the upper eye, the forging curves around
    # the nut. Place the thick central rib on the inward-facing edge.
    h=[p+[0,11,0],p+[1,22,-1],p+[1,30.8,-14],(18,672,637),
       (12,687,599),(9,700,541),(7,714,487),(2,732,455),(0,735,433)]
    pts=curve(h,8)
    radii=[(20,10),(20,8.4),(18,8.05),(17,10),(18,13),
          (18,14.8),(19,16),(23,17),(28,16)]
    station=np.r_[0,np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    a,b=[np.interp(dist,station,x) for x in zip(*radii)]
    rings=[];crown=[];rim=[]
    for c,t,w,d in zip(pts,np.gradient(pts,axis=0),a,b):
        v=np.cross(X,t)
        v/=np.linalg.norm(v)
        u=np.cross(t,v)
        u/=np.linalg.norm(u)
        rings.append([c+s*u+j*v for s,j in rrect(-w,w,-d,d,7,3)])
        crown.append(c-v*(d-.4));rim.append(c+v*(d-.6))
    loft('knuckle neck',rings,IRON,G,mirror=True)
    for q in [crown,rim]:
        tube('forging ridge',q[2:-1],2.6,DARK,G,10,True,
             (.62,1.0),(1,0,0),transport=True)

def fork(kz):
    # One continuous arched fork with a broad window for the lower arm.
    # Keep the section orientation continuous around both bends.
    p=kz(225)
    for s in (-1,1):
        h=[(s*42,739,335),(s*61,740,313),(s*67,741,287),(s*63,741,251),
           p+[s*44,1,7],p+[s*31,0,1],p+[s*16,0,0]]
        rings=[];ridge=[];pts=curve(h,6)
        for i,(c,t) in enumerate(zip(pts,np.gradient(pts,axis=0))):
            v=np.cross(Y,t)
            v/=np.linalg.norm(v)
            u=np.cross(t,v);u/=np.linalg.norm(u)
            w=np.interp(i,[0,8,len(pts)-1],[16.45,14.7,17.2])
            d=np.interp(i,[0,7,len(pts)-3],[14.9,11.75,10.3])
            rings.append([c+j*u+k*v for j,k in rrect(-w,w,-d,d,5.6,3)])
            ridge.append(c+v*s*(d-.4))
        loft('knuckle fork',rings,IRON,G,mirror=True)
        tube('forging ridge',ridge,1.7,DARK,G,8,True,transport=True)
        q=np.array([s*46.,719.,323.])
        turn('stop face',q,Y,[(0,7),(0,13),(3,15),(14,15),(14,7)],PAD,22,True)
    # The pressed sleeve and the bronze thrust bush share the 40 mm
    # pilot. The 72-series knuckle seal sits outside the CV's shoulder.
    lathe('carrier',[(45,-18),(66,-18),(76,-13),(78,-9),(78,12),
           (72,17.9),(33,17.9),(33,5.95),(20.17,5.95),(20.17,-.34),
           (39,-.34),(39,-10.6),(45,-10.6),(45,-18)],
           DARK,(0,738,HUB),G,80,True)
    lathe('lip',[(45,719.5),(49,719.5),(50.6,720.2),
        (50.6,721),(45,721),(45,719.5)],PAD,(0,0,HUB),G,80,True)
    with part('Steering knuckle oil seal',A,'estimated',10,out=(0,-1,0),
              move='Front drive shaft #'):
        # 90316-72001. Two lips around the inboard end of the stub.
        lathe('seal',[(36.68,718.38),(37.34,718.38),(39.54,719.85),
              (44.22,719.85),(44.75,720.4),(44.75,726.8),(43.9,727.18),
              (42.42,727.18),(42.42,722.02),(39.55,722.02),
              (38.6,725.4),(38.65,730.35),(37.7,733.3),(36.54,733.3),
              (36.4,732.86),(37.7,728.8),(36.43,726.18),
              (37.98,724.22),(38.05,720.32),(36.68,718.38)],
              RUBBER,(0,0,HUB),G,80,True)
        lathe('spring',[(38.3,723.55),(39.02,724.18),(38.4,724.93),
              (37.83,724.2),(38.3,723.55)],STEEL,(0,0,HUB),G,64,True)
    with part('Steering knuckle bush',A,'estimated',7,out=(0,-1,0),
              move='Steering knuckle oil seal #'):
        # Shallow oil grooves on the inboard thrust face.
        lathe('bush',[(18.25,734.52),(27.1,734.52),(27.5,734.9),
            (27.5,737.52),(20,737.52),(20,742.12),(19.6,742.52),
            (17.75,742.52),(17.75,735.15),(18.25,734.52)],
            BRASS,(0,0,HUB),G,72,True)
        for i in range(4):
            ang=i*np.pi/2
            path=[(r*np.cos(ang+a),734.76,HUB+r*np.sin(ang+a))
                  for a,r in zip(np.linspace(.11,1.35,12),
                                 np.linspace(0,1,12)**1.82*7.5+19)]
            tube('oil groove',path,.31,DARK,G,8,True)
    with part('Steering knuckle needle bearing',A,'estimated',7,out=(0,-1,0),
              move='Steering knuckle bush #'):
        # BTM344017A (90364-33011), approx. 33.5 x 40 x 17. The outer
        # shaft provides the inner track. Roller count is illustrative.
        lathe('drawn cup',[(17.2,742.66),(19.52,742.66),
            (20,743.14),(20,759.14),(19.52,759.66),(17.2,759.66),
            (17.2,758.98),(19.32,758.98),(19.32,743.34),
            (17.2,743.34),(17.2,742.66)],PAD,(0,0,HUB),G,80,True)
        for y in (743.42,758.24):
            lathe('roller cage',[(17.68,y),(18.64,y),(18.64,y+.48),
                (17.68,y+.48),(17.68,y)],DARK,(0,0,HUB),G,64,True)
        for i in range(34):
            a=i*(2*np.pi/34)
            turn('needle',(17.94*np.cos(a),743.98,HUB+17.94*np.sin(a)),Y,
                [(0,.08),(0,.96),(.22,1.19),(13.94,1.19),(14.14,.96),(14.14,.08)],
                STEEL,10,True)
            a+=np.pi/34
            turn('cage rail',(18.22*np.cos(a),743.72,HUB+18.22*np.sin(a)),Y,
                [(0,.03),(0,.23),(14.72,.23),(14.72,.03)],DARK,6,True)

def eye(p,k,top):
    h,r,bore=(14,23.3,9.4) if top else (13,25.2,10.2)
    turn('taper eye',p,k,[(-h,bore-1.5),(-h,r-2.2),(-h+1.2,r),
          (h-2,r),(h,r-2),(h,bore),(h-2,bore-.2),(-h,bore-1.5)],IRON,32,True)
    for side in (1,-1):
        b=bore-.12 if side==1 else bore-1.3
        turn('machined land',p,k*side,[(h-.1,b),(h-.1,r-2),
              (h+.8,r-2.56),(h+.8,b)],PAD,30,True)
