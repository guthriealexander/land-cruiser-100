"""Front and rear sway bars, U.S. 2006 UZJ100 with AHC.

RM0010U AEB/AEC and AET/AEU show the joint stacks, bracket types
and locking hardware. Dimensions and weld shapes are estimates.
Do not identify replacement bushings by measuring this illustration.
"""
import math
import numpy as np
from lc_lib import part, tube, curve, loft, box, prism
from lc_mat import BLACK, RUBBER, STEEL, SATIN, mat
from lc_frame import turn
from lc_mounts import trim
from lc_rig import HP

G='Suspension'
X,Y,Z=np.eye(3)
METAL=mat('Stabilizer satin coating',(62,61,58),.52,.53)
STRAP=mat('Stabilizer bracket coating',(40,43,42),.48,.45)
LOCK=mat('Stabilizer bolt thread patch',(117,64,51),.12,.69)

def axes(front):
    # The front clamping surface follows the rise of the frame rail.
    # The rear straps sit on the aft face of the axle.
    if front:
        u=X-.254*Z
        u/=np.linalg.norm(u)
        return HP['sbx']+Y*414,u,np.cross(Y,u)
    return HP['rbx']+Y*495,Z,X

def sheet(name,o,u,v,outline,a,b,material=STRAP,bvl=.55,both=True):
    return prism(name,np.array(outline),a,b,material,G,bvl,both,
             lambda x,y,z:o+np.outer(x,u)+np.outer(y,v)+np.outer(z,np.cross(u,v)))

def hole(items,c,d,r,half,both=True):
    tool=tube('piercing',[c-half*d,c+half*d],r,BLACK,G,24,both)
    trim(items if both else [items],tool if both else [tool])

def bolt(p,d,r=4,length=3,coating=False):
    # p is the seat plane and d points out of the joint.
    turn('shank',p,d,[(-length,.1),(-length,r-.28),(.11,r-.28),(.11,.1)],STEEL,18,True)
    turn('flange',p,d,[(0,.1),(0,r*2.07),(.6,r*2.23),(1.55,r*2.07),(2,r*1.78),(2,.1)],SATIN,24,True)
    turn('bolt',p,d,[(1.73,.1),(1.73,r*1.9),(r*1.54,r*1.9),(r*1.69,r*1.63),
                       (r*1.69,.1)],STEEL,6,True)
    if coating:
        turn('locking patch',p,d,[(-length,r-.4),(-length,r-.12),(-length+2,r-.12),
             (-length+2,r-.4)],LOCK,16,True)

def front_tabs():
    p=HP['sbl']
    shape=[(-18,-66),(18,-66),(18,4),(14,12),(8,16),(-8,16),(-14,12),(-18,4)]
    for sign in (-1,1):
        a,b=sorted((18*sign,23*sign))
        tabs=sheet('link ear',p,Y,Z,shape,a,b,BLACK,1.1)
        hole(tabs,p+20.5*sign*X,X,5.9,5)
    turn('threaded boss',p,X,[(-30,5.38),(-30,9.6),(-23,9.6),(-23,5.38)],METAL,20,True)

def rear_seat(sign):
    # Welded pad for the two horizontal strap bolts. Apertures in the
    # gussets and pad are visible with the rear strap removed.
    p,u,v=axes(False)
    o=p*[1,sign,1]
    face=[(-42,-12),(-39,-16),(39,-16),(42,-12),(42,12),(39,16),(-39,16),(-42,12)]
    pad=sheet('axle pad',o,Z,Y,face,18.4,23.1,BLACK,1.1,False)
    for s in (-1,1):
        hole(pad,o+s*31*Z-21*X,X,4.3,6,False)
    for s in (-1,1):
        web=[(-124,12),(-29,-39),(-22,-39),(-22,38),(-65,49),(-109,57),(-117,31)]
        rib=sheet('support web',o,X,Z,web,*sorted((s*10,s*14.3)),BLACK,.9,False)
        hole(rib,o+s*12*Y-X*55+Z*15,Y,11.4,6,False)

