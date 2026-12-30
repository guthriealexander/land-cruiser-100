"""Back door interior, UZJ100L. Toyota 67-61 sheet 1, RM000001BLG000X
and RM000001BLH000X. Dimensions and locations between clips are estimates.
Use the same glass aperture and normal field as the stamped hatch.
"""
import numpy as np
from lc_lib import (part, loft, tube, box, lathe, lathe_x, resample, fillet,
                    ccw, offset, mesh, pchip, triangulate)
from lc_frame import rrect
from lc_mat import SATIN, DARK, BLACK, mat
from lc_hatch import hp, rx, H, G, TAB, RIM
from lc_panels import REAR, sym

EDGE=mat('Hatch return shadow',(117,100,84),0,.65)
BEZEL='Back door inside handle bezel'
U='Center back door garnish'


def spring(p,t,d,m):
    """Bent clip with a molded saddle. t along the glass, d toward metal."""
    p,t,d=map(np.asarray,(p,t,d))
    u=np.cross(t,d)
    u=u/np.linalg.norm(u)
    def grid(points,w,name,material):
        loft(name,[[p+t*i+u*a+d*b for a,b in points] for i in (-w,w)],material,G,sharp=38)
    grid([(-5,-.8),(-4,3),(-2,4),(2,4),(4,3),(5,-.8)],9,'saddle',m)
    grid([(-3.4,3),(-4.2,7),(-2.7,10),(2.7,10),(4.2,7),(3.4,3),
          (2.4,3),(3.3,7),(2.2,9),(-2.2,9),(-3.3,7),(-2.4,3)],6,'clip',SATIN)


def surround(pill):
    from lc_open import GLH, RR
    with part(U,H,'estimated',21,'spring clips','',(-1,0,0),'Hatch assist grip; '+BEZEL):
        # A single inverted U. On the steep top return an offset along
        # truck X buries the trim in the steel and the brake light pocket.
        p=ccw(resample(fillet(sym(GLH),17,4),8))
        # Begin immediately above the bottom garnish at the left corner.
        start=np.argmin(np.linalg.norm(p-[675,1252],axis=1))
        end=np.argmin(np.linalg.norm(p-[-675,1252],axis=1))
        p=np.roll(p,-start,axis=0)
        n=(end-start)%len(p)+1
        def line(w,d):
            target=offset(p,-w)[:n]
            # Narrow the outboard flange along the support strut, and
            # finish each leg just above the rubber lower bumper.
            scale=np.interp(p[:n,1],[1238,1278,1350,1400,1620,1672],[.55,1,1,.48,.48,1])
            if w>0:target=p[:n]+(target-p[:n])*scale[:,None]
            q=REAR.inv(target,(1,2),RR)
            normal=REAR.normal(q)
            xyz=REAR(q)-normal*d
            # Both gas stays run in narrow channels outboard of the reveal.
            xyz[:,1]-=np.sign(xyz[:,1])*np.interp(xyz[:,2],
                    [1315,1396,1490,1560,1644,1671],[0,13,17.5,17,6,0])
            xyz[:,2]+=np.maximum(0,1225.-xyz[:,2])*.97
            return xyz,normal
        pr=[(-2,46),(-3,51),(-2,54),(1,56),(8,57.4),(23,58.5),
            (32,58),(36,56.3),(38,53),(38,47),(35.8,47),(35.5,52.6),
            (32,55.6),(23,56.1),(8,55.1),(1.1,53.8),(-.6,51),(.2,46)]
        rings=np.stack([line(w,d)[0] for w,d in pr],axis=1)
        loft('window surround',rings,pill,G,sharp=44)
        tube('glass return welt',rings[:,0,:],.88,EDGE,G,7,transport=True)
        # Five crown springs and two side springs on the illustrated part.
        row,norm=line(18,56.5)
        for y,z in [(-660,1410),(-589,1632),(-365,1712),(0,1716),
                    (365,1712),(589,1632),(660,1410)]:
            k=np.argmin(np.linalg.norm(row[:,1:]-[y,z],axis=1))
            u=row[k+1]-row[k-1]
            spring(row[k],u/np.linalg.norm(u),norm[k],pill)


def handle_bezel(pill):
    # Ring pulls off before the lower hatch garnish. It surrounds the lever
    # but leaves the handle base and both attachment screws on the door.
    with part(BEZEL,H,'estimated',21,'retaining claws','',(-1,0,0)):
        x,y,z=hp(-201,1108,65)
        def shape(a,b,depth):
            return [(min(x+62.5,rx(y+t,z+v))-depth,y+t,z+v) for t,v in rrect(-a,a,-b,b,min(b-3,7.5),5)]
        rings=[shape(a,b,d) for a,b,d in [(66.7,22.8,74),(72.5,27.5,77.2),(72,27,78.3),
             (69,25.8,79.3),(57,16.5,79.1),(54.5,15,77.6),(54,14.5,75.5),(56.2,16,75.5)]]
        loft('lever surround',rings+[rings[0]],pill,G,caps=False,sharp=40)
        for s in (-1,1):
            for y1 in (y-39,y+39):
                p=(x-15.5,y1,z+s*20)
                loft('hook',[[p+np.array([d,t,s*w])for d,w in
                     ((0,-1),(3,-1),(4,.4),(3,2.4),(3,1),(0,1))]
                      for t in (-4,4)],pill,G)


