"""VVT-i 2UZ-FE resin intake, US 2006 Land Cruiser.

RM0000018IW000X, RM0000018IT000X and RM0000018R8000X. See also
IH8MUD 1043138, p.5 for the flange, paired top runners and rail seats.
The eight long passages and ACIS shortcuts are illustrated in section.
Contours, ribs and diameters are estimates, unsuitable for fabrication.
"""
import math
import numpy as np
from lc_lib import (part,mesh,tube,pipe,box,loft,lathe_v,lathe_x,
                    curve,bolt,TOOLS)
from lc_mat import BLACK,DARK,STEEL,RUBBER,mat
from lc_engine import CYL,OFF,BK,Q,CZ,BOLT,ALU,PLASTIC,rr,cyl_x,G
from lc_frame import turn
from lc_shields import circle,outline
from lc_manifolds import side_plate
T=math.tau
X=np.array([1.,0,0])
Z=np.array([0.,0,1])
WEAR=mat('Intake joint lip',(47,48,49),.07,.48)
INSERT=mat('Intake collar metal',(135,138,141),.61,.37)
def drill(tool,*objs):
    """Local drill only. Ports in the plenum must not cut the adjacent duct."""
    tool.hide_render=True
    tool.name='cutter'
    TOOLS.append(tool)
    if 'pid' in tool:del tool['pid']
    for o in objs:
        m=o.modifiers.new('port','BOOLEAN')
        m.operation='DIFFERENCE'
        m.solver='EXACT'
        m.object=tool
        # Self-intersection handling is essential at the tight return bend.
        # Some Blender versions otherwise return an empty runner on drill 2.
        m.use_self=o.name.split('.')[0]=='runner'
def xs():
    return (CYL[0]-38.5,*((a+b)*.5 for a,b in zip(CYL,CYL[1:])),CYL[-1]+40.5)
def manifold_face(s):
    # Five seats on each bank. The two end studs stay with the head.
    # Sleeves are concentric with the bolt holes, outside the four ovals.
    holes=[circle(x,289,23.8,18.8,32) for x in CYL]
    rim=outline([(xs()[0]-10,270),(CYL[0]-30,262),(CYL[0]-24,250),
        (CYL[-1]+24,250),(CYL[-1]+30,262),(xs()[-1]+10,270),
        (xs()[-1]+10,311),(CYL[-1]+23,333),(CYL[0]-20,333),
        (xs()[0]+7,305),(xs()[0]-10,301)],7.6,7)
    holes.extend(circle(x,289,7.7,n=20) for x in xs())
    flange=side_plate(s,[rim,*holes],-121.2,-109,PLASTIC)
    for x in CYL:
        a=np.array([x+OFF[s],168*s,1012.])
        b=np.array([0,-.46*s,-.888])
        # Stepped injector socket, including the seat for the cushion.
        tool=turn('pocket',a,b,[(10,.1),(10,10.15),(57.55,10.15),
            (57.55,7.1),(77,7.1),(77,.1)],ALU,24)
        drill(tool,flange)
    d=np.array((0,-s*Q,Q))
    for i,x in enumerate(xs()):
        p=BK(s,x,289,-121.2)
        turn('bushing',p,d,[(-12,4.42),(-12,7.48),(.4,7.48),(.4,4.42),(-12,4.42)],INSERT,18)
        turn('washer',p,d,[(.4,4.24),(.4,9.1),(2,9.1),(2,4.24),(.4,4.24)],BOLT,18)
        if i in (0,4):
            turn('nut',p,d,[(2,4.2),(2,8.5),(9,8.5),(9,4.2),(2,4.2)],BOLT,6)
        else:
            turn('bolt',p,d,[(-17,.1),(-17,3.9),(3,3.9),(3,.1)],STEEL,14)
            turn('bolt head',p,d,[(2,.1),(2,8.5),(8,8.5),(9,7.4),(9,.1)],BOLT,6)
        for side in (-1,1):
            a=BK(s,x,268,-121.4)
            b=BK(s,x+side*18,277,-121.4)
            if i in (0,4) and (i==0)==(side<0):continue
            tube('bridge rib',[a,b],1.55,WEAR,G,7)
    # Small towers cast into the runner flanges support both fuel rails.
    for x in (CYL[0]+52.8,CYL[2]+52.8):
        p=np.array((x+OFF[s],s*168,1012.))
        q=BK(s,x,316,-112)
        tube('lower tower',[q,q+Z*12,p-Z*31],[14,12,11.7],PLASTIC,G,16)
        turn('collar',p,-Z,[(10.8,4.1),(10.8,9),(28.5,9.2),
               (32,11.4),(32,4.1),(10.8,4.1)],INSERT,18)
        turn('rail stud',p,Z,[(-34,.1),(-34,3.95),(24,3.95),(25,3),(25,.1)],STEEL,16)