def saddle(front):
    p,u,v=axes(front)
    bore=13.54 if front else 11.82
    outside=21.6 if front else 18.65
    half=20.7 if front else 18.9
    depth=23.2 if front else 18.2
    pitch=34 if front else 31
    b=outside+.24
    # Split D-shaped cushion. A narrow cut joins the hole to the side.
    for y0,y1,R in ((-half,-half+2.4,outside+1.18),(-half+2.4,half-2.4,outside),
                    (half-2.4,half,outside+1.18)):
        profile=[(R,-.66),(R,0)]
        profile.extend((R*math.cos(h),R*math.sin(h)) for h in np.linspace(0,math.pi,29)[1:])
        profile.extend([(-R,1-depth),(1-R,-depth),(R-1,-depth),(R,1-depth),(R,-1.14)])
        profile.extend((bore*math.cos(h),bore*math.sin(h))
                         for h in np.linspace(-.088,-2*math.pi-.045,45))
        sheet('split D cushion',p,u,v,profile,y0,y1,RUBBER,.16)
    # One-piece U stamping with paired, pierced feet.
    foot=depth-.18
    thick=3.15
    plan=[(pitch+9,-foot),(b+2,-foot),(b,2-foot),(b,0)]
    plan.extend((b*math.cos(h),b*math.sin(h))for h in np.linspace(0,math.pi,28)[1:])
    plan.extend([(-b,2-foot),(-b-2,-foot),(-pitch-9,-foot),(-pitch-9,thick-foot),
        (-b-4,thick-foot),(-b-thick,thick+1-foot),(-b-thick,0)])
    plan.extend(((b+thick)*math.cos(h),(b+thick)*math.sin(h))
               for h in np.linspace(math.pi,0,28)[1:])
    plan.extend([(b+thick,thick+1-foot),(b+4,thick-foot),(pitch+9,thick-foot)])
    width=half-2.65
    bracket=sheet('saddle',p,u,v,plan,-width,width,STRAP,.8)
    if front:
        # One tab of 48824-60100 / 60110 has a welded nut. Extend its
        # land inboard of the frame for the bolt entering from above.
        base=sheet('rail seat',p,u,v,[(-44,-30.51),(44,-30.51),(44,-23.36),(-44,-23.36)],
                   -17.8,17.8,BLACK,1.)
        tab=sheet('return tab',p,u,v,[(-43,-foot),(-24,-foot),
                (-24,thick-foot),(-43,thick-foot)],-38.3,-16,STRAP,.66)
        land=sheet('rail ear',p,u,v,[(-44,-30.51),(-23,-30.51),
                (-23,-23.36),(-44,-23.36)],-38.3,-16.5,BLACK,.85)
        rolled=[p+Y*17.6+u*(b+thick)*math.cos(a)+v*(b+thick)*math.sin(a)
                for a in np.linspace(0,math.pi,24)]
        tube('rolled edge',[rolled[0]-v*16,*rolled,rolled[-1]-v*16],
             1.66,STRAP,G,8,True,transport=True)
    for sign in (-1,1):
        center=p+u*sign*pitch
        if front and sign<0:
            center=center-28*Y
            hole(tab,center-v*foot,v,4.45,6)
            hole(land,center-v*26,v,4.45,6)
            turn('welded hex',center,v,[(-19.86,4.82),(-19.86,7.8),
                 (-13.35,7.8),(-13.35,4.82)],STRAP,6,True)
            bolt(center-v*30.62,-v,length=19.65,coating=True)
            continue
        hole(bracket,center-v*foot,v,4.45,6)
        if front:hole(base,center-v*26,v,4.45,6)
        bolt(center+v*(thick-foot+.1),v,length=10.42 if front else 7.58,coating=front)

def bar(front):
    if front:
        path=[(106.6,546,442),(124,546,441),(151,532,424),
              (204,494,401),(250,465,389),(282,456,385),(297,447,385),(300,437,385)]
        rad,eye,axis,inside,outer,t=13.25,HP['sbu'],Z,6.32,18.7,8.35
    else:
        path=[(2613.5,607,338),(2635,607,329),(2720,604,294),(2775,602,284),
              (2794,605,282),(2818,618,281),(2842,618,281),(2872,615,285),(2930,602,298),(2978,578,324),
              (2995,540,335),(2995,520,335)]
        rad,eye,axis,inside,outer,t=11.5,HP['rb'],Y,10.42,17.25,10.4
    end=curve(path,4.1)
    run=np.vstack((end,end[::-1]*[1,-1,1]))
    size=np.minimum(rad,(6.15 if front else 8.2)+np.maximum(0,run[:,0]-path[0][0])*.29)
    tube('bar',run,size,METAL,G,24,transport=True)
    # Flattened and pierced ends. The crossbar itself stays straight
    # through the two bushes so it can rotate about its true axis.
    for s in (-1,1):
        turn('eye',eye*[1,s,1],axis,[(-t,inside),(-t,outer-1.1),(1-t,outer),
             (t-1,outer),(t,outer-1.1),(t,inside)],METAL,32)

