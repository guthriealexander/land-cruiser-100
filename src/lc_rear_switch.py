"""Rear ceiling controls, 2006 US UZJ100.

RM0000018SX000X shows four retainers. OM60B63U p.198 shows the control
legend. Shapes, installed angle and color breaks are estimated from an
88610-60131 assembly. Only the vehicle half uses EM0011U wire colors.
See knowledge/MODEL.md for the reference pictures.
"""
import numpy as np
from lc_lib import box, loft, tube, lathe_v, curve
from lc_frame import rrect
from lc_mat import DARK, BLACK, BRASS, STEEL, RUBBER
from lc_controls import label, PRINT, INK, FACE, BLUE, NEEDLE, TRIM, DIAL
from lc_engine_plugs import connector, COLOR
from lc_connectors import SHELL, TAPE, centers

G='Air conditioning'
X,Y,Z=np.eye(3)
C=(2325,326,1810)
ORIGIN=np.array([2325,425,1781])
def p(x,y,d):
    return ORIGIN+(x,y,d)

def slab(name,x,y,w,h,low,high,mat,r=.5):
    box(name,p(x-w,y-h,low),p(x+w,y+h,high),mat,G,r,seg=2)

def flange(name,st,mat,x=0,y=0):
    loft(name,[[p(x+a,y+b,z) for a,b in rrect(-u,u,-v,v,r,5)]
              for u,v,r,z in st],mat,G,sharp=47)

