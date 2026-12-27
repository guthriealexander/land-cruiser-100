"""Wheel-speed sensor harness transitions, U.S. 2006 UZJ100.

RM000001B2J000X Fig. 1 locates the connector on the engine side of the
LH apron. See also RM000001B2H000X and EM0011U 2UZFEL-P1 and ABS 4.
Rear 2P couplers follow RM000001B2F000X and EM0011U ABS 3.
The aperture, flexible protector and hardware positions are inferred.
They are not drilling dimensions, routing instructions or a parts list.
"""
import math
import numpy as np
from lc_frame import rrect,turn
from lc_lib import curve,loft,mesh,triangulate,tube
from lc_mat import BLACK,BRASS,DARK,RUBBER,STEEL,mat
import lc_connectors as plugs

G='Brakes'
X,Y,Z=np.eye(3)
AX,AZ=206.,779.
BORE=12.4
TOP=np.array([175.,516.,912.])
REAR=np.array([2892.,540.,611.])
NODES={'SFL':tuple(TOP),'SFR':tuple(TOP*[1,-1,1]),
       'SRL':tuple(REAR),'SRR':tuple(REAR*[1,-1,1])}
MATES={'SFL':('A12',17.4,15.6,{2:'R',4:'G'}),
       'SFR':('A13',18.8,11.4,{1:'L',2:'P'}),
       'SRL':('A35',18.7,12.3,{1:'R',2:'G'}),
       'SRR':('A36',18.7,12.3,{1:'B',2:'W'})}
SENSOR=[(182,568,749),(196,570,767),(206,572,779),
        (206,561,779),(206,550,779),(206,532,779),
        (203,519,796),(196,514,847),(179,516,873),(175,516,896)]

# RM000001B2I/J/H000X, two lower and two upper brackets. An individual
# bolt belongs to the removable harness. The pads stay on the forging
# and the upper arm. Coordinates inferred around the suspension model.
LANDS={2:((-23,686,541),(6,696,541)),4:((-16,671,617),(15,688,617)),
       6:((35,560,705),(46,555,731)),7:((68,535,701),(65,535,729))}

def route(p):
    # Leave service loops between the knuckle and arm, and between
    # the arm and wheel house. Keep the lower run clear of the tyre.
    q=[p,(-58,704,481),(-69,691,499),(-63,672,519)]
    pairs=[]
    for key,site,run in [
        (2,(-37,665,542),[(-42,680,561),(-48,697,586),(-40,677,609)]),
        (4,(-26,650,620),[(-52,643,636),(-78,619,628),(-71,584,618),
                          (-28,571,655),(-4,568,682)]),
        (6,(18,562,690),[(27,583,693),(44,594,690),(66,583,693)]),
        (7,(66,552,691),[(95,546,653),(121,538,597),(145,541,578),(165,552,616),
                          (162,568,693)])]:
        pairs.append((len(q),LANDS[key][0]))
        q.extend([site,*run])
    return q+SENSOR,pairs,[len(q)]

def mounts(upper):
    for i,(face,root) in LANDS.items():
        if upper != (i>=6):continue
        q=np.array(face,float)
        d=-Z if upper else -X
        turn('sensor pad',q,d,[(-12,4.1),(-12,9),(-8,10),(-1,10),
             (0,9),(0,4.1)],DARK,18,True)
        tube('gusset',[q-d*11.9,q-d*17,root],[8.9,9,10],DARK,'Front suspension',13,True)

def support(a,b):
    d=-Z if b[2]>660 else -X
    r=a-b;u=r-np.dot(d,r)*d
    u/=np.linalg.norm(u)
    p=b+d*1.45
    turn('retainer eye',b,d,[(.1,4.25),(.1,8.6),(2.7,8.6),(2.7,4.25)],STEEL,17,True)
    # Return the strip from the clamped cable to the flat mounting eye.
    web=[p+u*6.3,p+u*10.2,p+u*12.8+d*3.5,a]
    tube('wire stay',web,1.2,STEEL,'Brakes',10,True,(1,3.8),np.cross(d,u))
    turn('support bolt',b,d,[(-8.7,.1),(-8.7,3.9),(2.7,3.9),(2.7,7.6),
         (4.1,7.6),(4.2,6.85),(9.5,6.85),(9.5,.1)],STEEL,6,True)

