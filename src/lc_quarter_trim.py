"""Side trim at the third row. U.S. 64-51, plates 641084H and
RM000001CM3000X / CM4000X. OM60B63U pp. 216 and 217 show different
holders. Panel dimensions and folding motion are visual estimates.
"""
import math
import numpy as np
from lc_lib import (part, box, tube, loft, lathe, lathe_x, mesh, fillet,
                    resample, offset, ccw, triangulate, smooth)
from lc_frame import rrect
from lc_mat import mat, DARK, BLACK, RUBBER, STEEL, SATIN
from lc_cargo import G, TRIM, RECESS, WEB

A='Trim'
UPPER='Quarter trim panel, upper'
LOWER='Quarter trim panel'
BOARD='Quarter trim lower board, left'
ASH='Quarter ash receptacle'
SPEAKER='Woofer with box'
HOLDER='Rear cup holder'
CUP='Folding cup holder tray'
RING='Folding cup holder ring'
BRACKET='Quarter trim bracket, left'
GRILLE=mat('Speaker knit',(149,129,110),0,.91)
WEFT=mat('Grille piping',(135,116,97),0,.88)
CONEMAT=mat('Woofer paper',(53,51,50),0,.89)
FELT=mat('Speaker box felt',(84,82,77),0,.95)
DETENT=mat('Quarter trim nail',(193,180,158),0,.53)
CX,CY,CZ=2770,715,1097
RZ=CZ+104
SLIDE=45
EDGE=(2702,3164,1017,1218)
BY=719
X,Z=np.eye(3)[[0,2]]


def upper(pill):
    # One molded return. The sill, C-pillar face and D-pillar share a
    # surface. Leave the full window open and round the turn into the glass.
    outside=ccw(resample(fillet(np.array([
        (2616,1244),(3635,1244),(3610,1302),(3544,1434),(3482,1585),
        (3433,1671),(3408,1724),(3270,1723),(3125,1705),(2990,1696),
        (2770,1705),(2615,1717),(2559,1705),(2566,1611),(2588,1415)],float),11,4),9))
    glass=ccw(resample(fillet(np.array([
        (2660,1274),(3385,1281),(3313,1613),(3291,1636),
        (2616,1668)],float),[40,60,30,23,30],8),8))
    hz=[1244,1290,1390,1500,1580,1650,1700,1740]
    def wrap(xz):
        x,z=xz.T
        # Face turns underneath the curtain, then inward at the D post.
        limit=np.interp(z,hz,[3642,3622,3578,3534,3502,3464,3434,3410])
        b=np.interp(z,hz,[670,662,643,617,597,574,552,539])
        c=np.interp(z,hz,[754,763,746,712,688,665,647,635])
        d=smooth(limit-432,limit+47,x)
        y=c+(b-c)*d-9*smooth(3220,3480,x)*(1-smooth(3500,3590,x))
        y-=np.interp(z,[1244,1320,1450,1700],[23,18,15,13])*(1-smooth(2590,2712,x))
        # Stay inside the seal return, with a small recess under the rear
        # shoulder anchor. The belt passes on the cabin side of this molding.
        y+=13*smooth(limit-100,limit-23,x)*(1-smooth(1620,1690,z))
        y+=np.clip(19*(1-((x-3440)/59)**2-((z-1577)/60)**2),0,19)
        y-=8*smooth(1660,1699,z)*(1-smooth(3010,3200,x))
        amt=smooth(2870,3010,x)*(1-smooth(3150,3280,x))*smooth(1663,1699,z)
        ends=(1-smooth(2580,2670,x)+smooth(3240,3350,x))*smooth(1660,1710,z)
        lead=(1-smooth(2571,2595,x))*smooth(1643,1685,z)
        return np.c_[x+9*lead,y-6*amt-6*ends-7*lead,z-8*amt-8*ends-5*lead]
    def lip(line,steps,m,name):
        levels=[]
        for w,h in steps:
            edge=wrap(offset(line,w))
            edge[:,1]+=h
            levels.append(edge)
        loft(name,np.stack(levels,axis=1).tolist()+[np.stack(levels,axis=1)[0]],m,G,
             mirror=True,closed=False,caps=False,sharp=42)
    with part(UPPER,A,'estimated',32,'clips','',(0,-1,0),
              'Quarter trim panel #; Assist grip, third row #'):
        xz,f=triangulate([offset(outside,4),offset(glass,-8)],22)
        sides=mesh('roof side finish',wrap(xz),f,pill,G,45,True)
        from lc_gate_shell import passage
        for sign,o in zip((1,-1),sides):
            passage(o,(3440,sign*622,1576.5),(23.5,30),36,lateral=True,corners=5.3)
        lip(glass,[(-8,0),(-4,.6),(-1,3),(0,7),(1,24),(0,33)],pill,'window reveal')
        lip(glass,[(0,33),(-1,35),(-3,35)],RECESS,'window welt')
        lip(outside,[(4,0),(1,.5),(0,3),(1,10)],pill,'closed edge')
        # A visible pull clip and blind retainers around the window.
        for i,(x,z) in enumerate([(3474,1432),(2646,1316),(2666,1616),(3130,1691),
                (3180,1680),(3370,1634),(3520,1348),(3180,1259),(2853,1258)]):
            p=wrap(np.array([[x,z]],float))[0]
            if i:p[1]+=2.8
            lathe('clip',[(.1,-.25),(7,-.25),(9,1),(8,3),(4,3),(3.5,10),
               (4,11),(2,16),(.1,16)],DETENT,p,G,12,True)
            if not i:
                lathe('button',[(.1,-4),(8,-3),(9,-1),(9,1),(.1,1)],TRIM,p,G,18,True)


