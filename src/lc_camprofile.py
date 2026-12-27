"""Illustrated 2006 2UZ-FE flat-follower kinematics, units mm and degrees.

Valve event angles from NCF275U p.42, cam heights and lifter OD from
RM000000SLX004X. The assumed nose rise and take-up ramp are for animation.
A circular nose blends into the base circle. Its support in the follower
direction, less the running clearance, determines valve lift in the viewer.
"""
import math

TOTAL=8.2
BLEND=.11
SPRING_SEAT=45.
SPRING_STOP=80.
DURATION=(224.,229.)
START=(375.,134.)
LASH=(.20,.30)
HEIGHT=(42.66,42.68)
BUCKET_RADIUS=15.486


def coef(ex):
    c=math.cos(math.radians(DURATION[ex]*.25))
    k=2*BLEND*LASH[ex]/TOTAL
    t=.5*(k+math.sqrt(k*k+4*k*(1-c-.5*BLEND)))
    off=c-t
    gain=TOTAL/(1-off-.5*BLEND)
    return ((HEIGHT[ex]-TOTAL)*.5,off,gain)


def support(ex,a):
    r,off,gain=coef(ex)
    v=max(0.,math.cos(a)-off)
    z=min(1.,v/BLEND)
    return r+gain*(v-.5*BLEND if v>BLEND else v*z*.5),-gain*z*math.sin(a)


def lift(ex,fire,crank,advance=0.):
    t=(crank-fire-START[ex]-DURATION[ex]*.5+(0 if ex else advance))*.5
    return max(0.,support(ex,math.radians(t))[0]-coef(ex)[0]-LASH[ex])


def profile(ex):
    # Envelope of tangent half-planes. Sample densely through the short
    # blending arc where the follower traverses most of the lobe flank.
    r,off,gain=coef(ex)
    a,b=math.acos(off+BLEND),math.acos(off)
    def samples(start,end,n):
        return [start+(end-start)*i/n for i in range(n)]
    p=samples(0,a,13)+samples(a,b,19)+samples(b,math.pi,22)+[math.pi]
    result=[]
    for t in p+[-q for q in p[-2:0:-1]]:
        h,dh=support(ex,t)
        x=math.cos(t)
        y=math.sin(t)
        result.append((x*h-y*dh,y*h+x*dh))
    return result


def viewer():
    return [dict(base=coef(i)[0],off=coef(i)[1],gain=coef(i)[2],
                 ramp=BLEND,lash=LASH[i],start=START[i],span=DURATION[i],
                 spring=SPRING_STOP-SPRING_SEAT) for i in (0,1)]