def face(trim):
    # Passenger side of the unit. The black scale has numbered end,
    # middle and end positions, with three small marks between each.
    flange('bezel',[(29.6,45.1,9,0),(30.5,46.1,10,.6),(31,46.6,10.5,1.7),
                     (31,46.6,10.5,2.6),(30.5,46.1,10,4.8)],trim)
    flange('reveal',[(25.9,39.9,6,-.38),(26.4,40.4,6.5,.1)],TRIM)
    flange('inset',[(24.7,38.8,5.9,-.92),(25.6,39.6,6,-.5),(25.8,39.8,6,-.19)],trim)
    def text(s,x,y,z,size,w):
        label(s,p(x,y,z),size,w,INK,-Y,X,G)
    for i,x in enumerate((15.4,3.5)):
        for j,y in enumerate((23.3,3,-11.2,-25.4)):
            width=7.6 if not j else 6.95
            flange('shadow',[(5.16,width+.19,2.48,-1.18),(5.22,width+.32,2.55,-.54)],BLACK,x,y)
            flange('key',[(4,width-.95,1.7,-3.4),(4.63,width-.2,1.96,-2.92),
                           (4.83,width,2.12,-1.93),(4.83,width,2.12,-1)],PRINT,x,y)
            if not (i and not j):
                slab('lamp',x+2.46,y,.56,2.18,-3.6,-3.12,DIAL,.22)
                slab('lens',x+2.46,y,.37,1.89,-3.71,-3.48,TRIM,.1)
            if not j and i:
                text('OFF',x,y-2.4,-3.65,2.65,7.7)
                lathe_v('hub',p(x,y+4.05,-3.71),[(.04,0),(.59,0),(.59,.34)],INK,G,9)
                for t in np.linspace(0,2*np.pi,5,endpoint=False):
                    a=np.array([np.cos(t),np.sin(t),0])
                    b=np.cross(Z,a)
                    tube('blade',[p(x,y+4.05,-3.68)+q*a+d*b for q,d in
                         ((.47,0),(1.29,.13),(1.45,.53))],.37,INK,G,6)
            elif i or not j:
                text(('','LO','•','HI')[j] if i else 'AUTO',x-1,y,-3.63,2.54 if j!=2 else 1.22,11)
            else:
                lathe_v('head',p(x+.62,y-1.8,-3.66),[(.04,0),(.84,0),(.84,.3)],INK,G,10)
                tube('figure',[p(x-.6,y-1.6,-3.66),p(x-2,y-.76,-3.66),
                               p(x-2,y+.7,-3.66),p(x-3.2,y+1.52,-3.66)],.46,INK,G,6)
                for top in ((1,) if j==1 else (0,) if j==3 else (1,0)):
                    up=x+(.3 if top else -1.4)
                    yr=y+(3.63 if top else 4)
                    tail=p(up,yr,-3.7)
                    end=p(up,yr-2.7,-3.7)
                    col=BLUE if top else NEEDLE
                    tube('arrow',[tail,end],.28,col,G,6)
                    tube('arrowhead',[end-X*.78+Y*.82,end,end+X*.78+Y*.82],.27,col,G,6)
    flange('scale',[(2.85,31.1,1.14,-1.72),(3.09,31.3,1.38,-1.34),(3.1,31.4,1.38,-.87)],PRINT,-6.17)
    for sg,col in ((1,BLUE),(-1,NEEDLE)):
        loft('pointer',[[p(x,y*sg,z) for x,y in ((-6.17,23),(-5,17.6),(-7.34,17.6))]
                         for z in (-1.95,-1.48)],col,G)
    for i in range(-4,5):
        if i%4:
            slab('index',-6.2,i*3,.6,.12,-1.93,-1.57,INK,.04)
        else:text(str(75-i*5//2),-6.2,i*3,-1.96,2.45,4.72)
    flange('recess',[(4.6,27,2.65,-1.3),(5.7,29,3,-.82)],TRIM,-15.3)
    slab('well',-15.3,0,3.64,25.66,-1.61,-.95,PRINT,.32)
    slab('slot',-15.3,0,1.44,21,-1.97,-1.57,BLACK,.14)
    slab('slider',-15.3,-6,3.33,9.08,-3.92,-1.21,FACE,.76)
    slab('thumb',-15.3,-6,3.03,4.32,-5.83,-3,PRINT,1.14)
    for y in (-8.1,-7.05,-4.95,-3.9):
        slab('grip',-15.3,y,1.92,.24,-6,-5.25,DARK,.16)
    slab('mark',-15.3,-6,1.6,.22,-6.12,-5.52,INK,.21)

def housing(trim):
    flange('housing',[(25.5,41.5,5.8,4.65),(25.5,41.5,5.8,29.2),(25.1,41,5.5,33.1)],trim)
    flange('back plate',[(25.1,40.8,5.4,32.9),(25,40.5,5.1,34.4)],BLACK)
    # Two pairs of folded springs. The free end bears on the reverse
    # of the opening. The black return on each side holds the clip.
    for s in (-1,1):
        for y in (-25.4,25.4):
            slab('guide',25.93*s,y,.6,7.4,17.7,34.24,PRINT)
            slab('clip nest',25.79*s,y,.59,6.32,8.77,18,BLACK)
            spring=[(25.44,20.13),(26.74,19.31),(27.61,16.14),(28.58,11.32),
                    (28.46,10.27),(27.68,9.28),(26.85,9.13),(26.48,10.98)]
            loft('spring',[[p(a*s,y+u,b+v) for u,v in ((-5,0),(5,0),(5,.43),(-5,.43))]
                    for a,b in spring],BRASS,G)
            slab('spring land',25.82*s,y,.48,4.33,7.25,8.66,TRIM)
        for y in (-35,-20,-13,-3,3,13,20,35):
            loft('web',[[p(u*s,y+d,v) for u,v in ((25,4.73),(28,4.73),(25.5,8.3))]
                         for d in (-.5,.5)],trim,G)
        for y in (-5,5):
            slab('vent',25.52*s,y,.09,3.77,15,16.23,BLACK,.08)
    # Two replaceable bulbs and the adjacent conductor guides.
    for y in (-15.4,15.4):
        lathe_v('lamp well',p(1,y,34.35),[(14,0),(14,2),(14.86,2),(14.86,0)],PRINT,G,28)
        lathe_v('lamp holder',p(4,y,34.32),[(.2,.1),(4,.1),(4,.76),(3.36,1.27),(.2,1.27)],TRIM,G,16)
        slab('turn slot',4,y,.45,2.7,35.46,35.71,BLACK,.14)
    for y in (-37,37):
        lathe_v('case screw',p(0,y,34.3),[(.1,0),(1.37,0),(1.37,.66),(.1,.66)],STEEL,G,12)
        for w,h in ((.18,1.01),(1.01,.18)):
            slab('cross',0,y,w,h,34.94,35.11,DARK,.02)
    for x in (-17,17):
        for y in (-25.6,-3.2,28.5):
            material=SHELL if y< -13 else BLACK
            slab('tab',x,y,4.6,1.22,37,37.84,material,.35)
            for offset in (-4.18,4.18):
                slab('loop',x+offset,y,.41,1.22,34.18,37.29,material,.23)

def pigtail(tail):
    colors=['W-R','W-G','G','L','L','L-W','L-R','G','L-R','G-W','G-W',
            'R-G','R-Y','R-L','GR-R','L-Y','GR','Y-B','W-G','G-Y','L-O','Y-R']
    # 13 lower cavities and 9 upper cavities. The harness half peels
    # away with Floor No.2. The short captive leads stay with the unit.
    connector('R8','Floor No.2 wire',C,X,Z,tail,39.9,11.1,dict(enumerate(colors,1)),
              15,.63,insert_color=SHELL,wells=True)
    from lc_connectors import collar,frame
    f=frame(C,X,Z)
    collar(f,'switch plug',-14.9,-1.23,40.3,11.52,2.2,SHELL)
    collar(f,'strain relief',-16.7,-14.51,38.64,10.7,1.9,SHELL)
    slots=centers('R8',39.9*.81,11.1*.76)[0]
    for j,(x,z) in enumerate(slots):
        side=1 if x>0 else -1
        k=(j%6)-2.5
        xx=17*side+1.08*k
        zz=35.42+.99*(j//12)
        line=[f(x,z,-16.5),f(x,z,-19),f(x*.65,z*.65,-25),
              f(x*.29,z*.39+2.4,-31),f(x*.29,z*.39+3.9,-41),
              p(.67*xx,-42,zz),p(xx,-36,zz),p(xx,-12,zz),p(xx,27,zz),
              p((20.48 if side>0 else -18.8)+k*.64,36.4,zz),
              p((20.5 if side>0 else -18.9)+k*.64,37,33)]
        tube('control lead',curve(line,4.6),.51,COLOR['R' if side<0 else ('Y' if j%5<2 else 'W')],G,6,transport=True)
    tube('wrap',[p(0,-66,30.9),p(0,-61,31.98),p(0,-56,33.2)],4.42,TAPE,G,12,squash=(1.27,.91))

def build(trim,tail):
    face(trim)
    housing(trim)
    pigtail(tail)
