"""Outside handles, lock switch and mirror mounts on the 2006 US truck.

RM0010U 8PC000X, 8PD000X, 8PH000X, 90B001X / 90C001X and the
door key circuit A0M000X. Both front doors have a barrel, a key switch
and two links. Bolt pattern, link offsets and pressings are estimates
from the illustrations and IH8MUD's 1308050 teardown photographs.
"""
import math
import numpy as np
from lc_lib import part,fillet,curve,box,bolt,tube,prism,lathe,loft,smooth
from lc_mat import BLACK,STEEL,SATIN,RUBBER,CHROME,BRASS,mat
from lc_door_looms import device,open_pair
from lc_gate_shell import passage
G='Trim'
HANDLE=mat('Handle frame',(61,60,57),.11,.49)
YELLOW=mat('Key switch, ivory',(219,192,108),.01,.51)
WHITE=mat('Key switch, left',(229,224,208),.01,.52)
CLIP=mat('Key link lock',(229,183,49),.02,.55)
LINK=mat('Plated link',(187,168,99),.82,.36)
BARREL=(1664.5,1068.9)

def bolt_sites(rear):
    if rear:return ((2357,1064,915.8),(2563,1076,913.2))
    return ((1432,1064,916.5),(1638,1076,915.))

def holes(surface,rear):
    """Aperture behind the pull, two bolts, and front cylinder pocket."""
    shift=925 if rear else 0
    def loop(v):
        q=np.asarray(v,float)
        return surface.inv(q,(0,2),(0,surface.uk[13]))
    def ring(x,z,w,h):
        a=np.linspace(0,2*math.pi,20,endpoint=False)
        return loop(np.c_[x+w*np.cos(a),z+h*np.sin(a)])
    x0,x1=1445+shift,1627+shift
    a=fillet(np.array([(x0,1045),(x1-7,1045),(x1,1054),(x1,1088),
                       (x0+22,1088),(x0,1079)],float),8.,5)
    apertures=[loop(a)]+[ring(x,z,3.85,3.85) for x,z,y in bolt_sites(rear)]
    if not rear:
        apertures.extend([ring(*BARREL,16,18),ring(1642,1052,4.1,4.1)])
    return apertures

def inner(parts,rear):
    """Open the reinforcement behind the release lever and barrel."""
    if not rear:
        open_pair(parts,(1555,872,1066),(145,64),22)
        mirror_passages(parts,True)
    else:
        open_pair(parts,(2475,872,1065),(142,62),22)
        open_pair(parts,(2584,885,969),(63,57),23)

def tube_y(n,x,y0,y1,z,r,m):
    tube(n,[(x,y0,z),(x,y1,z)],r,m,G,16,True)

def fasten(x,y,z,length=6.9):
    # Thread lengths are illustrative. Keep the reader's fastener mark
    # centered on each hex rather than on the long mounting boss.
    bolt((x,y,z),6,'y',-1,G,SATIN,'bolt',True)
    tube_y('shank',x,y,y+length,z,2.9,STEEL)
    lathe('flange',[(3.1,0),(7.6,0),(7.6,1.1),(3.1,1.1)],
          STEEL,(x,y,z),G,16,True)