def head_holes(s):
    d=np.array((0,-s*Q,Q))
    import lc_lib
    for x in xs():
        p=BK(s,x,289,-106.2)
        lc_lib.cut(tube('cutter',[p-d*12,p+d*6],4.15,ALU,G,14))
    for x in (xs()[0],xs()[-1]):
        p=BK(s,x,289,-106.2)
        turn('stud',p,d,[(-13,.1),(-13,3.95),(26,3.95),(27,2.8),(27,.1)],BOLT,16)
        for j in range(19,26,2):
            turn('stud thread',p,d,[(j,3.9),(j+.5,4.1),(j+1,3.9)],STEEL,12)
def runner(s,x,plenum):
    q=x+OFF[s]
    t=x-s*26.4
    wall=BK(s,x,289,-121.2)
    route=[wall,wall+[0,-s*8,8],
           (q,s*115,977),(.7*q+.3*t,s*115,1003),
           (.36*q+.64*t,s*106,1044),(t,s*86,1076),(t,s*54,1097),
           (t,s*21,1103),(t,0,1104),(t,-s*36,1101),
           (t,-s*75,1086),(t,-s*104,1057),(t,-s*113,1027),
           (t,-s*103,1009),(t,-s*84,1003),(t,-s*68,1003)]
    p=curve(route,8.2)
    # A tight ellipse at the head becomes round before the molded seam.
    # Refer the transverse axis to X so the section cannot twist.
    a=np.gradient(p,axis=0)
    a[0]=[0,-s*Q,Q]
    a[-1]=[0,s,0]
    a/=np.linalg.norm(a,axis=1)[:,None]
    v=np.cross(a,X)*s
    v/=np.linalg.norm(v,axis=1)[:,None]
    u=np.cross(v,a)*s
    w=np.linspace(0,T,24,endpoint=False)
    f=np.clip(np.arange(len(p))/7,0,1)
    r=np.where(np.arange(len(p))>=len(p)-5,19.3,22.15)
    rx=r+(1-f)*4.48
    ry=r-(1-f)*.70
    def skin(dr):
        return p[:,None,:]+((rx+dr)[:,None]*np.cos(w))[:,:,None]*u[:,None,:]+(
                 (ry+dr)[:,None]*np.sin(w))[:,:,None]*v[:,None,:]
    outer=skin(0)
    inner=skin(-2.85)
    duct=loft('runner',np.concatenate([outer,inner[::-1],outer[:1]]),PLASTIC,G,caps=False)
    # ACIS passage through the common chamber roof and the low side of
    # each runner. Locate each opening at the functional valve centre.
    drill(tube('cutout',[(t,0,1062),(t,0,1095)],19.65,PLASTIC,G,32),duct)
    drill(tube('cutout',[(t,-s*56,1003),(t,-s*91,1003)],16.5,PLASTIC,G,24),plenum)
    turn('socket seam',(t,-s*77,1003),(0,-s,0),[(-3,16.58),(-3,19.5),(3,20),(4,16.58),(-3,16.58)],PLASTIC,24)
    # Two peripheral raised weld beads and external stiffeners.
    for loc in (4,8,len(p)-9):
        t0=outer[loc]
        tube('joint',np.vstack((t0,t0[:1])),1.45,WEAR,G,7,transport=True)
    top=np.where(p[:,2]>1049)[0]
    for k in (-1,1):
        points=p[top]+u[top]*k*10.9+v[top]*19.3
        tube('rib',points,1.94,WEAR,G,7,transport=True)
    # Lower injector bore in the outside of each inlet branch.
    q=np.array([q,168*s,1012.])
    d=np.array((0,-.46*s,-.888))
    turn('port',q,d,[(45,10),(45,12.7),(51,13.1),(58,11.8),
        (60.1,10.4),(60.1,6.8),(57.5,6.8),(57.5,10),(45,10)],PLASTIC,22)
    # Preserve the metal injector tip and its own insulator.
    drill(turn('pocket',q,d,[(30,.1),(30,10.2),(57.5,10.2),(57.5,7.1),
         (73,7.1),(73,.1)],ALU,24),duct)
