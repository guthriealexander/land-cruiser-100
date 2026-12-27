"""Lower front arm, two bushes and torque arm interface.

BRM080E DI-9 B and D retain the measured pivots. Toyota 480625G and
RM000001AE8000X show the forward bushing in the arm and the aft bush
in the frame. The short 90105-16062 must already be in the arm when
the trunnion closes. No pivot torque is inferred from this model.
"""
import math
import numpy as np
from lc_lib import loft,part,tube,cut
from lc_mat import BLACK,STEEL,RUBBER,DARK
from lc_frame import turn,rrect
from lc_rig import HP,AX
from lc_points import drop
from lc_panels import fillet

G='Suspension'
A='Front suspension'
B=HP['a']
D=HP['b']
Z=np.array([0.,0.,1.])
X=np.array([1.,0.,0.])
Y=np.array([0.,1.,0.])
U=np.cross(Z,AX)
U/=np.linalg.norm(U)
V=np.cross(AX,U)
TAU=math.tau
SHORT=(-43.8,-15)
LONG=(47.,-5.3)
def at(p,t,u=0,v=0,raw=False):
    q=p+t*AX+u*U+v*V
    if raw:q=q+Z*drop(q[0])
    return q

def ring(radius,center=(0,0),segments=36):
    return [(center[0]+radius*math.cos(a),center[1]+radius*math.sin(a))
            for a in np.linspace(0,TAU,segments,endpoint=False)]

def plate(name,p,uv,t0,t1,holes,col=BLACK,raw=False):
    rows=loft(name,[[at(p,t,u,v,raw) for u,v in uv]for t in (t0,t1)],col,G,mirror=True)
    for u,v,r in holes:
        drill=loft('passage',[[at(p,t,i,j,raw)for i,j in ring(r,(u,v),24)]
                   for t in (t0-2,t1+2)],col,G,mirror=True)
        for tool in drill:cut(tool,targets=rows)
    return rows

def sleeve(name,p,profile,col=BLACK,n=32,raw=False):
    if not raw:return turn(name,p,AX,profile,col,n,True)
    rows=[[at(p,t,u,v,True)for u,v in ring(r,segments=n)]for t,r in profile]
    return loft(name,rows+rows[:1],col,G,caps=False,mirror=True)

def lower_bracket():
    # Front pivot. The two stamped ears wrap over the bush, leaving
    # the outward-facing mouth open for the control arm.
    uv=fillet(np.array([(-28,44),(-28,-14),(-14,-27),(11,-27),
                         (26,-12),(26,44)]),5,4)
    for t0,t1 in ((-43.7,-37.75),(37.75,43.7)):
        plate('frame ear',B,uv,t0,t1,[(0,0,10)],raw=True)
    sleeve('front land',B,[(-45.4,10),(-45.4,20),(-43.55,20),(-43.55,10)],raw=True)
    sleeve('back land',B,[(43.55,10),(43.55,19.5),(45.4,19.5),(45.4,10)],raw=True)
    points=[(-44,-27),(-40,19),(27,24),(45,22),(99,12),(105,-16),(99,-27)]
    def saddle(t,u,h):
        q=at(B,t,u)
        q[2]=B[2]+drop(B[0])+h
        return q
    loft('saddle',[[saddle(t,u,h)for t,u in points]for h in (39.3,49.56)],BLACK,G,mirror=True)
    for t0,t1 in ((-42,-38),(38,42)):
        plate('gusset',B,[(-28,-13),(-24,-13),(-24,42),(-28,42)],t0,t1,[],raw=True)

def rear_bracket():
    # Diameter 48 entry through the frame at DI-9 D.
    sleeve('bush housing',D,[(-20,24),(-20,29.55),(-17,31),(15,31),
           (18.1,29.5),(18.1,24)],raw=True)
    for t in (-19,12.5):
        uv=fillet(np.array([(-30,8),(-30,79),(22,82),(26,65),
                            (27,18),(17,5),(-17,0)]),3,3)
        plate('bush stay',D,uv,t,t+5.5,[(0,0,24)],raw=True)
    plate('bridge',D,[(-22,62),(14,58),(18,122),(-21,122)],-68,-16,[],raw=True)