def handle(nm,bezel):
    rear=nm=='Rear'
    asm=nm+' door'
    shift=925 if rear else 0
    if not rear:open_pair(bezel,(BARREL[0],924,BARREL[1]),(12.2,12.2),9)
    with part(asm+' outside handle',asm,'traced',16,'two bolts','5.0',(0,1,0),asm+' lock'):
        for x,z,y in bolt_sites(rear):
            fasten(x,y,z)
            lathe('insert',[(3.1,5.2),(6.7,5.2),(7,5.6),(7,7.8),(3.1,7.8)],HANDLE,(x,y,z),G,16,True)
        x=shift+1449
        # The black molded bucket follows the pull recess. Its lower and
        # upper lips land on the flange on each side of the hand opening.
        corners=[(x,1052),(x+9,1049),(x+158,1049),(x+170,1054),
                 (x+174,1083),(x+23,1084),(x,1075)]
        q=fillet(np.array(corners,float),4,3)
        def layer(y,k):
            return [(x+87+k*(u-x-87),y,1067+k*(h-1067)) for u,h in q]
        loft('handle bucket',[layer(897,.88),layer(900,.94),layer(916,1),layer(925,1)],HANDLE,G,mirror=True)
        for x0 in (x+24,x+75,x+134):
            prism('gusset',np.array([[x0-1.5,1052],[x0+1.5,1052],[x0+1.5,1081],[x0-1.5,1081]]),
                  894,901,HANDLE,G,.8,True)
        # Axle, return spring and the keyed socket for the rigid rod.
        x=1612+shift
        for u in (-28,-6):
            box('spring saddle',(x+u-2,887,1068),(x+u+2,903,1082),HANDLE,G,1.2,True,2)
        tube('axle',[(x-32,891,1075),(x+4,891,1075)],2.8,STEEL,G,12,True)
        a=np.linspace(0,math.tau*6,72)
        tube('spring',[(x-25+t*.42,891+5*np.cos(t),1075+5*np.sin(t)) for t in a],.85,STEEL,G,6,True,transport=True)
        prism('outside lever',np.array([[x-9,1063],[x+7,1062],[x+7,1075],[x-6,1081]]),
              889,894,BLACK,G,.9,True)
        lathe('rod socket',[(2.9,-2),(5,-2),(5,2),(2.9,2)],WHITE,(x,887,1067),G,14,True)
        if not rear:
            lathe('cylinder base',[(3.1,0),(6.8,0),(6.8,2),(3.1,2)],HANDLE,(1642,923,1052),G,16,True)
    if not rear:cylinder()

def cylinder():
    x,z=BARREL
    with part('Front door lock cylinder','Front door','estimated',22,
              'one bolt','5.0',(0,-1,0),'Front door outside handle'):
        lathe('barrel',[(0,-31),(8,-31),(11,-28),(11,-5),(13,-4),(13,1),(9.7,2),(9.7,9),(0,9)],
              STEEL,(x,918,z),G,28,True)
        lathe('key escutcheon',[(7.7,11),(10.2,11),(12.4,10.1),(12.7,9.5),
              (10.8,9.1),(10.8,5)],CHROME,(x,918,z),G,40,True)
        lathe('dust flap',[(0,11),(7.4,11),(7.7,10.7),(7.7,8)],SATIN,(x,918,z),G,28,True)
        box('key slot',(x-1.1,929,z-5.3),(x+1.1,929.5,z+5.3),BLACK,G,.2,True,2)
        prism('barrel bracket',fillet(np.array([(1634,1044),(1648,1044),(1673,1059),
              (1670,1076),(1654,1077),(1636,1060)],float),3,3),911,915.2,STEEL,G,.6,True)
        fasten(1642,910,1052,14)
        tube_y('drive tang',x,875,888,z,4.6,STEEL)
        cam=prism('cam',fillet(np.array([(1659,1063),(1682,1062),(1687,1065),(1684,1074),
              (1660,1075)],float),3.,3),873,875.5,LINK,G,.5,True)
        open_pair(cam,(1681,874,1067),(2.65,2.65))
        tube_y('retainer',x,871,873,z,6.7,BLACK)
        tube_y('spring washer',x,870,871,z,4.5,SATIN)
        lathe('lock eye',[(2.95,-1.8),(5.4,-1.8),(5.4,3.6),(2.95,3.6)],CLIP,(1681,873,1067),G,14,True)
    with part('Front door unlock switch','Front door','estimated',28,
              'on lock cylinder','',(0,-1,0),'Front door lock cylinder'):
        # Driver and passenger units differ. The four-way actuator plug
        # lower in the door is a completely separate connector.
        for side,color in (('L',WHITE),('R',YELLOW)):
            lathe('key switch',[(5,-6),(10,-6),(11,-5.3),(11,4),(10,5),(5,5)],
                  color,(x,881.8,z),G,24,side)
            tab=prism('switch saddle',fillet(np.array([[1646,1057],[1661,1057],[1667,1066],
                  [1664,1074],[1653,1074]],float),2,3),876.5,886.8,color,G,.8,side)
            passage(tab[0],(x,882 if side=='L' else -882,z),(5.5,5.5),14,True)
        device('Fkey')