def face(name,outline,holes,y,material,depth=3,spacing=14):
    loops=[ccw(resample(line,6)) for line in [outline]+list(holes)]
    xz,faces=triangulate(loops,spacing)
    mesh(name,np.c_[xz[:,0],np.full(len(xz),y),xz[:,1]],faces,material,G,40)
    for i,loop in enumerate(loops):
        a=loop if i==0 else loop[::-1]
        loft(name+' return',[[(x,y,z),(x,y+depth,z)] for x,z in np.vstack((a,a[:1]))],
             material,G,caps=False,closed=False)


def pad(label,x0,x1,z0,z1,y0,y1,r,m):
    a=min(1.22,abs(y1-y0)*.24)
    loft(label,[[(x,y,z) for x,z in rrect(x0+d,x1-d,z0+d,z1-d,r-d,5)]
          for d,y in [(a,y0),(0,y0+a),(0,y1-a),(a,y1)]],m,G,sharp=43)


def board(pill):
    # Seven screws secure the LH inset from the back, around an acoustic
    # opening, a folding cup holder and an ash receptacle. 64-51 / 74-56.
    a,b,lo,hi=EDGE
    with part(BOARD,A,'estimated',30,'7 tapping screws','',(0,-1,0),'Quarter trim panel L'):
        cont=rrect(a-5,b+5,lo-5,hi+5,15,5)
        front=rrect(CX-57,CX+57,CZ-7,CZ+112,9,4)
        ash=rrect(CX-44,CX+44,1028,1080,7,4)
        speaker=rrect(2848,3151,1032,1204,19,6)
        face('left board',cont,[front,ash,speaker],BY,pill,4)
        tube('perimeter piping',[(x,BY+1.1,z) for x,z in cont+[cont[0]]],
             1.35,RECESS,G,7,transport=True)
        # Perforated backing with a shaped opening behind the broad cloth.
        grille=fillet([(2856,1079),(2879,1044),(2984,1043),
                 (3140,1090),(3141,1193),(2876,1191)],16,5)
        face('grille cradle',rrect(2845,3154,1029,1207,20,5),[grille],BY+5,TRIM,3)
        pad('cloth grille',2848.8,3150.2,1032.8,1203.2,BY-2,BY+2.6,18,GRILLE)
        # The weave is below the viewer's pixel size at cabin scale.
        # A soft piping return keeps the cloth edge distinct as you zoom.
        piping=rrect(2851,3148,1035,1201,16.7,7)
        tube('welt',[(x,BY-2.05,z) for x,z in piping+[piping[0]]],
             .52,WEFT,G,7,transport=True)
        for x,z in ((2709,1207),(2711,1027),(2829,1030),(2843,1207),
                    (2982,1213),(3157,1207),(3157,1027)):
            lathe('mounting boss',[(3,1),(7,1),(6,12),(3,12),(3,1)],TRIM,(x,BY,z),G,12)
            lathe('screw',[(.1,2),(2.6,2),(2.6,12),(5.1,12),(5.1,14),(3,15),(.1,15)],STEEL,(x,BY,z),G,12)
        for x,z in ((2910,1209),(3040,1030),(3158,1132)):
            box('anti-rattle pad',(x-5,BY+3,z-5),(x+5,BY+7,z+5),FELT,G,1)
    # The opening through the main panel is slightly smaller than the lip.
    with part(LOWER+' L',A,'estimated',35,'clips','',(0,-1,0),
              'Jack storage cover; Rear door opening trim (seal) L; Rear No.2 seat cushion L'):
        path=resample(np.array([(a,lo),(b,lo),(b,hi),(a,hi)],float),9)
        loft('board recess',[[(x,738,z),(x,BY+6,z),(x,BY+4.2,z)]
             for x,z in np.vstack((path,path[0]))],pill,G,closed=False,caps=False)
    with part(BRACKET,A,'estimated',39,'quarter trim support','',(0,-1,0),'Quarter trim panel L'):
        for x in (3458,3473):
            loft('support', [[(x+d,y,z) for d,y in ((0,681),(0,729),(3,731),
                  (7,731),(7,726),(3,726),(3,681))]for z in (982,1080)],TRIM,G)
        box('web',(3455,679,977),(3484,683,1086),TRIM,G,2)
        for z in (997,1064):
            lathe('retainer',[(.1,-2),(6,-2),(7,2),(4,4),(4,8),(.1,8)],DARK,(3467,682,z),G,12)
    with part(ASH,A,'estimated',29,'spring catch','',(0,-1,0)):
        pad('ash rim',CX-46,CX+46,1026,1082,BY-4,BY,7,TRIM)
        pad('ash insert',CX-42,CX+42,1030,1078,BY-8,BY-4,6,pill)
        pad('finger recess',CX-32,CX+32,1061,1073,BY-9,BY-7.5,4,RECESS)
        box('pull',(CX-31,BY-12,1061),(CX+31,BY-8,1065),pill,G,1.6)
        lip=[[(x,y,z) for x,y in rrect(CX-39+d,CX+39-d,BY+1+d,BY+58-d,6-d,5)]
             for z,d in ((1032,3),(1073,0),(1075,.8),(1074,2),(1035,5))]
        loft('ash bin',lip,SATIN,G,caps=False)
        mesh('bottom',lip[-1],[tuple(range(len(lip[-1])))],SATIN,G)
        box('leaf spring',(CX-10,BY+9,1072),(CX+10,BY+54,1076),STEEL,G,.8)


