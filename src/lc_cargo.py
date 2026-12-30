"""Second row back boards, third-row folding hardware and load floor.
RM0010U rear seats 1 & 2, A8N / A8S / BSE. OM60B63U pp. 44–48.
Profiles, lever dimensions and fold datums are visual estimates. Match
the inspection-only transforms in page/third.txt when moving a pivot.
"""
import math
import numpy as np
from lc_lib import loft,tube,pipe,box,lathe,lathe_v,part,fillet,bolt
from lc_mat import mat,DASH,BLACK,DARK,RUBBER,STEEL,SATIN,CARPET,LEATHER
from lc_upholstery import CLIP,WELT,THREAD,buckle
import lc_controls as ctl
from lc_controls import INK,PRINT
G='Cabin'
S='Rear No.2 seat'
L='Rear No.1 seat'
TRIM=mat('Third seat side covers',(164,141,115),0,.66)
FELT=mat('Carpeted seatback',(146,125,102),0,.96)
WEB=mat('Tumble strap',(60,55,49),0,.95)
RECESS=mat('Seat release recess',(88,76,62),0,.75)
H3=980
BX,BZ=3198,H3-20
TILT=.36
XFR,XR=2860,3296
CATCH=(2950,3200)
RAIL=(105,450)

def panel(name,p,w,h,a,b,m,slope=0,r=8,mirror=False):
    def ring(k,t):
        v,z=w*.5-k,h*.5-k
        poly=fillet(np.array([(-v,-z),(v,-z),(v,z),(-v,z)]),r,4)
        return [(p[0]+dz*slope+t,p[1]+dy,p[2]+dz) for dy,dz in poly]
    er=min(2,(b-a)*.34,w*.07,h*.07)
    loft(name,[ring(0,a),ring(0,b-er),ring(er,b)],m,G,sharp=35,mirror=mirror)

def second():
    for s,a,b,side in ((1,-92,646,'L'),(-1,-646,-98,'R')):
        y=(a+b)*.5
        # Short top leather band and carpeted back board. The passenger
        # side is the narrower section of the 60/40 second row.
        with part(L+' back board '+side,L,'estimated',38,'retaining clips','',(1,0,-TILT)):
            z=1182
            x=2497+TILT*(z-940)+106
            p=(x,y,z)
            panel('board frame',p,b-a-30,442,-5,4,TRIM,TILT,23)
            panel('felt',p,b-a-36,435,3.5,6.7,FELT,TILT,21)
            for yy in (a+48,b-48):
                pipe('welting',[(x-79,yy,967),(x-73,yy-19,979),(x-52,yy-19,1040)],1.3,WELT,G,6)
            for yy in (np.linspace(a+115,b-115,4) if s==1 else [y]):
                tube('stitched seam',[(x+TILT*(zz-z)+.6,yy,zz) for zz in (1402,1446,1507)],.92,WELT,G,6)

def floor():
    # Two latch locations per rail. The inner floor loops are especially
    # visible with the seats stowed. Each bolt stays with the floor.
    with part('Rear seat lock striker','Cargo','estimated',45,'floor hook plates','',(0,0,1)):
        for x in CATCH:
            for y in RAIL:
                box('striker seat',(x-47,y-31,775.6),(x+47,y+31,778.5),TRIM,G,1,True)
                box('recess',(x-33,y-22,778),(x+33,y+22,779.4),RECESS,G,.6,True)
                pipe('lock loop',[(x-22,y,778),(x-17,y,790),(x+17,y,790),(x+22,y,778)],4.6,STEEL,G,10,True,4)
                for dx in (-38,38):bolt((x+dx,y,778.5),6,'z',1,G,STEEL,'hook bolt',True)