def links(rear,x,y,z,yb):
    # Both exterior front handles operate a lock cylinder rod. The rear
    # outside handle uses just the single release rod.
    for key in ((False,) if rear else (False,True)):
        a=x-(33 if key else 47)
        b=yb-5+14*key
        h=z+(36 if key else 49)
        link=[(a,b-11,h),(a,b,h),(a-4,b,h+(18 if rear else 32))]
        if key:
            link.extend([(1668,864,1010),(1681,864,1034),(1681,864,1067),(1681,870,1067),(1681,876,1067)])
        else:
            q=2537 if rear else 1612
            link.extend([(q,880 if rear else 864,1023),(q,878,1067),(q,883,1067),(q,888.6,1067)])
        tube('lock link',curve(link,4),2.18,LINK if key else SATIN,G,9,True,transport=True)
        box('lever retainer',(a-5,b-11,h-6),(a+5,b-5,h+6),CLIP,G,1.2,True)
        x1,y1,h1=link[-3]
        box('rod keeper',(x1-3.8,y1-3,1055),(x1+3.8,y1+4,1067),CLIP if key else WHITE,G,1,True)

# Upper and lower mounts are on the fixed triangle ahead of the glass.
MOUNTS=((768,1225,795.2,851.),(817,1252,788.0,840.),(790,1214,800.2,856.5))

def mirror_passages(parts,inner=False):
    for x,z,y,end in MOUNTS:
        open_pair(parts,(x,y if inner else end,z),(4.0,4.0),13)
    # Separate mirror and TPWS feed-through beside the base.
    open_pair(parts,(812 if inner else 819,801 if inner else 847,1230),(16.5,13))

def mirror_arm():
    with part('Outer rear view mirror','Front door','estimated',25,'three bolts','4.4',
              (0,1,0),'Front door trim board; Front door tweeter'):
        # Curved inboard foot lies outside the door skin. Keep the
        # housing clear of the front vertical run of the movable glass.
        foot=loft('mirror foot',[
          [(759,863,1218),(822,864,1218),(824,844,1259),(784,845,1259)],
          [(781,878,1222),(858,878,1223),(857,876,1260),(801,876,1263)],
          [(815,935,1234),(890,935,1234),(895,935,1262),(825,935,1262)]],
          BLACK,G,mirror=True,sharp=38)
        case_port(foot)
        for x,z,y,end in MOUNTS:
            bolt((x,y,z),6,'y',-1,G,BRASS,'mirror bolt',True)
            tube_y('threaded shank',x,y,end+3,z,2.9,STEEL)
            lathe('bearing flange',[(3.1,0),(7.9,0),(7.9,1.1),(5.9,1.5),
                 (5.9,2.4),(3.1,2.4)],BRASS,(x,y,z),G,18,True)
            lathe('boss',[(3.1,11),(6,11),(7,12),(7,end-y-6.3),(3.1,end-y-6.3)],
                 HANDLE,(x,y,z),G,18,True)
            lathe('sleeve',[(3.05,2.35),(3.55,2.35),(3.55,end-y+.8),(3.05,end-y+.8)],
                  STEEL,(x,y,z),G,16,True)
        device('Fmirror')
        tube_y('mirror grommet',819,835,855,1226,5.7,RUBBER)

def case_port(parts):
    # The monitor antenna lead runs through the underside of the shell.
    for sign,ob in zip((1,-1),parts):
        passage(ob,(886,884*sign,1261),(7.2,7.2),10,vertical=True)

def tweeter_mount():
    # Single mounting screw on the small bracket at the lower edge of
    # the tweeter. Toyota identifies it as a bolt in Front Door step 9.
    prism('mounting tab',fillet(np.array([[793,1208],[782,1193],[780,1180],
        [793,1180],[800,1197],[806,1208]],float),2,3),760,762,STEEL,'Cabin',.48,True)
    x,z=787,1186
    tube_y('tweeter screw',x,756,760,z,4.8,SATIN)
    tube_y('bracket boss',x,762,817.5,z,4.7,HANDLE)
    for h in (0,1):
        box('cross recess',(x-.6-h*2,755.65,z-2.6+h*2),(x+.6+h*2,756,z+2.6-h*2),BLACK,'Cabin',0,True)