def plenum():
    chamber=loft('chamber',[[(x,y*e,CZ+370+(z-370)*e) for y,z in rr(-78,78,326,414,27)]
        for x,e in ((-236,.67),(-232,.88),(-222,1),(176,1),(188,.94),(192,.62))],PLASTIC,G)
    drill(loft('cutter',[[(x,y*e,CZ+370+(z-370)*e) for y,z in rr(-74,74,330,410,23)]
              for x,e in ((-229,.87),(-218,1),(172,1),(187,.87))],PLASTIC,G),chamber)
    neck=loft('neck',[[(x,48*e*math.cos(w),CZ+z0+48*e*math.sin(w))
               for w in np.linspace(0,T,40,endpoint=False)] for x,e,z0 in
               ((-220,.88,380),(-238,1,394),(-242,1.02,394))],PLASTIC,G)
    flange=box('flange',(-242,-54,CZ+340),(-236,54,CZ+448),PLASTIC,G,5)
    drill(cyl_x('cutter',0,CZ+394,-250,-209,39,ALU,40),neck,flange,chamber)
    # Cut all eight short paths first, in longitudinal order. Mixing
    # roof and side bores into the same modifier sequence could silently
    # leave a web across the sixth opening. check_acis exercises each one.
    import lc_acis
    for x in lc_acis.AXES:
        drill(tube('bypass',[(x,0,1063),(x,0,1094)],19.82,PLASTIC,G,36),chamber)
    # A continuous relief over the plenum supports the shaft bushings.
    drill(tube('spindle recess',[(-205,0,1077),(170,0,1077)],4.82,PLASTIC,G,26),chamber)
    for s in (1,-1):
        manifold_face(s)
        for x in CYL:runner(s,x,chamber)
    # Grid ribs on the bottom of the molded plenum.
    for x in np.linspace(-164,152,7):
        tube('rib',[(x,-57,989),(x,-46,986),(x,46,986),(x,57,989)],1.9,WEAR,G,7)
        lathe_v('molding pad',(x,0,985),[(.1,-1),(7,-1),(7,1),(.1,1)],WEAR,G,14)
    for y in (-42,0,42):
        tube('rib',[(-215,y,987),(-190,y,986),(176,y,986)],1.88,WEAR,G,7)
    for sign in (-1,1):
        for x in np.linspace(-190,126,7):
            tube('brace',[(x,0,986),(x+48,sign*43,986)],1.5,WEAR,G,6)
    support=tube('shaft support',[(186,0,1072),(186,0,1062)],5.6,PLASTIC,G,16)
    drill(tube('bearing recess',[(176.13,0,1077),(208,0,1077)],7.57,PLASTIC,G,30),chamber,support)
    lc_acis.attachment()