def lockgear():
    # Legs, latches, side rails. Foldable inboard leg and fixed outer
    # latch are separate to show both interfaces of the seat frame.
    for i,y in enumerate(RAIL):
        name=S+' leg' if not i else S+' outer leg'
        with part(name,S,'estimated',40,'brackets and stays','',(0,0,-1),S+' cushion'):
            box('stay',(2912,y-11,800),(3238,y+11,819),TRIM,G,5,True)
            for x in CATCH:
                box('latch',(x-33,y-14,794),(x+33,y+14,825),CLIP,G,5,True)
                for dx in (-14,14):
                    box('pawl',(x+dx-9,y+6,783),(x+dx+9,y+13,810),STEEL,G,2,True)
                for dy in (-16,16):
                    box('stay end',(x-32,y+dy-3,796),(x+32,y+dy+3,821),DASH,G,2,True)
                lathe('bush',[(.5,-20),(10,-20),(10,20),(.5,20)],STEEL,(x,y,810),G,14,True)
                bolt((x,y-20,810),8,'y',-1,G,SATIN,'bolt',True)
            for x in (2911,3239):
                box('leg cover',(x-13,y-19,784),(x+13,y+19,822),TRIM,G,5,True)
            if i:
                box('outer slider',(2900,y-26,783),(3250,y-20,810),STEEL,G,2,True)
                pipe('release rod',[(3214,y-28,799),(3263,y-28,804),(3279,y-20,817),(3281,y,821)],4,BLACK,G,9,True)
    with part(S+' hook covers',S,'estimated',45,'stored in the cushion base','',(0,0,-1)):
        for x in CATCH:
            box('striker cap',(x-38,138,820),(x+38,198,827),TRIM,G,3,True)
            for k in (-37,36):
                box('lip',(x+k-2,139,804),(x+k+2,197,821),TRIM,G,1.2,True)
            for k in (141,196):
                box('flange',(x-35,k-1,804),(x+35,k+1,821),TRIM,G,.65,True)
            box('panel',(x-35,142,819),(x+35,195,823),DASH,G,2,True)
    with part(S+' stopper strap',S,'estimated',50,'stopper band','',(0,0,-1)):
        # Compact webbing in the underside recess. On the stowed inspection
        # pose the unrolled section reaches the third-row grab handle.
        box('webbing',(2890,53,814),(2913,129,816),WEB,G,.65,True)
        box('tail',(2892,46,813),(2911,62,814),BLACK,G,.35,True)
    with part(S+' release handle',S,'estimated',35,'under the cushion','',(1,0,0)):
        for y in (150,372):
            box('plinth',(3261,y-12,840),(3285,y+12,886),TRIM,G,4,True)
        pipe('strap handle',[(3280,149,862),(3301,162,862),(3312,199,862),
              (3312,323,862),(3301,360,862),(3280,373,862)],10,DASH,G,12,True,10)
        tube('leather sleeve',[(3312,195,862),(3312,327,862)],10.8,WELT,G,14,True)
        pipe('control cable',[(3280,156,854),(3276,209,827),(3192,233,820),(2993,233,820),(2932,202,821)],2.5,BLACK,G,8,True)