def lower_bushes():
    # No.1 comes out on the forward face of the arm. No.2 is
    # installed in the aft frame socket with an indexed cap.
    with part('Front lower arm bushing No.1',A,'estimated',15,'press fit',out=-AX):
        sleeve('outer sleeve',B,[(-34,26),(-34,30.2),(-31.6,30.2),(-31.18,25.7),
               (29,25.7),(30,24),(30,23),(-32.4,23),(-32.4,26)],STEEL)
        sleeve('elastomer',B,[(-35,13.98),(-35,22.6),(-33.1,25),(-32,22.78),
               (29.4,22.78),(30,24.1),(32,24.1),(32,13.98)],RUBBER)
        sleeve('inner sleeve',B,[(-37.39,9.45),(-37.39,13.7),(37.39,13.7),(37.39,9.45)],STEEL)
        sleeve('retaining face',B,[(32.15,13.8),(32.15,23.5),(34.2,23.5),(34.2,13.8)],STEEL)
    with part('Front lower arm bushing No.2',A,'estimated',15,'press fit',out=AX):
        sleeve('inner sleeve',D,[(-32.32,9.32),(-32.32,13.9),(32.32,13.9),(32.32,9.32)],STEEL)
        sleeve('outer sleeve',D,[(-25.1,20.6),(-25.1,23.4),(18.45,23.4),
              (18.45,28),(21.6,28),(21.6,20.6)],STEEL)
        sleeve('elastomer',D,[(-26,14.05),(-26,20.45),(22,20.45),
              (22,24.4),(27,24.4),(29,20),(29,14.05)],RUBBER)
        sleeve('stopper',D,[(-30.3,14.3),(-30.3,26),(-28,29),(-20.35,29),
              (-20.35,26.9),(-26.33,26.9),(-28.4,25),(-28.4,14.3)],BLACK)
        for u in (-16.4,16.4):
            plate('lock key',D,[(u-2,-2),(u+2,-2),(u+2,2),(u-2,2)],-31,-26,[],STEEL)
        for t,sgn in ((-32.32,1),(32.32,-1)):
            for i in range(38):
                a=i*TAU/38
                p=[at(D,t+sgn*v,r*math.cos(a+u),r*math.sin(a+u))
                   for r in (9.86,13.15)for u,v in ((-.016,.2),(.016,.2),(0,-.1))]
                loft('serration',[p[:3],p[3:]],DARK,G,mirror=True)

def fastener(o,d,head,land,r,af,body=True,nut=True):
    # Locations measured along d. The head and shank stay on the body
    # that withdraws with that fastener.
    P=lambda n,profile,seg:turn(n,o,d,profile,STEEL,seg,True)
    if body:
        P('bolt',[(head-10.7,.1),(head-10.7,af*.5),(head-9.4,af*.576),
                  (head-1.95,af*.576),(head-1.95,.1)],6)
        P('shank',[(head-2.12,.1),(head-2.12,af*.656),(head,af*.656),
          (head,r),(land+15,r),(land+16.25,r-1.1),(land+16.25,.1)],24)
    if nut:
        bore=(r+.34)/math.cos(math.pi/6)
        P('nut',[(land+1.56,bore),(land+1.56,af*.575),
                 (land+11,af*.575),(land+12.2,af*.51),(land+12.2,bore)],6)
        P('flange',[(land,r+.25),(land,af*.68),(land+2,af*.68),(land+2,r+.25)],24)
        if body:
            for t in (land+12.6,land+14.2):
                P('thread',[(t,r-.15),(t+.49,r+.28),(t+.77,r-.15)],22)

def pivot_stacks():
    sleeve('arm eye',B,[(-30.72,26.06),(-30.72,30.4),(-29,31.7),
             (29.4,31.7),(31.35,30),(31.35,26.06)])
    with part('Lower arm pivot bolt, front',A,'estimated',15,'Bolt and flange nut',out=-AX):
        fastener(B,AX,-45.75,45.75,8.87,26)
    # Rear pivot. Front cheek is shorter. The two outer fasteners
    # differ in length, and the pivot passes through the middle.
    fore=[(-19,-6),(-15,-15),(6,-27),(41,-35),(64,-32),
          (73,-21),(70,19),(56,21),(35,14),(9,17),(-11,15)]
    aft=[(-58,-8),(-55,-22),(-43,-32),(-16,-33),(47,-34),(68,-29),
         (71,-21),(71,17),(48,24),(15,22),(-21,16),(-45,6)]
    for profile,t0,t1,extra in [(fore,-38.6,-32.72,[]),(aft,32.72,38.6,[(*SHORT,8.6)])]:
        plate('pivot ear',D,fillet(np.array(profile),4.2,4),t0,t1,
              [(0,0,9.6),(*LONG,8.6),*extra])
    with part('Lower arm pivot bolt, rear',A,'estimated',15,'Bolt and flange nut',out=AX):
        fastener(D,-AX,-38.78,38.78,8.87,26)
    sleeve('cross tube',at(D,0,*LONG),[(-32.92,8.65),(-32.92,13.25),
           (32.92,13.25),(32.92,8.65)])
    fastener(at(D,0,*SHORT),AX,32.53,65.7,7.9,22,nut=False)