def sleeve(q,clip):
    # Corrugated split tubing between the upper arm and engine bay.
    # Break the sleeve for the apron retainer and panel grommet.
    p=curve(q,7)
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    mark=dist[np.argmin(np.linalg.norm(p-q[clip],axis=1))]
    def at(t):
        return np.array([np.interp(t,dist,p[:,i]) for i in range(3)]).T
    for a,b in ((mark-141,mark-8),(mark+8,mark+27),
                 (mark+75,dist[-1]-17)):
        rings=max(3,int((b-a)/3.65))
        t=np.linspace(a,b,4*rings)
        radius=np.tile([4.05,4.84,4.84,4.05],rings)
        tube('split sleeve',at(t),radius,BLACK,G,10,True,transport=True)
    for t in (mark-144,dist[-1]-15):
        turn('sleeve end',at(t),at(t+1)-at(t-1),
             [(-4,3.2),(-4,4.35),(2,4.66),(4,4.59),(4,3.2)],RUBBER,14,True)

def panel(name,vertices,faces,m,g,sharp,arch):
    # Preserve the original open sheet. Replace only the few faces
    # spanning the passage on the forward arch wall or apron.
    verts=np.asarray(vertices,float)
    position=np.array([AX,AZ])
    keep=[]; bound={}
    for f in faces:
        p=verts[list(f)]
        a,b=p.min(0),p.max(0)
        if (a[0]<AX+BORE and b[0]>AX-BORE and
            a[2]<AZ+BORE and b[2]>AZ-BORE and
            a[1]>=550 and b[1]<=561):
            for v,w in zip(f,f[1:]+f[:1]):
                if (w,v) in bound:del bound[w,v]
                else:bound[v,w]=True
        else:keep.append(f)
    edges=dict(bound.keys())
    rim=[next(iter(edges))]
    while edges:rim.append(edges.pop(rim[-1]))
    if rim.pop()!=rim[0]:raise ValueError('Open wire passage rim')
    hole=position+BORE*np.array([(math.cos(t),math.sin(t))
                              for t in np.arange(24)*math.tau/24])
    uv=verts[rim][:,[0,2]]
    V,F=triangulate([uv,hole],13.)
    y=np.full(len(V),560.) if arch else 552.+(V[:,1]-760)*8/110
    coords=np.c_[V[:,0],y,V[:,1]]
    k=len(verts)
    # The mesh builder welds coincident edges of the surrounding sheet.
    return mesh(name,np.vstack((verts,coords)),
            keep+[tuple(k+i for i in f) for f in F],m,g,sharp,True,True)

def apron(rows,m,g):
    p=np.asarray(rows,float)
    n,k=p.shape[:2]
    faces=[(a,a+1,a+1+k,a+k) for a in range((n-1)*k) if a%k<k-1]
    return panel('ap',p.reshape((-1,3)),faces,m,g,35,False)

def arch(rows,lower,m,g):
    n=len(rows)
    verts=np.vstack((rows,np.c_[rows[:,:2],lower]))
    return panel('Front wall',verts,[(i,i+1,n+i+1,n+i) for i in range(n-1)],
                 m,g,40,True)

def through():
    # The boot straddles both sheets. The retaining clip on the
    # flexible lead remains separate from the four clamped supports.
    turn('lead protector',(AX,549,AZ),Y,[(-6,3.65),(-6,5),(-4,5.6),
         (-2,6),(-1,12.4),(.6,15.3),(2.8,15.3),(3,11.45),(11.3,11.45),
         (11.6,15.4),(13,15.4),(15,12),(16.2,6.8),(19,5.2),
         (19,3.65),(-6,3.65)],RUBBER,24,True)
    turn('retainer stem',(182,566,749),-Y,
         [(0,.1),(0,3.1),(3.9,3.1),(4,5.5),(5.85,5.5),
          (5.85,2.4),(5.95,1.2),(5.95,.1)],BLACK,12,True)
    # Short moulded bellows at the lead end of the coupler.
    turn('strain relief',(175,516,889),Z,[(0,3.3),(0,4.6),
         (1.5,4.6),(2,4.2),(3,4.6),(4,4.6),(5,4.25),(6,5.2),(8,5.8),
         (10,5.8),(10,2.7),(0,3.3)],RUBBER,15,True)
    sensor_end('SF',TOP)