def base():
    with part(S+' cushion',S,'estimated',35,'seat frame','',(0,0,1)):
        box('cushion under cover',(2859,28,828),(3262,496,844),TRIM,G,7,True)
        box('frame inset',(2875,40,826),(3245,481,830),DASH,G,1.9,True)
        for y in (58,216,297,441):
            box('stiffener',(2882,y-3,823),(3241,y+3,828),TRIM,G,1.1,True)
        for y in (56,466):
            box('rail',(2868,y-13,842),(3255,y+13,874),STEEL,G,3,True)
        for x in (2900,3208):
            box('pan rail',(x-10,69,843),(x+10,452,873),BLACK,G,3,True)
        box('strap well',(2884,41,820),(2919,137,826),RECESS,G,2,True)
        # Rear moulding, return flange and folding handle.
        box('valance',(3243,41,838),(3268,483,928),TRIM,G,6,True)
        for y in (31,489):
            box('shoulder',(3179,y-11,845),(3250,y+11,963),DASH,G,5,True)
        for x in (2950,3200):
            box('hook cover well',(x-41,132,824),(x+41,202,828),RECESS,G,1.5,True)
    with part(S+' reclining adjuster',S,'estimated',30,'pivot brackets','',(0,-1,0),S+' back'):
        for y in (13,511):
            lathe('cover',[(.1,-8),(36,-8),(41,-5),(42,3),(38,7),(.1,7)],TRIM,(3201,y,961),G,28,True)
            lathe('cap',[(.1,-10),(17,-10),(18,-7),(18,9),(17,10),(.1,10)],DASH,(3201,y,961),G,24,True)
            pipe('hinge plate',[(3201,y,961),(3209,y,917),(3232,y,894)],9,STEEL,G,9,True)
        pipe('side release',[(3200,524,962),(3189,527,983),(3177,527,1025)],8,TRIM,G,10,True,8)
        box('grip',(3166,518,1008),(3189,535,1052),DASH,G,5,True)
    with part(S+' back',S,'estimated',30,'reclining adjuster','',(0,0,1),S+' headrest'):
        # Third seat back is covered in upholstery down to the hinge.
        p=BX+76+TILT*256,262,BZ+256
        panel('stitched rear cover',p,437,444,-1,2,LEATHER,TILT,20,True)
        for y in (47,477):
            pipe('piping',[(BX+TILT*z+79,y,BZ+z) for z in (58,210,330,463)],1.1,WELT,G,6,True)
        for y in (150,374):
            tube('hide seam',[(BX+TILT*z+78.4,y,BZ+z) for z in (33,77,300,476)],.78,THREAD,G,5,True)
        for y in (132,392):
            z=BZ+80
            panel('grip base',(BX+TILT*80+78,y,z),32,46,-1,10,TRIM,TILT,10,True)
        pipe('back release',[(BX+TILT*80+84,132,BZ+80),(BX+TILT*80+106,154,BZ+80),
              (BX+TILT*80+109,368,BZ+80),(BX+TILT*80+84,392,BZ+80)],8,TRIM,G,10,True)
    lockgear()

def belts(strap,belt):
    for s,side in ((1,'L'),(-1,'R')):
        with part(S+' inner belt '+side,'Seat belt','estimated',44,'inner anchorage','',(0,0,1)):
            buckle((3155,s*201,H3+10))
        with part('Rear No.2 lap belt '+side,'Seat belt','estimated',45,'center belt and inner anchorage','',(0,0,1)):
            if s>0:
                buckle((3130,126,H3+20))
            else:
                strap('lap belt',[(3180,-128,H3+2),(3154,-140,H3+36),(3104,-88,H3+34),
                        (3108,-57,H3+32),(3112,-31,H3+30)],42,(1,0,0),belt)
                box('tongue',(3098,-42,1005),(3126,-9,1010),SATIN,G,1.5)
                box('tongue slot',(3106,-25,1009),(3118,-14,1010.5),DARK,G,.5)