def link_top(p,front):
    inner=8.48 if front else 3.68
    h=20.75 if front else 17.85
    size=16.6 if front else 15.7
    for s in (-1,1):
        axis=Z*s
        turn('cushion',p,axis,[(inner,5.17),(inner,size-.82),(inner+1.4,size),
             (h-1.4,size),(h,size-1.1),(h,5.17)],RUBBER,28,True)
        turn('dished retainer',p,axis,[(h+.05,5.24),(h+.05,15.96),
             (h-1.25,17.4),(h-1.25,18.55),(h+.3,18.55),
             (h+2,16),(h+2,5.24)],STEEL,28,True)
    if not front:
        turn('third retainer',p,-Z,[(h+2.1,5.22),(h+2.1,17),(h+3.75,17),(h+3.75,5.22)],STEEL,28,True)
    tip=h+2.14
    turn('nut',p,Z,[(tip,5.75),(tip,9.5),(tip+7.75,9.5),(tip+8.7,8.33),
            (tip+8.7,5.75)],SATIN,6,True)
    start=-61 if front else -118
    collar=-h-(2.14 if front else 3.91)
    stop=tip+(13 if front else 10.72)
    turn('link stem',p,Z,[(start,.1),(start,7.43),(collar-3,7.43),
         (collar-2,8.45),(collar,8.45),(collar,4.81),(stop,4.81),(stop,.1)],METAL,26,True)

def front_link():
    p=HP['sbl']
    turn('link eye',p,X,[(-15,13),(-15,16.94),(15,16.94),(15,13)],METAL,26,True)
    turn('pressed rubber',p,X,[(-16,8.5),(-16,12.89),(16,12.89),(16,8.5)],RUBBER,26,True)
    turn('collar',p,X,[(-17.85,5.32),(-17.85,8.3),(17.85,8.3),(17.85,5.32)],STEEL,26,True)
    bolt(p+23.14*X,X,5.2,54.2)
    link_top(HP['sbu'],True)

def rear_link():
    p=HP['rb']
    # The rear link has a fork and through bolt at the bottom. Its
    # rubber insert and center collar press into the bar eye.
    turn('pressed rubber',p,Y,[(-12.35,7.91),(-12.35,10.18),(12.35,10.18),(12.35,7.91)],RUBBER,32,True)
    turn('collar',p,Y,[(-13.1,5.12),(-13.1,7.76),(13.1,7.76),(13.1,5.12)],STEEL,24,True)
    for s in (-1,1):
        fork=sheet('lower yoke',p,X,Z,[(-13,-6),(-6,-13),(6,-13),(13,-6),
                (13,29),(10,35),(-10,35),(-13,29)],*sorted((s*13.3,s*17.8)),METAL,1.35)
        hole(fork,p+s*15*Y,Y,5.46,5)
    box('yoke bridge',p+[-10,-17.7,29],p+[10,17.7,35],METAL,G,1.4,True)
    bolt(p+17.94*Y,Y,4.96,45.75)
    turn('retaining hex',p,-Y,[(17.98,5.59),(17.98,9.68),(25.95,9.68),(25.95,5.59)],STEEL,6,True)
    link_top(HP['rbu'],False)

def rear_cap():
    # Upper link bracket with independent underside and side attachments.
    p=HP['rbu']
    plate=box('shelf',p+[-21,-20,-3.5],p+[27,23,3.5],STRAP,G,1.48,True)
    hole(plate,p,Z,6.4,6)
    upright=box('side flange',p+[-21,24.98,-3.5],p+[24,29.6,70],STRAP,G,1.5,True)
    box('bend',p+[-20,18,-3.5],p+[24,27,3.5],STRAP,G,.85,True)
    hole(upright,p+Y*27+Z*52,Y,4.4,6)
    bolt(p+Y*29.72+Z*52,Y,length=4.75)
    sheet('rib',p,X,Z,[(19.6,-3.5),(26,-3.5),(26,39),(19.6,35)],-21,18,STRAP,.92)
    ramp=np.array([(18,36),(43,45.78),(43,50.18),(18,40.36)])
    base=sheet('lower flange',p,X,Z,ramp,-15,15,STRAP,.8)
    axis=(.392*X-Z)/math.sqrt(1+.392**2)
    head=p+31*X+40.86*Z
    hole(base,head,axis,4.45,9)
    bolt(head,axis,length=4.14)

def front():
    a='Front suspension'
    with part('Front stabilizer bar',a,'traced',25,'4 bracket bolts',out=(1,0,0)):bar(True)
    with part('Front stabilizer bar bracket',a,'traced',25,'2 bolts',out=(0,0,-1)):saddle(True)
    with part('Front stabilizer link',a,'traced',20,'nut above, bolt below',out=(0,1,0)):front_link()

def rear():
    a='Rear suspension'
    with part('Rear stabilizer bar',a,'traced',30,'4 bracket bolts',out=(1,0,0)):bar(False)
    with part('Rear stabilizer bar bracket',a,'traced',30,'2 bolts',out=(1,0,0)):saddle(False)
    with part('Rear stabilizer link',a,'traced',25,'nut above, bolt below',out=(0,1,0)):rear_link()
    with part('Rear stabilizer link bracket',a,'traced',25,'2 bolts',out=(0,0,-1)):rear_cap()