def rear_sensor():
    turn('strain relief',REAR-23*Z,Z,[(0,3.3),(0,4.55),(1.3,4.55),(2,4.1),
         (3,4.5),(4,4.5),(5,4.15),(6,5.3),(8,5.3),(8.2,3.3)],RUBBER,15,True)
    sensor_end('SR',REAR)

def terminal_map(code,w,h):
    # Index by the terminal number printed in the EWD. The rear 2P
    # drawings list 2 before 1, and the A12 order is 2, 1, 4, 3.
    pos,_=plugs.centers(code,w*.8,h*.78)
    return {pin[0]:v for pin,v in zip(plugs.CAV[code][0][2],pos)}

def sensor_end(pair,top):
    for s,side in ((1,'L'),(-1,'R')):
        code,w,h,pins=MATES[pair+side]
        def body(z0,z1,a,b,m):
            loft('connector '+code,[[top+[x,y,z] for x,y in
                rrect(-a/2,a/2,-b/2,b/2,2.1,2)] for z in (z0,z1)],
                m,G,mirror=side)
        body(-15,-10,w-2,h-2,plugs.INS)
        body(-10,-1,w,h,BLACK)
        body(-2,0,w+.5,h+.5,DARK)
        pos=terminal_map(code,w,h)
        for pin in pins:
            # Both vehicle halves are viewed from above. Keep 1/2 or
            # 2/4 indexed to the same end on the mirrored sensor side.
            dx,dy=pos[pin]
            p=top+[dx,dy*s,0]
            turn('contact',p,Z,[(-.5,.1),(-.5,.65),(.7,.65),(.7,.1)],
                 BRASS,7,side)

def body_end(key,reverse,r):
    from lc_engine_plugs import lead,COLOR
    from lc_power_leads import free_length,neck
    code,w,h,wires=MATES[key]
    if 'P' not in COLOR:COLOR['P']=mat('Wire insulation P',(210,133,156),0,.52)
    p=np.array(NODES[key])
    f=plugs.frame(p,X,Y)
    q=free_length(reverse,28)
    plugs.collar(f,code+' seal',0,1.8,w-.8,h-.9,2,plugs.SEAL)
    plugs.collar(f,code+' housing',1.7,12,w,h,2.2,plugs.INS)
    plugs.collar(f,'secondary lock',11.9,14,w*.87,h*.86,1.6,plugs.LOCK)
    plugs.blank(f,code,w*.8,h*.78,14)
    loft('release lever',[[f(x,y,z) for x,y in ((-3,v),(3,v),(3,v+1.25),
        (-3,v+1.25))] for z,v in ((-4,h/2+1),(4,h/2-.3),
        (7,h/2),(12,h/2+3.3))],BLACK,'Wiring')
    if key.startswith('SR'):
        # Clip the fixed half to the frame. Leave the latch accessible.
        s=1 if key=='SRL' else -1
        shape=[(9,0),(11,0),(11,15.7),(14,15.7),(14,17.45),
               (9.25,17.45),(9.25,3.2),(8.75,3.2)]
        loft('socket support',[[f(x,s*y,z) for x,y in shape] for z in (2,10)],
             DARK,'Wiring')
    pitch=terminal_map(code,w,h)
    for n,col in wires.items():
        x,y=pitch[n]
        turn('lead seal',f(x,y,14),Z,[(-.12,1),(-.12,2),(1.8,2),(2.7,1.3),
             (2.7,1)],plugs.SEAL,10)
        lead(code+' lead '+str(n),curve([f(x,y,16),f(x,y,19),
             f(.72*x,.72*y,23),q[0]+.32*(x*X+y*Y),q[0]+Z],2),col,Y)
    neck(q,r)
    return q[::-1]