def quarter(yq,pill):
    with part('Quarter trim panel','Trim','estimated',35,'clips and retainers','',(0,-1,0),'Rear No.2 seat cushion; Rear door opening trim (seal)'):
        loft('cargo sill',[[(x,yq(x,1232)+a,1232+b) for a,b in
             ((0,-2),(-2,4),(4,10),(43,11),(58,6),(66,2))]
             for x in np.linspace(2620,3630,24)],pill,G,mirror=True,sharp=46)
        loft('lower return',[[(x,yq(x,775)+d,z) for d,z in
             ((-24,776),(-6,777),(3,787),(4,810))] for x in np.linspace(3266,3776,23)],
             pill,G,mirror=True,closed=False,caps=False)
        loft('edge',[[(x-d,yq(x,z)+a,z) for d,a in ((22,-1),(0,-2),(-6,4),(-9,24))]
            for z,x in ((778,3772),(896,3774),(978,3773),(1100,3717),(1236,3642))],
            pill,G,mirror=True,closed=False,caps=False)
    import lc_gate_shell
    lc_gate_shell.trim_duct()
    with part('Rear cup holder','Trim','estimated',42,'clips','',(0,-1,0)):
        # RH molded tray with two open tapered wells, rolled edges, bottom
        # liners and retaining fingers below the window sill.
        from lc_lib import mesh,triangulate,resample
        def body(x,y):return yq(float(x),1200)+y
        px=(2787,2893)
        holes=[]
        for x in px:
            y=body(x,-50)
            loop=[(x+37*math.cos(a),y+37*math.sin(a)) for a in np.linspace(0,math.tau,36,endpoint=False)]
            holes.append(loop)
            lathe_v('well',(x,y,1243),[(.1,-58),(31,-58),(34,-55),(37,-4),(40,-2),
                    (41,0),(40.6,1.3),(38,2),(36.4,1),(35,-4),(31,-53),(28,-55),(.1,-55)],TRIM,G,36,'R')
            lathe_v('liner',(x,y,1243),[(.1,-54.8),(29,-54.8),(29,-54),(.1,-54)],RECESS,G,32,'R')
            for a in np.arange(0,math.tau-.1,math.pi*2/3):
                finger=[]
                for z,r in ((1197,31),(1201,28),(1210,28),(1223,32),(1231,35)):
                    finger.append([(x+(r+t)*math.cos(a+u),y+(r+t)*math.sin(a+u),z)
                         for u,t in ((-.17,3),(-.17,1),(-.12,0),(.12,0),(.17,1),(.17,3))])
                loft('tab',finger,TRIM,G,mirror='R')
        edge=resample(fillet([(2726,-5),(2726,-86),(2736,-100),(2942,-100),
                             (2957,-88),(2957,-5)],12),7)
        rim=np.array([(x,body(x,y)) for x,y in edge])
        v,f=triangulate([rim]+holes,12)
        mesh('tray',np.c_[v,np.full(len(v),1242)],f,pill,G,mirror='R')
        rings=[]
        for k,h,i in [(1,1242,0),(1,1239,-1),(.98,1216,0),(.95,1191,4),(.84,1179,8)]:
            rings.append([(2841+k*(x-2841),y+i,h) for x,y in rim])
        loft('tray shell',rings,pill,G,mirror='R',caps=False,sharp=44)
        mesh('bottom',rings[-1],[tuple(range(len(rim)))[::-1]],pill,G,mirror='R')
    with part('Rear cooler intake grille','Trim','estimated',38,'clips','',(0,1,0),'Quarter trim panel R'):
        grille(yq,3524,3671,810,987,-1,pill)
    with part('Jack storage cover','Trim','estimated',40,'latch','',(0,-1,0)):
        def edge(x,z,d):return (x,yq(x,z)+d,z)
        loft('door',[ [edge(x,z,-5.5) for z in np.linspace(794,1122,15)]+
            [edge(x,z,-2) for z in np.linspace(1122,794,15)] for x in np.linspace(3496,3664,14)],pill,G,sharp=45)
        for x in (3495,3665):
            tube('reveal',[edge(x,z,-5.4) for z in np.linspace(797,1120,12)],.85,RECESS,G,6)
        for z in (797,1120):
            tube('reveal',[edge(x,z,-5.4) for x in np.linspace(3496,3665,12)],.85,RECESS,G,6)
        grille(yq,3512,3650,806,908,1,pill)
        y=yq(3581,1099)
        lathe('latch',[(.1,-13),(10,-13),(14,-9),(14,-2)],DARK,(3581,y,1099),G,16)
        box('thumb',(3575,y-18,1091),(3587,y-12,1107),TRIM,G,2)
        # Approximate locator graphic, not a reproduction of the jacking
        # instructions. The cabin face is toward -Y. Follow the dogleg
        # behind the quarter glass so the plate doesn't disappear into it.
        stations=sorted({*np.linspace(3520,3640,16),3530,3610,*np.linspace(3496,3664,14)[2:-2]})
        # Keep both ink and substrate on the moulded front of the door.
        # Mesh coordinates use the swapped XY order in lc_lib.to_b.
        base=np.array([yq(x,933)-7.6 for x in stations])
        top=np.array([yq(x,1061)-7.6 for x in stations])
        def paper(x,z):
            a=(z-933)/128
            return np.interp(x,stations,(1-a)*base+a*top)
        loft('label',[[(x,y,z) for y,z in ((b,933),(t,1061))]
             for x,b,t in zip(stations,base,top)],PRINT,G,caps=False,closed=False)
        for text,z,h,w in [('JACK',1044,10,56),("SEE OWNER'S MANUAL",950,5,83)]:
            ink=ctl.label(text,edge(3578,z,-8),h,w,INK,(-1,0,0))
            for v in ink.data.vertices:
                v.co.x=.001*(paper(v.co.y*1000,v.co.z*1000)-.43)
            ink.data.update()
        def mark(path,r=.62):
            points=[]
            for a,b in zip(path,path[1:]):
                for u,z in np.linspace(a,b,max(1,math.ceil(abs(a[0]-b[0])/4)),endpoint=False):
                    points.append((3578-u,paper(3578-u,z)-.59,z))
            u,z=path[-1]
            points.append((3578-u,paper(3578-u,z)-.59,z))
            tube('locating symbol',points,r,INK,G,6)
        mark([(-36,1032),(36,1032)],.42)
        mark([(-36,962),(36,962)],.42)
        mark([(-14,972),(-14,976),(-10,976),(-8,981),(-8,1006),(-6,1008),
              (6,1008),(8,1006),(8,981),(10,976),(14,976),(14,972),(-14,972)])
        mark([(-5,1008),(-5,1015),(-3,1015),(-3,1020),(-8,1020),(-8,1023),
              (8,1023),(8,1020),(3,1020),(3,1015),(5,1015),(5,1008)])
        mark([(-8,982),(-15,982),(-15,986),(-8,986)])
        mark([(-10,976),(10,976)])
        mark([(-3,991),(-3,1000),(3,1000),(3,991),(-3,991)],.45)
    with part('Jack storage lining','Trim','estimated',35,'formed in quarter trim','',(0,-1,0),'Jack storage cover'):
        # Turn all four edges into the well. The top rises behind P9
        # above the tool handle and the front wall jogs around the BP4
        # branch. The back wall separates the jack from the tail lamp.
        xs=sorted({3503.,3655.,3530.,3610.,*np.linspace(3503,3655,21)})
        zs=sorted({802.,1116.,*np.linspace(802,1116,18)})
        edge=([(x,802.) for x in xs[:-1]]+[(3655.,z) for z in zs[:-1]]+
              [(x,1116.) for x in xs[:0:-1]]+[(3503.,z) for z in zs[:0:-1]])
        lip=[[(x,yq(x,z)+.42,z) for x,z in edge]]
        rings=[]
        for y,b,t in ((681,802,1116),(693,802,1116),(702,801,1119),
               (708,794,1126),(713,790,1137),(721,790,1146),(731,790,1152),
               (740,790,1156),(746,790,1157),(753,790,1157),(782,790,1157),
               (812,790,1157),(818,796,1150)):
            def wall(x,z):
                h=b+(z-802.)/314*(t-b)
                h+=7*max(0,1-(x-3503)/15)*max(0,1-(z-802)/18)*np.interp(y,[677,683,694,701],[0,1,1,0])
                k=np.interp(y,[709,721,740,746],[0,1,1,0])
                k*=np.interp(h,[935,963,1021,1045],[0,1,1,0])
                return (x+10*k*np.clip((3520-x)/17,0,1),y,h)
            rings.append([wall(x,z) for x,z in edge])
        loft('folded lip',lip+rings[:3],pill,G,caps=False,sharp=40)
        loft('well',rings[2:],RECESS,G,caps=False,sharp=45)
        box('lining back',(3503,818,796),(3655,819.7,1150),RECESS,G)
    jack()
    import lc_accessory_wire as aux
    import lc_small_trim as trim06
    x,z=3629,1164
    y=yq(x,z)
    with part('Rear power outlet','Trim','estimated',40,'retainer and P9','',(0,-1,0),'Quarter trim panel L'):
        lathe('rear outlet sleeve',[(.1,27),(11.6,27),(12.4,24),(12.4,-3),
            (13.2,-3),(13.2,-5.5),(11,-5.5),(10.35,-4),(10.35,21),(.1,21)],SATIN,(x,y,z),G,26)
        lathe('bezel',[(12.6,2),(16.6,2),(17.6,-2),(16.2,-5.3),
              (13.3,-5.3),(12.6,2)],TRIM,(x,y,z),G,26)
        lathe('contact',[(.1,21),(4.2,21),(4.2,20),(.1,20)],trim06.BRASS,(x,y,z),G,16)
        aux.socket('P9')
    with part('Rear power outlet cover','Trim','traced',36,'hinge','',(0,-1,0)):
        trim06.cap((x,y-5.4,z),-trim06.Y,-trim06.X)