def folding(pill):
    # The folded face swings down. The retaining hoop then turns out
    # of its pocket on guided trunnions. The positions at each end of
    # travel follow the owner's view, the intermediate motion is inferred.
    c,y,z=CX,CY,CZ
    with part(HOLDER+' L',A,'estimated',28,'4 screws in the lower board','',(0,-1,0),BOARD):
        frame=[[(x,k,t) for x,t in rrect(c-b,c+b,z+j,z+h,r,5)]
               for b,j,h,r,k in [(56,-6,111,8,718.4),(60,-10,115,10,716),
               (59,-9,114,9,712),(55,-6,111,8,711),(54,-6,110,6,714),
               (53,-5,110,6,737),(50,-2,107,5,741)]]
        loft('holder housing',frame,TRIM,G,caps=False,sharp=38)
        mesh('backplate',frame[-1],[tuple(range(len(frame[-1])))],pill,G)
        for sx in (-1,1):
            x=c+sx*46
            for h in (z+15,z+94):
                lathe('screw',[(.1,733),(3.6,733),(4.4,734),(4.4,736),(2.3,738),
                       (2.3,750),(.1,750)],STEEL,(x,0,h),G,12)
            lathe_x('hinge pin',(c+sx*49,y,z),[(.1,-5),(3,-5),(3,5),(.1,5)],STEEL,G,12)
            for off in (-3.9,3.9):
                box('guide rail',(x-1.7,y+12+off-1,z+55),(x+1.7,y+12+off+1,z+108),DARK,G,.8)
    with part(CUP,A,'estimated',23,'hinge pins','',(0,-1,0)):
        pad('folding tray',c-50,c+50,z-1.5,z+103,y-6,y+1,7,pill)
        pad('liner',c-44,c+44,z+6,z+98,y+1,y+2,7,TRIM)
        for sx in (-1,1):
            x=c+sx*47
            box('raised edge',(x-2,y,z+4),(x+2,y+5.2,z+93),pill,G,1.4)
        lathe_x('hinge sleeve',(c,y,z),[(.1,-44),(4,-44),(4,44),(.1,44)],TRIM,G,16)
        pad('recess',c-19,c+19,z+90,z+99,y-7.2,y-5.5,3,RECESS)
        pad('finger pull',c-22,c+22,z+97,z+104,y-10,y-5,3,pill)
    with part(RING,A,'estimated',24,'side guides','',(0,-1,0)):
        # A rigid loop with a short gap at the rear and an exposed cross
        # pin on each side of the guide. Both are part of the LH holder.
        p=[(c+40*math.sin(a),y+12,RZ-46+40*math.cos(a))
           for a in np.linspace(.55,2*math.pi-.55,52)]
        tube('keeper ring',p,3.3,BLACK,G,10,transport=True)
        for sx in (-1,1):
            tube('lever arm',[(c+sx*21,y+12,RZ-12),(c+sx*31,y+12,RZ-2),
                 (c+sx*39,y+12,RZ),(c+sx*41,y+12,RZ-40)],
                 2.7,DARK,G,9,transport=True)
        lathe_x('moving shaft',(c,y+12,RZ),[(.2,-49),(2.6,-49),(2.6,49),(.2,49)],STEEL,G,12)