def head(p,length):
    # Captive nylon stud on the back, with an annular base and spring barbs.
    # Keep the circular foot entirely on the back of the sloping
    # trim. A pad under a push retainer is not a visible screw cap.
    pad=4.75 if abs(p[1])>535 else 3.6
    p=(p[0]+pad,p[1],p[2])
    L=max(6.,float(length)-pad)
    lathe_x('clip',p,[(.1,-.6),(8.8,-.6),(9.4,.5),(8,1.8),(4,2.3),
            (3.3,L-4.4),(4.1,L-4),(4.15,L-2.8),(2,L),(0.1,L)],TAB,G,14)


def lower(shape,pill):
    # Short turned shoulders at the ends of the wide lower panel. The
    # reveal between the two separate service parts follows the bottom
    # of the glass. Keep clear of the body-mounted opening seal.
    for sg in (-1,1):
        edge=shape(sg*661)
        runs=[[edge[4],edge[5],edge[6],edge[7],np.array(edge[7])+(1,0,-1)]]
        for y,x,z in [(666,3708,1158),(675,3702,1160),(683,3699,1166),
                      (688,3698,1179),(690,3698,1207)]:
            dz=1223.85-z
            runs.append([(x+d,sg*y,z+f*dz) for d,f in
                          ((11,0),(3,.48),(.18,.78),(0,1),(5,.97))])
        loft('sill shoulder',runs,pill,G,closed=False,caps=False,sharp=42)
    # Ten trim retainers in the lower garnish. Positions are interpolated
    # between its ribs to follow the formed recess above the wiper motor.
    for y in (-589,-476,-92,306,582):
        edge=shape(y)
        for i in (1,5):
            # Stay clear of the rolled edges near the hatch corners.
            sign=1 if i==1 else -1
            x,_,z=np.array(edge[i])+(np.array(edge[i+sign])-edge[i])*.24
            head((x,y,z),min(13,rx(y,z)-x-46.5))
    for i in (0,-1):
        tube('return piping',[shape(y)[i] for y in np.linspace(-656,656,65)],
             1.38,EDGE,G,8,transport=True)


# The illustrated rear mat set plate bridges the sill. Only its narrow
# five-screw base remains on the floor. See RM000001BLG000X, plate 4
# and RM000001BLH000X, steps 16-17. The flap shares the plate's part ID.
# Its specific material isolates the moving leaf for the real-time viewer.
SILL=mat('Rear mat set plate',(133,117,98),0,.68)
BRIDGE=mat('Tail gate bridge',(143,126,105),0,.65)
BIND=mat('Carpet binding',(108,92,73),0,.89)


def bridge(z):
    # Pivot in body coordinates, shared with the viewer's contact motion.
    # A rounded sliding toe bears against the carpet during the stroke.
    x,h=3796.,z+6.7
    side=[(535,146),(544,145),(549,142),(552,137),(553,129),
          (553,4.5),(552,3.7)]
    edge=ccw([(s*y,t) for s in (1,-1)
              for y,t in (side if s>0 else side[::-1])])
    # Molded radius on the loading face and the sliding lip.
    profile=[(-2.7,1.7),(-2.52,.83),(-1.94,.21),(-1.15,0.),
             (1.55,0.),(2.42,.35),(2.9,1.19),(2.95,1.9)]
    rings=[[(x+d,y,h+t) for y,t in offset(edge,r)] for d,r in profile]
    loft('Tail gate bridge leaf',rings,BRIDGE,G,sharp=50)

    # Separate fixed and moving hinge knuckles around the common pin.
    # Keep five screw recesses visible in both positions.
    for y in (-441,-143,143,441):
        lathe('hinge pin',[(.1,-32),(1.4,-32),(1.4,32),(.1,32)],
              SATIN,(x,y,h),G,16)
        for a,b,m in ((-31,-14,SILL),(14,31,SILL),(-13,13,BRIDGE)):
            lathe('Tail gate bridge hinge',[(1.52,a),(3.22,a),(3.65,a+.6),
                  (3.65,b-.6),(3.22,b),(1.52,b),(1.52,a)],m,(x,y,h),G,16)
            if m==BRIDGE:
                box('Tail gate bridge hinge web',(x-1.8,y+a+.9,h+3),
                    (x+2.2,y+b-.9,h+6.35),m,G,.45)
            else:
                box('hinge saddle',(x-6.4,y+a+.9,h-4.5),
                    (x-1.6,y+b-.9,h-.7),m,G,.48)