def torque_fasteners():
    with part('Torsion bar torque arm bolt',A,'estimated',15,
              'Long bolt through arm. Leave the short bolt in place.',out=-AX):
        fastener(at(D,0,*LONG),AX,-38.78,65.7,7.9,22,nut=False)
    with part('Torsion bar torque arm nuts',A,'estimated',15,
              'Two flange nuts. Remove the unloaded spring first.','225',out=AX):
        fastener(at(D,0,*LONG),AX,-38.78,65.7,7.9,22,body=False)
        fastener(at(D,0,*SHORT),AX,32.53,65.7,7.9,22,body=False)

def stamping():
    # Keep a crowned top wall and an outer lip around the stamped
    # legs. Their three-dimensional paths are estimated from the arm.
    def skin(n,rows):
        face=[]
        for x,y,z,w,h in rows:
            profile=[(-1,-.5),(-.97,-.84),(-.75,-1),(.75,-1),(.97,-.84),(1,-.5),
                     (.96,.62),(.80,.95),(.44,1),(0,1.03),(-.44,1),(-.80,.95),(-.96,.62)]
            face.append([(x+w*a,y,z+h*b) for a,b in profile])
        loft(n,face,BLACK,G,mirror=True)
    def rolled(x,y,z,h):
        return [(x+h*(i-1.6),y,z+j+3)for i,j in rrect(-5,5,-1.8,1.8,1.4,2)]
    rows=[(-205,315,298,24,18),(-171,350,289,30,23),(-142,424,283,35,26),
          (-104,490,272,45,26),(-88,547,267,45,25),(-61,610,263,48,22),
          (-28,670,265,39,19),(-10,699,268,30,13)]
    back=[(189,383,310,33,19),(157,437,301,46,27),(120,492,288,50,28),
          (92,546,278,48,27),(64,607,270,54,24),(26,669,268,42,19),(1,700,270,30,14)]
    for name,leg in [('forward',rows),('rear',back)]:
        skin(name+' leaf',leg)
        for side in (-1,1):
            path=[rolled(x+side*.91*w,y,z,side)for x,y,z,w,h in leg]
            loft('folded seam',path,BLACK,G,mirror=True)
    for o,t0,t1,r in [(B,-39,39,30.6),(at(D,0,*LONG),-90,68,11.4),
                      (at(D,0,*LONG),-87,-38.1,15.6),(at(D,0,*LONG),38.4,76,26)]:
        for tool in tube('passage',[at(o,t0),at(o,t1)],r,BLACK,G,32,True):
            cut(tool)
    skin('pressing',[(4,478,270,69,11),(-1,509,270,67,18),(0,576,269,66,20),
                   (0,635,267,53,20),(-3,675,266,43,19),(-6,694,267,32,15)])
    # Slightly domed stamping between the links and the socket.
    turn('crown',(0,619,284),Z,[(-6,.1),(-6,43),(0,43),(9,37),
         (15,26),(17,16),(17.5,.1)],BLACK,32,True)
    # An access hole in each stamped leaf.
    for x,y,r in [(-146,410,12),(159,444,13)]:
        for tool in tube('clearance',[(x,y,213),(x,y,349)],r,BLACK,G,28,True):
            cut(tool)
    # Close off the stamping below the sway link tabs.
    skin('land',[(93,524,299,26,9),(91,564,298,29,12)])
    # Rounded, nearly flush cap surrounding the ball socket.
    bl=HP['bl']
    k=HP['bu']-bl
    k/=np.linalg.norm(k)
    turn('socket skirt',bl,k,[(-9,24.6),(-9,29.1),(-6,31.1),
            (10,30),(13.5,27.6),(13.5,22.7),(-9.3,22.7),(-9.3,24.6)],BLACK,32,True)
    turn('socket cover',bl,k,[(15.5,.1),(15.5,20.8),(17,21.4),(19,21.5),
            (20,20.1),(20,.1)],STEEL,32,True)

