"""Upper dash wiring carrier and split conduit.

LHD engine routing, EM0011U. Mounting and bends estimated from two
2006 US engine bays. Only GL/GR penetrate the outer sheet. The thicker
engine feed dives separately through EG to the right of the heater.
"""
import numpy as np
from lc_lib import box,loft,tube,bolt
from lc_frame import turn
from lc_mat import BLACK,RUBBER,STEEL,mat
from lc_bay_detail import plate

CENTER=(483,0,1198)
# Pass over the rear liquid tube, under the upper return of the dash panel.
LEFT=[(592,640,1021),(592,640,1124),(584,584,1156),
      (584,555,1165),(562,543,1169),(533,515,1163),
      (522,486,1171),(521,454,1196),(514,399,1198),
      (499,346,1195),(502,256,1190),(502,208,1187),
      (500,187,1187),(483,145,1198)]
RIGHT=[(483,-145,1198),(500,-187,1187),(502,-208,1187),
       (502,-274,1181),(503,-348,1181),(505,-419,1180),
       (505,-467,1181),(517,-516,1166),(592,-596,1136),
       (600,-604,1000),(590,-602,974)]
TAPE=mat('Engine bay split loom',(39,39,40),.04,.47)
WEB=mat('Molded harness channel',(37,37,39),.03,.43)
CLIP=mat('Channel fasteners',(118,117,110),.56,.42)
G='Wiring'

def ribs(pts,rad,lo,hi,pitch):
    d=np.r_[0.,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
    hi=min(d[-1]-6.,hi)
    if hi<=lo+pitch:return
    s=np.arange(lo,hi-pitch,pitch)[:,None]
    u=(s+pitch*np.array([0.,.17,.31,.60,.75,.87])).ravel()
    # Close the slit over the conduit. Each rib shares its base with
    # the next, without a stack of intersecting discs on the bends.
    q=np.stack([np.interp(u,d,p) for p in pts.T],axis=1)
    r=rad+np.tile([.18,.26,1.52,1.56,.32,.18],len(s))
    tube('corrugated sleeve',q,r,TAPE,G,16,transport=True)

def protect(key,p,r):
    p=np.asarray(p,float)
    if key=='EG':
        ribs(p,r,34,244,5.4)
        return
    s=1 if key=='GL' else -1
    q=p[::-1] if s>0 else p
    # Molded top and return lips. Keep the body ends clear of the
    # wiper gearbox on the right and the two refrigerant tubes at left.
    ribs(q,r,232,433 if s>0 else 510,5.1)
    ys=(.18,60,115,134,145,151,164,179,188,204,220)
    def section(y):
        x,z=[np.interp(y,[0,137,145,151,179,188,220],a) for a in
             ([483,483,483.8,485,497,500,502],[1198,1198,1197.6,1196.7,1189,1187,1187])]
        return [(x+dx,s*y,z+dz) for dx,dz in
                [(11,-9),(5,-12),(-5,-12),(-11,-9),(-13,-6),(-13,9),
                 (-10,12),(13,12),(13,8),(-8,8),(-10,6),
                 (-10,-5),(-5,-9),(4,-9),(9,-7)]]
    loft('loom protector',[section(y) for y in ys],WEB,G,sharp=25)
    for y,x,z in ((68,483,1198),(201,501.8,1187)):
        # Retaining saddle and spring tongue. The tab reaches the
        # factory cowl plane, below the hood seal and wiper tray.
        plate('band',(x-14,s*y,z),(3.2,12,24),RUBBER,1.)
        plate('clip',(x,s*y,z+13),(29,12,2.6),RUBBER,.8)
        profile=[(x+8,z+10),(x+17,z+10),(544,1203),(545,1220),
                 (548,1220),(548,1200),(x+19,z+7),(x+8,z+7)]
        loft('clip return',[[(u,s*y+d,w)for u,w in profile] for d in (-8,8)],WEB,G)
        plate('lock',(550,s*y,1210),(4.1,16,20),WEB,1.)
        turn('retainer',(544,s*y,1212),(-1,0,0),
             [(-1,.1),(-1,6.6),(.2,6.6),(1,5.7),(1,.1)],CLIP,16)
        bolt((543,s*y,1212),6,'x',-1,G,CLIP)
