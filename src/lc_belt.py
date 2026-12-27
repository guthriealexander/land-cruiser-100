"""Kinematic pitch path for the 2UZ-FE belt. Distances in mm.

The belt dimensions follow the TB298 / 211S8M34 listing for 13568-09070.
Layout and contact sides follow Toyota RM000000SLB004X. Roller diameters
are nominal replacement dimensions (FE26894 and FE26895). The small
offsets, centers and profiles are fitted estimates. Never use the drawing
for timing marks, installation, interference checks or machining.
"""
import math
T=math.tau
CZ=660.
CAM_Y=318.8*math.sqrt(.5)
CAM_Z=CZ+380.6*math.sqrt(.5)
PITCH=8.
COUNT=211
WIDTH=34.
LENGTH=COUNT*PITCH
GEAR=24
# Illustrative relationship between the locator and the four outer
# fasteners. Angular positions are not timing or setup marks.
PULLEY_HOLES=[(49.75*math.cos(a),49.75*math.sin(a))
              for a in (.68+j*T/4 for j in range(4))]
PULLEY_PIN=(0.,47.64)

def rear_plane(s):
    # The two stampings are handed and have different exposure in
    # Toyota US plate 117456. Local u is toward the valley.
    a=math.radians(-145 if s>0 else -48)
    return math.cos(a),math.sin(a)

def rear_point(s,u,v):
    co,si=rear_plane(s)
    return CAM_Y*s+u*co-v*si,CAM_Z+u*si+v*co

def rear_mounts(s):
    return [rear_point(s,u,v) for u,v in (
       ((83,-8),(22,67),(8,-70)) if s>0 else
       ((80,-14),(9,69),(13,-69)))]

SPROCKET=GEAR*PITCH/T
BACK=2.20
ROOT=.74
IDLER1=(-68.,CZ+91.,31.)
IDLER2=(62.5,CZ+94.5,33.)
PUMP_RADIUS=36.
BELT_FRONT=-330.
BELT_REAR=BELT_FRONT+WIDTH
def circles(h):
    return [(0.,CZ,SPROCKET,1),
        (*IDLER1[:2],IDLER1[2]+BACK,-1),
        (-CAM_Y,CAM_Z,2*SPROCKET,1),
        (0.,h,PUMP_RADIUS+BACK,-1),
        (CAM_Y,CAM_Z,2*SPROCKET,1),
        (*IDLER2[:2],IDLER2[2]+BACK,-1)]
def build(h):
    # Positive wraps are clockwise at the crank and cams as seen
    # from the grille. Negative wraps run on the smooth side.
    c=circles(h)
    angles=[]
    for a,b in zip(c,c[1:]+c[:1]):
        dy,dz=b[0]-a[0],b[1]-a[1]
        k=(a[2]*a[3]-b[2]*b[3])/math.hypot(dy,dz)
        if not abs(k)<1:raise ValueError('Overlapping roller positions')
        angles.append(math.atan2(dz,dy)+math.acos(k))
    segments=[]
    for i,(y,z,r,sign) in enumerate(c):
        start=angles[i-1]
        span=((-sign*(angles[i]-start))%T)*r
        if not 0<span<r*math.pi*1.4:raise ValueError('Wrong wrap')
        segments.append([span,y,z,start,r,sign])
        a=angles[i]
        b=c[(i+1)%len(c)]
        dy,dz=math.cos(a),math.sin(a)
        p,q=y+r*sign*dy,z+r*sign*dz
        l=math.hypot(b[0]+b[2]*b[3]*dy-p,b[1]+b[2]*b[3]*dz-q)
        segments.append([l,p,q,a,0,0])
    return segments
def length(rows):return sum(s[0] for s in rows)
# Constrain the approximate pump center to the available belt length,
# holding the two cam centerlines and crankshaft axis exactly fixed.
def close_loop():
    lo,hi=CZ+185,CZ+231
    if not length(build(lo))>LENGTH>length(build(hi)):raise ValueError('Pitch length')
    for _ in range(50):
        z=(lo+hi)*.5
        if length(build(z))>LENGTH:lo=z
        else:hi=z
    return (lo+hi)*.5
PUMP_Z=close_loop()
PATH=build(PUMP_Z)
def at(s,offset=0.):
    """Point and outward normal to the pitch line, arc length from crank."""
    s%=LENGTH
    for l,y,z,a,r,k in PATH:
        if s<=l+1e-8:
            if k:
                a-=k*s/r
                offset+=k*r
            else:
                y+=s*math.sin(a)
                z-=s*math.cos(a)
            ny=math.cos(a); nz=math.sin(a)
            return (y+offset*ny,z+offset*nz,ny,nz)
        s-=l
    raise ValueError(s)
def tooth(i):
    # angle at which a belt tooth center engages a sprocket groove
    arc,y,z,a,r,k=PATH[2*i]
    if k!=1:raise ValueError(i)
    s=length(PATH[:2*i])
    return a-(-s%PITCH)/r
if __name__=='__main__':
    assert len(PATH)==12 and abs(length(PATH)-LENGTH)<1e-7
    # Ensure the straight and arc pieces meet tangentially, including
    # the joint at distance zero. Check every tooth against all six drums.
    for i in range(12):
        s=length(PATH[:i])
        assert math.dist(at(s-1e-5),at(s+1e-5))<.000021
    for tooth_index in range(COUNT):
        for offset in (-3.6,0,BACK):
            pos=at(tooth_index*PITCH,offset)
            for y,z,r,k in circles(PUMP_Z):
                if k<0:assert math.dist(pos[:2],(y,z))>r-BACK-1e-5
    print('Belt pitch length',length(PATH),'teeth',COUNT,'width',WIDTH,'estimated pump z',round(PUMP_Z,2))