def tail_mat(carpet,fc):
    # RM000001BLG000X, fourth illustration. A single bound panel wraps
    # over both lamp service lids. The upper corners sweep up with the
    # lamp reliefs. Ease the bottom corners around the LH loom and RH
    # return and preserve the stay eyes and latches at either end.
    half=[(548,fc+9),(589,fc+11),(615,fc+15),(633,fc+22),
          (647,fc+32),(671,fc+51),(685,fc+65),(687.5,862),
          (687.5,938),(686.5,961),(677,974),(674,1004),
          (670,1021),(657,1031),(637,1033),(623,1030),
          (606,1020),(581,1004),(566,997.4),(551,996.)]
    outline=ccw(half+[(-y,z) for y,z in half[::-1]])
    edge=resample(fillet(outline,19,6),7)
    # The flat centre carries the moving floor flap. Roll the shoulders
    # down to the stamped openings while maintaining board thickness.
    face=pchip([0,553,565,575,592,612,632,665,688],
               [3800,3800,3797.5,3794.8,3790.6,3786.,3781.2,3773.4,3768.])
    def xyz(poly,d):
        return np.column_stack((face(np.abs(poly[:,0]))+d,poly))
    # Closed shell. The turned edge and both faces share their boundaries.
    border=offset(edge,3)
    yz,faces=triangulate([border],14)
    n=len(yz)
    vertices=[xyz(yz,0),xyz(yz,4.4)]
    quads=list(faces)+[tuple(n+i for i in f[::-1]) for f in faces]
    start=np.arange(len(edge))
    assert np.allclose(border,yz[:len(edge)],atol=.001)
    # Wrap the pile over the backing. No sheet-metal caps on the face.
    for d,k in ((.23,1.7),(.77,.62),(1.55,.1),(2.37,0),
                (3.17,.2),(4.,1.2),(4.4,3.)):
        nxt=(len(vertices)-2)*len(edge)+2*n+np.arange(len(edge))
        if d==4.4:nxt=n+np.arange(len(edge))
        else:vertices.append(xyz(offset(edge,k),d))
        quads.extend(zip(start,np.roll(start,-1),np.roll(nxt,-1),nxt))
        start=nxt
    mesh('carpeted lower gate',np.vstack(vertices),quads,carpet,G,52,recalc=True)
    # One continuous binding, including the start and end of the run.
    section=[xyz(offset(edge,2.9+np.cos(a)),.31+.72*np.sin(a))
             for a in np.linspace(0,2*np.pi,9)[:-1]]
    rim=np.stack(section,axis=1)
    loft('bound edge',np.concatenate((rim,rim[:1])),BIND,G,caps=False,sharp=52)

    # Form a return down onto the stamped top flange. At the centre
    # the mounting bosses hold the pile well above the steel. Feather
    # the return into the shoulders as that flange comes up to meet it.
    from lc_gate_locks import backing
    def roll(y):
        x=float(face(abs(y)))+3.3
        length=max(1.,backing(y)+14.65-x)
        # Keep a thin reveal between the carrier and the painted hem.
        return [(x+f*length,y,z) for f,z in
                [(0.,995.53),(.52,995.28),(.77,994.8),(.92,993.7),
                 (.99,991.9),(1.,987.1),(.85,987.1),(.83,990.6),
                 (.73,991.8),(.56,992.35),(0.,992.7)]]
    stations=np.r_[0,210,400,454,461,465,468,472,480:549:8,550]
    loft('carpet return',[roll(y) for y in np.r_[-stations[:0:-1],stations]],
         carpet,G,sharp=45)

    # Two staggered banks and two outboard trim retainers (step 17).
    # The outer clips are shallow over the separate lamp service covers.
    for y in (-594,-388,-176,155,370,590,-642,642):
        for z in ((878,) if abs(y)>620 else (fc+35,962)):
            x=float(face(abs(y)))
            if abs(y)>550:
                stop=rx(y,z)-(55.4 if z==878 else 52. if z==962 else 49.)
                head((x,y,z),min(14.8,stop-x))
            else:
                stop=rx(y,z)-46.4
                h=stop-12.2
                lathe_x('retainer stand',(x,y,z),
                        [(4.,4.),(13.,4.),(10.,h-x-1),(9.,h-x),(4.,h-x)],
                        TAB,G,14)
                head((h-3.3,y,z),15.1)
    for y in (-380.,380.):
        x=float(face(abs(y)))
        tip=rx(y,900)-45.55-x
        lathe_x('retention',(x,y,900),[(.2,4.1),(6.8,4.1),(7.,5.1),
                (4.,6.5),(4.,tip),(.1,tip)],DARK,G,14)