def studs(yq):
    """Two exposed LH trim clips, one RH, then the push-in retainers."""
    for side,name in ((1,'L'),(-1,'R')):
        first='Rear door scuff plate '+name+'; Rear door opening trim (seal) '+name+'; Rear No.2 seat cushion '+name
        if name=='L':first+='; Jack storage cover'
        # The board already has a side suffix. Reflect the stud profile
        # only, so the clips remain attached to that same selectable part.
        def clip(profile,material,x,y,z,segments):
            lathe('clip',[(r,side*dy) for r,dy in profile],material,(x,side*y,z),G,segments)
        with part(LOWER+' '+name,A,'estimated',35,'clips','',(0,-side,0),first):
            for x,z in ([(2685,1108),(3339,1114)] if side>0 else [(3317,1079)]):
                y=yq(x,z)
                clip([(.2,-3.2),(5,-3),(5,-2.4),(8,-2.2),(9,-1.5),
                      (8,.2),(3,.3),(4.3,9),(.2,12)],TRIM,x,y,z,16)
            for x,z in ((2670,1021),(2700,1193),(3441,807),(3683,914),(3311,1052)):
                y=yq(x,z)+2.2
                clip([(.1,-.2),(8,-.2),(8.2,2),(4,3),(3.3,8),(5,10),
                      (1.8,15),(.1,15)],DETENT,x,y,z,14)


# Four mounting positions estimated from the in-car view. The last two
# coordinates follow the inside face of the quarter stamping.
MOUNTS=((2722,1121,2759,1121,876,1121),
        (2940,1210,2940,1181,865,1152),
        (3112,1023,3112,1055,892,1023),
        (3337,1173,3337,1120,863,1148))