def grille(yq,a,b,z0,z1,s,pill):
    # Narrow slats follow the quarter contour, offset toward the cabin.
    def strip(z0,z1,d,m):
        loft('vent',[[ (x,s*(yq(x,z)-d-dz),z) for dz,z in ((0,z0),(2,z0),(2,z1),(0,z1))]
            for x in np.linspace(a,b,9)],m,G,sharp=27)
    strip(z0,z1,5.7,RECESS)
    for z in np.arange(z0+1,z1-1,7):
        strip(z,z+3.3,8,pill)

def jack():
    # Jack and bag behind the LH cover, OM60B63U p.277.
    x,y=3592,753
    with part('Vehicle jack','Cargo','estimated',40,'retaining bracket','',(0,-1,0),'Jack storage cover'):
        box('plate',(x-42,y-34,800),(x+45,y+34,812),DARK,G,3)
        lathe_v('barrel',(x,y,811),[(.1,0),(33,0),(32,13),(27,25),(27,128),(23,136),(.1,136)],DARK,G,20)
        lathe_v('ram',(x,y,942),[(.1,0),(19,0),(19,31),(12,35),(12,57),
               (23,57),(23,65),(.1,65)],STEEL,G,20)
        lathe_v('saddle',(x,y,1008),[(.1,-4),(25,-4),(25,5),(19,5),(14,2),(.1,2)],BLACK,G,16)
        lathe('jack screw',[(.1,-46),(9,-46),(10,-28),(10,-21)],STEEL,(x,y,842),G,14)
        box('tag',(x-17,y-28,876),(x+17,y-26,917),INK,G,.7)
    with part('Wheel tool bag','Cargo','estimated',40,'strap','',(0,-1,0),'Jack storage cover'):
        box('bag',(3513,754,805),(3550,806,1120),WEB,G,6)
        box('flap',(3512,751,1024),(3551,755,1116),BLACK,G,2)
        for z in (829,1010):
            box('keeper',(3510,749,z),(3553,808,z+15),TRIM,G,2)
        pipe('end',[(3525,780,1106),(3521,780,1127),(3530,780,1145),(3541,780,1149)],5,STEEL,G,8)
    with part('Jack holder','Cargo','estimated',45,'bracket','',(0,-1,0),'Vehicle jack; Wheel tool bag'):
        for z in (793,1013):
            box('stop',(3549,711,z),(3639,807,z+6),TRIM,G,2)
        box('support',(3550,801,794),(3639,811,1017),STEEL,G,2)
