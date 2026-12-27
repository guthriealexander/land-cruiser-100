"""Short exposed conductors at the fuel and ignition connectors, US 2006.

The EM0011U ECS and IS diagrams assign the wire colors. Geometric pitch,
seals, exit length and dressing are visual approximations. Use the EWD
mating-face locator in the viewer for identification at the truck.
"""
import numpy as np
import lc_connectors as plugs
from lc_lib import REG, curve, loft, part, tube
from lc_mat import BLACK, BRASS, RUBBER, mat
from lc_frame import turn

G='Wiring'
COLOR={'B':BLACK}
for key,rgb in [('W',(214,213,199)),('L',(36,83,152)),('R',(174,43,38)),
                ('BR',(108,66,42)),('G',(59,127,83)),('Y',(228,186,70)),
                ('P',(224,125,164)),('O',(203,99,36)),('V',(117,77,152)),
                ('GR',(136,142,145)),('SB',(108,181,219)),('LG',(145,196,97))]:
    COLOR[key]=mat('Wire insulation '+key,rgb,0,.51)

def lead(tag,path,col,up,r=1.04):
    path=np.array(path,float)
    a,_,b=col.partition('-')
    tube(tag,path,r,COLOR[a],G,8,transport=True)
    if b:
        # Lay the tracer against the jacket, including at curved exits.
        d=np.gradient(path,axis=0)
        d/=np.linalg.norm(d,axis=1)[:,None]
        v=np.asarray(up,float)-d*(d@up)[:,None]
        v/=np.maximum(.01,np.linalg.norm(v,axis=1))[:,None]
        tube('tracer',path+.9*r*v,.21*r,COLOR[b],G,5,transport=True)

def connector(code,loom,c,u,v,tail,w,h,wires,depth=11,wire_radius=1.04,insert_color=None,wells=False):
    # Body side remains on the device. Move the other half with its loom.
    f=plugs.frame(c,u,v)
    plugs.collar(f,code+' socket',-depth,-.65,w,h,2.2,BLACK)
    plugs.collar(f,'socket lip',-2,-.1,w+1,h+1,2.2,plugs.INS)
    # The connector index records diagram order. Its first row can
    # run right to left, so address the terminal by its actual number.
    xy,_=plugs.centers(code,w*.81,h*.76)
    pitch={term[0]:p for term,p in zip(plugs.CAV[code][0][2],xy)}
    for t in wires:
        x,y=pitch[t]
        turn('terminal',f(x,y,-1),np.cross(u,v),[(0,.1),(0,.7),(1.4,.7),(1.4,.1)],BRASS,6)
    prior=REG.get(loom)
    with part(loom,'Wiring','estimated',60,'clamps and clips'):
        nose=plugs.collar(f,code+' sealed plug',0,10,w-.2,h-.3,2,insert_color or plugs.INS)
        if wells:
            from lc_lib import cut
            for t in wires:
                x,y=pitch[t]
                cut(tube('contact pocket',[f(x,y,-.3),f(x,y,1.2)],1.11,BLACK,G,12),[nose])
        plugs.collar(f,code+' retainer',8.5,11.5,w*.86,h*.81,1,insert_color or plugs.LOCK)
        plugs.blank(f,code,w*.81,h*.76,11.5)
        loft('release lever',[[f(x,y,z) for x,y in ((-3,h*.5+.65),(3,h*.5+.65),
             (3,h*.5+a),(-3,h*.5+a))] for z,a in ((-4,1),(5,2),(9,3),(11,3))],BLACK,G)
        for t,col in wires.items():
            x,y=pitch[t]
            turn('wire seal',f(x,y,11),np.cross(u,v),[(0,1.05),(0,1.7),
                 (1.7,1.7),(2.1,1.4),(2.1,1.05)],plugs.SEAL,9)
            path=curve([f(x,y,13),f(x,y,15.7),
                  .51*f(x*.85,y*.84,16)+.49*np.asarray(tail),
                  np.asarray(tail)+.29*(x*u+y*v)],2.7)
            lead(code+' lead',path,col,np.sign(y)*v if y else v,wire_radius)
    if prior:REG[loom]=prior