def woofer_seats(finish,group):
    """Approximate support webs on the stationary LH inner quarter."""
    for x,z,_,_,end,h in MOUNTS:
        f=788 if x<2800 or x>3300 else 766
        rows=[]
        for d,w,t in ((f+15.8,12,z),(f+19.5,14,z),(822,13,z),
                      (end-12,15,h),(end,21,h)):
            rows.append([(x+a,d,t+b)for a,b in
                         ((-w,-12),(-w,-15),(w,-15),(w,14),
                          (w-2,14),(w-2,-12))])
        loft('quarter mounting return',rows,finish,group,sharp=35,mirror='L')
        # Captive plate facing the elastomer seats on the box.
        lathe('reinforced hole',[(3.2,0),(10,0),(12,1.5),(12,3),
              (9,5),(3.2,5),(3.2,0)],finish,(x,f+16,z),group,16,'L')

def woofer():
    # Behind the inset, along the LH wheelhouse. The face, locating ears
    # and the four-way input stay with the enclosure on removal.
    with part(SPEAKER,'Audio','estimated',42,'mounting ears and W4','',(0,-1,0),'Quarter trim panel L'):
        from lc_accessory_wire import socket
        socket('W4')
        # Toyota 86150-0W020 plus the in-car U.S. JBL view. Facing
        # the LH quarter, the white plug is below the smaller forward
        # chamber, immediately ahead of the round cone. The long neck
        # and the label end extend toward the jack compartment.
        x,y,z=2980,749,1113
        outer=np.array([(2827,1048),(2895,1036),(2959,1017),(3001,1016),
            (3104,1046),(3195,1057),(3217,1086),(3220,1162),
            (3184,1192),(3025,1196),(2989,1205),(2944,1197),
            (2893,1199),(2867,1181),(2824,1178)],float)
        shape=ccw(resample(fillet(outer,15),8))
        hole=[(x+74*math.cos(t),z+74*math.sin(t)) for t in np.linspace(0,math.tau,60,endpoint=False)]
        face('baffle',shape,[hole],y,DARK,3)
        inset=offset(shape,7)
        rings=[[(a,t,b)for a,b in loop] for t,loop in
               ((y+1,shape),(y+5,shape),(y+9,inset),(y+17,inset),(y+18,offset(shape,9)),
                (y+21,offset(shape,9)),(y+22,inset),(y+56,inset),(y+62,offset(shape,14)))]
        loft('speaker enclosure',rings,DARK,G,sharp=39,caps=False)
        mesh('back',rings[-1],[tuple(reversed(range(len(rings[-1]))))],DARK,G)
        # The foam follows the molded contour, including its flat lower
        # extension. A circular cutout exposes the recessed driver.
        gasket=ccw(fillet([(2843,1053),(2907,1039),(2958,1020),(3000,1020),
                (3080,1043),(3126,1069),(3182,1072),(3194,1092),(3194,1166),
                (3174,1183),(3015,1184),(2982,1195),(2948,1188),
                (2896,1190),(2840,1162)],13,4))
        face('foam collar',gasket,[[(x+83*math.cos(t),z+83*math.sin(t))
             for t in np.linspace(0,math.tau,60,endpoint=False)]],y-3.7,FELT,4.1,9)
        def cavity(rows):
            shell=[]
            for u,a,b,v,w in rows:
                shell.append([(u,j,k)for j,k in rrect(v,w,a,b,7,4)])
            loft('molded chamber',shell,DARK,G,sharp=38)
            for sg in (1,-1):
                lip=[]
                for u,a,b,v,w in rows:
                    i=v+.36*(w-v)
                    j=b if sg>0 else a
                    lip.append([(u,i+m,j+sg*n) for m,n in
                               ((-2,-1),(-2,.6),(-1,1.7),(2,1.7),(2,-1))])
                loft('weld flange',lip,DARK,G,sharp=45)
        # Offset the short forward chamber so the folded cup and the
        # ash insert can still be withdrawn from the trim in front of it.
        cavity([(2744,1099,1177,787,816),(2750,1063,1182,783,817),
                (2779,1057,1186,781,817),(2820,1056,1180,778,816),
                (2833,1055,1179,761,810),(2851,1053,1178,759,806)])
        box('connector boss',(2818,777,1056.5),(2842,798,1079),DARK,G,2)
        cavity([(3181,1060,1183,759,806),(3217,1071,1182,756,806),
                (3244,1094,1188,757,801),(3265,1102,1192,762,799),
                (3291,1099,1193,763,798),(3310,1084,1180,765,796),
                (3320,1051,1154,768,796),(3327,1023,1143,771,795),
                (3372,1010,1142,772,794),(3395,1010,1141,775,793)])
        pad('maker label',3334,3374,1091,1117,771,773,3,BLACK)
        pad('label tab',3338,3349,1099,1109,769,771,1,DETENT)
        # Cone, dust cap, surround, stamped basket and magnet.
        for name,profile,m in (
            ('land',[(72,1),(72,-4),(74,-6),(79,-6),(81,-3),(81,0),(72,1)],DARK),
            ('roll',[(59,3),(60,-2),(63,-6),(67,-7.5),(70,-6),(72,-2),(73,0)],RUBBER),
            ('cone',[(60,1),(45,9),(24,18),(20,18),(14,12),(8,9),(.1,8)],CONEMAT),
            ('basket',[(72,0),(75,2),(75,8),(49,37),(32,37),(32,35),(47,34),(70,7)],STEEL),
            ('magnet',[(.1,36),(43,36),(44,38),(44,54),(41,55),(.1,55)],BLACK)):
            lathe(name,profile,m,(x,y,z),G,44)
        for n in range(4):
            t=(n+.5)*math.pi/2
            lathe('driver screw',[(.1,-8),(3.6,-8),(4,-6),(4,-5),(.1,1)],
                  STEEL,(x+76*math.cos(t),y,z+76*math.sin(t)),G,12)
        # Four radial strips on the cone, inside the compliant roll.
        for sign in (-1,1):
            for edge in (-1,1):
                tube('cone strip',[(x+sign*r*.92,y+d,z+edge*r*.39)
                     for r,d in ((23,16.7),(32,13),(47,7),(57,2))],
                     1.3,SATIN,G,7)
        # Ribbed mounting ears. The supporting returns behind the ears
        # approximate the inner quarter pressing, absent from the outer
        # shell measurements. Keep the fastener seats integral to the box.
        for u,v,d,e,_,_ in MOUNTS:
            fore=788 if u<2800 or u>3300 else 766
            arm=np.array([d-u,e-v],float)
            normal=np.array([-arm[1],arm[0]])/np.linalg.norm(arm)
            def tab(t,a,k):return (u+t*arm[0]+normal[0]*a,k,v+t*arm[1]+normal[1]*a)
            loft('ear',[[tab(t,a,k) for a,k in ((-r,fore),(r,fore),(r,fore+5),(-r,fore+5))]
                 for t,r in ((-.19,9),(0,14),(.44,16),(1,22))],DARK,G,sharp=42)
            for sg in (-1,1):
                loft('mount rib',[[tab(t,a*sg,k)for a,k in ((10,fore),(12,fore),(12,fore-h),(10,fore-h))]
                    for t,h in ((0,2),(1,9))],DARK,G)
            lathe('mounting collar',[(3,-1),(9,-1),(10,1),(9,7),(3,7),(3,-1)],
                  STEEL,(u,fore,v),G,16)
            lathe('isolator',[(3,5),(9,5),(11,7),(11,13),(8,16),(3,16),(3,5)],RUBBER,(u,fore,v),G,14)
            lathe('mount bolt',[(.1,-7),(5.4,-7),(5.4,-2),(7,-2),(7,-1),
                  (2.8,-1),(2.8,24),(.1,24)],SATIN,(u,fore,v),G,6)


def details(yq,pill):
    board(pill)
    folding(pill)
    studs(yq)
    woofer()
