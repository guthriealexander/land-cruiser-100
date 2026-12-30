"""Returns around the center tunnel and the cowl junction blocks.

U.S. 2006 interior photographs, console shell 58811, carpet 58510 and
kick trim 62111/62112. Stations and wall sections are estimates in mm.
Keep them on the Toyota service parts. The folded carpet and the console
can be lifted separately to expose the floor harnesses.
"""
import numpy as np
from lc_lib import loft

G='Cabin'

# x, top y and z, rolled lower edge y and z, shoulder y and z, toe y.
# At the front the flares reach the dashboard, curving past the glove
# compartment on the passenger side and clearing the accelerator at left.
RH=[
    (916,240,828,241,768,247,731,265),
    (944,248,848,245,814,250,755,267),
    (954,246,852,243,826,251,769,269),
    (978,230,851,238,831,251,785,271),
    (1005,230,852,232,834,250,794,274),
    (1019,227,856,227,833,248,796,276),
    (1030,217,859,223,831,247,797,277),
    (1045,188,862,220,829,246,798,278),
    (1064,159,862,209,825,244,796,279),
    (1090,149,861,191,821,243,794,279),
    (1108,147,861,182,818,244,793,279),
    (1117,140,860,176,816,245,792,279),
    (1122,137,860,172,815,246,791,279),
    (1158,136,862,158,808,249,782,278),
    (1190,135,864,151,800,252,764,278),
    (1230,134,867,143,790,255,745,277),
    (1262,133,869,139,779,258,722,277),
    (1285,132,870,137,765,259,706,275),
    (1305,132,871,135,753,259,694,274),
]
LH=[
    (921,201,895,202,768,210,717,239),
    (944,202,894,202,796,211,741,241),
    (972,202,887,199,807,214,758,243),
    (996,199,863,193,812,216,766,245),
    (1012,176,862,185,814,218,766,246),
    (1024,152,863,178,815,219,766,248),
    (1058,149,862,166,813,221,765,249),
    (1090,149,861,157,810,223,762,250),
    (1108,148,861,154,807,224,760,251),
    (1117,140,860,151,805,225,758,252),
    (1122,137,860,149,804,225,756,252),
    (1158,136,862,145,796,227,748,253),
    (1190,135,864,142,787,228,731,254),
    (1230,134,867,140,778,231,702,255),
    (1262,133,869,138,769,234,679,256),
    (1285,132,870,136,758,236,669,257),
    (1305,132,871,135,750,236,662,258),
]

def cheeks(finish):
    for s,table in ((-1,RH),(1,LH)):
        rings=[]
        for x,u,v,w,z,_,_,_ in table:
            w=max(w,141)
            # Softly rolled moulding from the console to the carpet seam.
            a=np.array([u,v],float)
            b=np.array([w,z],float)
            edge=[a+[-3.5,-.9],a+[.6,-1.4],a+[2,-4],
                  .84*a+.16*b+[2,0],.48*a+.52*b+[1.65,0],
                  .11*a+.89*b+[.8,0],b+[0,.7],b+[-1.8,0],b+[-4,.65]]
            rings.append([(x,s*y,h) for y,h in edge])
        loft('console side return',rings,finish,G,closed=False,caps=False,sharp=53)

def carpet(fabric):
    from lc_cabin import zfloor,over_wires
    for s,table in ((-1,RH),(1,LH)):
        rails=[]
        toes=over_wires([(x,s*(t+4),zfloor(x,s*(t+4))) for x,_,_,w,z,q,h,t in table])
        for (x,_,_,w,z,q,h,t),(_,_,foot) in zip(table,toes):
            w=max(w,141)
            rail=[(w-3.9,z+.1),(w-1.0,z-1.3),(w+2,z-2.5),
                  (.63*w+.37*q,.66*z+.34*h+3),(.27*w+.73*q,.33*z+.67*h+4),
                  (q-4,h+4),(q,h-1),(q+3,h-11),
                  (.38*q+.62*t,.5*(h+foot)-4),(t-3,foot+8),(t,foot+3),(t+4,foot-.65)]
            rails.append([(x,s*y,z0) for y,z0 in rail])
        loft('tunnel carpet return',rails,fabric,G,closed=False,caps=False,sharp=48)

def cowl(lining):
    # Inboard return above the removable fuse door. On the RH side an
    # extra fold runs up to the lower glove liner, underneath IW3.
    for side in ('R','L'):
        rh=side=='R'
        rails=[]
        for x,y,z,w,h,a,b in (
            (841,660,864,659,865,860,865),
            (854,660,854,656,860,867,858),
            (873,660,835,640,849,878,847),
            (892,660,818,627,839,889,844),
            (911,665,808,623,835,905,843),
            (926,675,800,621,831,921,842),
            (932,679,793,620,829,937,841)):
            p=[(x,y+2,z-1),(x,y,z-1),(x,y-.6,z+1)]
            if rh:
                p+=[(x,w,h),(a,602,b),(a,589,b+2),(a,584,b+5)]
            else:
                p+=[(x,max(653,w),h),(max(882,a),641,b+6),
                    (max(892,a),635,b+13),(max(898,a),634,b+24)]
            rails.append(p)
        edge=rails[-1]
        rails+=[[(x,y,z+d) for (x,y,z),d in zip(edge,(22,22,22,14,10,10,10))],
                [(944,701,842),(944,683,840),(944,669,841),(944,619,854),
                 (944,600,856),(943,590,859),(942,584,862)],
                [(944,702,876),(944,682,876),(944,667,876),(942,620,877),
                 (939,600,877),(935,590,877),(931,584,877)],
                [(934,718,904),(934,694,904),(934,667,904),(932,621,904),
                 (928,600,900),(924,590,899),(922,584,898)]]
        loft('kick upper return',rails,lining,G,closed=False,caps=False,mirror=side,sharp=48)
        # Fold the actual trailing edge into the wall to avoid a slit
        # when viewed from the glove box at a shallow angle.
        turn=[]
        for row in rails[-5:]:
            x,y,z=row[0]
            outer=float(np.interp(z,[745,800,830,888,908],[686,686,698,700,722]))+2
            rear=float(np.interp(z,[745,800,830,890,908],[941,941,944,944,927]))
            turn.append([(x,y,z),(x+.8,y+2,z),(rear+.15,outer-2,z),(rear,outer,z)])
        loft('kick aft turn',turn,lining,G,closed=False,caps=False,mirror=side,sharp=38)


def kick_step(lining):
    """Trailing foot of each cowl side trim, above the carpet binding.

    The two floor looms leave at different heights. The left side also
    clears the washer hose. Shape the underside around the uncut carpet
    and roll its outboard edge onto the top of the front scuff plate.
    """
    # Vehicle x stations and the transverse sections of the underside.
    # The molded crown follows the rise at the forward loom takeoff.
    xs=(861,866,875,883,900,918,941)
    ys=(674,680,684,696,708,720,732,744,756,762,768)
    sections={
        'L':(
            (610,611,612,621,631,633,633,629,622.5,618,615),
            (606,607,608,618,629,630,630,629,622,619,615),
            (606,607,608,617,626,629,629,628,624,619,614),
            (606,607,608,617,625,628,629,628,624,619,614),
            (606,606.5,607,616,624,624,624,624,622,617,612),
            (606,606.5,607,616,624,624,624,624,622,617,612),
            (605.6,605.9,606,615.2,622.7,622.7,622.7,622.7,621.6,616.6,611.4)),
        'R':(
            (609,612,614,624,630,633,633,628,620,617.5,614),
            (606,608,611,622,629,630,630,627,620,617,614),
            (606.6,609,612,621,627,628,628,625,619,615,613),
            (606.6,609,612,621,626,628,628,624,616,613,611),
            (606.6,609,610,620,622,623,623,622,614,611,609),
            (606.6,609,610,619,621,621,621,621,613,610,608),
            (606.2,607.9,609,617.8,619.5,619.5,619.5,619.1,611.55,608.6,605.75))}
    for side,profiles in sections.items():
        rings=[]
        for x,bottom,lift in zip(xs,profiles,(6,4,2.6,2,0,0,0)):
            top=[(674,628),(674.6,629.6),(676,630),(681,628),(688,626.5),
                 (699,627+.6*lift),(711,628.8+lift),(723,629.5+lift),
                 (734,629.1+lift),(744,628.6+lift),(751,627.1+.8*lift),
                 (756,625.2+.7*lift),(762,621.6+.55*lift),(768,617.3+.36*lift),
                 (773,615.5),(777.6,615),(778.8,614.4),(779,613.6)]
            seat=[(779,612.5),(776,612.5),(773,611.6),(771,610.5)]
            section=top+seat+list(zip(ys,bottom))[::-1]
            if x==941:
                # Turn the top over at the exposed trailing edge.
                for u,d in ((939.4,0),(940.5,.35),(941,1.1)):
                    rings.append([(u,y,z-d*min(1,(z-612.5)/2.5) if j<len(top) else z)
                                  for j,(y,z) in enumerate(section)])
            else:
                rings.append([(x,y,z) for y,z in section])
        loft('step return',rings,lining,G,mirror=side,sharp=42)

    # The cowl wall recedes inboard just before the loom takeoff. Continue
    # its foot out to the sill so the open door never reveals the bundle.
    nose=[]
    for x,y,z in ((807,777,614),(819,776,614.5),(828,774,615.2),
                  (837,771,616.5),(845,768,619),(854,765,622),(861.25,762,624.9)):
        t=(x-807)/54.25
        edge=778.25+.6*t
        section=[(y,z),(.65*y+.35*edge,.55*z+.45*(613+1.2*t)),
                 (.36*y+.64*edge,613.5+2*t),(edge-.23-1.07*t,613.3+1.6*t),
                 (edge-.14,613+1.25*t),(edge,612.7+.8*t),
                 (edge,612.35),(.5*(y+edge),612.25),(y,612.2)]
        nose.append([(x,w,h) for w,h in section])
    loft('step leading lip',nose,lining,G,mirror=True,sharp=42)


def kick_edges(lining,wall):
    """Fold the molding down to the scuff and back to the hinge pillar.

    RM0010U, Vehicle Interior, cowl side trim and front door scuff.
    Shapes fitted to the door card on the model, not a measured pattern.
    The inward-facing fuse door and the passage for the loom remain open.
    """
    # The hem follows the rounded corner of the molded wall, including
    # the change of level over the floor loom. It nests inside the sill.
    skirt=[]
    for i,(x,y,z) in enumerate(wall[5:,0],5):
        # The aft skirt beds into the crown of the step above the
        # driver's carpet and the loom. The forward end meets the sill.
        foot=float(np.interp(i,[5,6,7,8,16,19,20,21,22,24,29,34,39,43,45],
                            [552,552,557,611.65,611.65,616.4,620.8,625.5,626.1,
                             626.6,626.5,627.8,628.8,625.8,627.8]))
        d=np.array([x,y,z])
        p=np.array([float(np.interp(i,[5,6,7,8,24,26,34,40,45],
                                  [743,758,765,768,904,921,937,939,938])),
                    float(np.interp(i,[5,7,8,12,16,20,24,26,30,34,37,40,45],
                                  [781,782,780,778,768,758,752,750,749,743,732,712,680])),foot])
        u=np.array([0.,.65,0.]) if i<27 else np.array([.65,0.,0.])
        skirt.append([d,d*.71+p*.29+u*.44,d*.32+p*.68+u*.75,p,p-u*3+[0,0,-.1]])
    loft('kick hem',skirt,lining,G,closed=False,caps=False,mirror=True,sharp=44)
    # Rolled vertical flange ending behind the door seal.
    rails=[[(x,y,z),(x-3.2,y-.1,z),(x-8,y-1.2,z),
            (x-10,y-1.7,z),(x-12,y-2.4,z),(x-13,y-2.8,z)] for x,y,z in wall[0]]
    loft('kick seal return',rails,lining,G,closed=False,caps=False,mirror=True,sharp=36)
    # Upper flange turns in around the pad, leaving a shadow line along
    # its edge. Follow its bulged top instead of bridging with a plane.
    rails=[]
    for i,(x,y,z) in enumerate(wall[:35,-1]):
        a=np.array([x,y,z])
        b=np.array([x,min(y-2,float(np.interp(x,[703,727,736,764,781,823,901,930],[753,753,721,721,726,726,720,719]))),z-6])
        rails.append([a,a+[0,-1.1,-.4],a*.87+b*.13+[0,-.55,0],
                      a*.51+b*.49,b,b+[0,0,-6]])
    loft('kick upper fold',rails,lining,G,closed=False,caps=False,mirror=True,sharp=41)


def driver_finish(xl,dash):
    """Side and top returns of the removable No.1 panel below the vent.

    RM0010U RM000001ATW001X. Preserve the cutouts for the two pulls, the
    switches, the key and DLC3. The pressed reinforcement stays separate.
    """
    rings=[]
    # z, x at the dash end, external y, return at the switch bank.
    for z,x,y,k in ((846,945,705,0),(850,945,706,0),(862,945,706,0),
            (876,946,707,0),(890,945.5,710,0),(900,938,716,0),
            (912,934,718,0),(928,952,718,0),(950,980,718,0),
            (960,993,717.4,0),(964,997,717.3,.5),(966,999,717,1),
            (983,1016,715,1),(1000,1031,712,1),(1024,1044,711,1),
            (1035,1050,711,1),(1038,1053,711,1),(1039.4,1056,711,1)):
        back=xl(z)
        a=np.array([x,y],float)
        b=np.array([back-15+2*k,y],float)
        # Small radius at the outer corner sweeps into the existing knee
        # bolster. Its flat becomes the mounting land around the switches.
        face=[a,a*.85+b*.15+[0,.3],a*.38+b*.62+[0,.55],b,
              (back-9,y-.85),(back-5,703+6*k),(back-2,696+12*k),
              (back-.4,690+17.6*k),(back,686+21.35*k)]
        rings.append([(u,v,z) for u,v in face])
    loft('knee outer wing',rings,dash,G,closed=False,caps=False,sharp=47)

    # A turned undercut below the register and the combination meter.
    strips=[]
    for y,top,deep in ((445,1039.9,15),(453,1040.3,15),(505,1040.4,16),
                       (560,1040.4,18),(575,1041,20),(583,1045,22),
                       (628,1045,24),(682,1045,27),(700,1045,27),(702,1045,20),(710,1045,20)):
        strips.append([(xl(1039.4),y,1039.4),(1079.2,y,1039.83),
                       (1077,y,top),(1072,y,top+.2),(1080-deep,y,top-.3)])
    loft('knee vent reveal',strips,dash,G,closed=False,caps=False,sharp=43)

    # Close the end of the reveal and turn its leading edge up behind
    # the pad. Leave a fine joint between this piece and the register.
    loft('vent corner',[
        [(1056,711,1039.4),(1061,710,1039.4),(1073,709,1039.4),(1079.8,707,1039.4)],
        [(1058,709,1041.5),(1061,709.5,1042),(1073,709,1042),(1078,707,1042)],
        [(1060,708,1044.7),(1062,709,1044.9),(1073,709,1045),(1077,707,1045)]],
        dash,G,closed=False,caps=False,sharp=42)
    loft('vent seat',[[(u,y,1044.7),(u+.4,y,1045.65),
                        (u-2,y,1045.72),(u-3,y,1044.5)]
                       for y,u in ((585,1059),(610,1061),(680,1056),(699,1054))],
         dash,G,closed=False,caps=False,sharp=43)
    # Flexible return around the bottom of the telescoping column. Keep
    # its wheel-side margin just inside the column shroud and the top
    # below the instrument panel reveal. The vinyl stays with the knee
    # trim, exposing the tilt drive and column loom when it is removed.
    from lc_column import p
    from lc_cabin import WLEA
    def arc(z):
        return 61.4*(1-(z/72)**4)**.25
    rim=[(arc(z),z) for z in (1.1,*np.linspace(1.1,23.7,4)[1:],34.3,39,43)]
    rim+=[(y,72*(1-(y/61.4)**4)**.25) for y in np.linspace(arc(43),0,13)[1:]]
    skirt=[]
    for s in (-1,1):
        half=[]
        for i,(y,z) in enumerate(rim):
            u=s*float(np.interp(i,[0,3,4,5,6,7,8,9,10,18],
                         [74,74,74,72,70,66,62,58,54,0]))
            h=float(np.interp(i,[0,3,4,5,6,7,8,9,10,18],
                         [1039,984,957,951,947,942,937,934,933,933]))
            a=np.array([xl(h)+.11,373+u,h])
            b=p(y*s,-z,-140.2+(16*min(1,(y/34)**2) if s<0 else 0))
            row=[]
            for t,k in ((0,0),(.025,.55),(.05,1),(.15,1.7),
                     (.22,.6),(.38,-1.2),(.53,1.1),(.64,1.6),
                     (.74,1),(.84,-1.15),(.92,.6),(.98,.45),(1,0)):
                q=(1-t)*a+t*b+[0,s*k*y/61.4,-k*z/72]
                if h>1020 and t<1:q[2]=min(q[2],1039.1+max(0,q[0]-1104))
                row.append(q)
            half.append(row)
        if s>0:
            # Small upturn against the steep radius of the cluster bezel.
            rows=[]
            for x,v,h in half[0][:-1]:
                h1=float(np.interp(v,[431,435,445,447],[1054,1051,1045,1043]))
                rows.append([(x,v,h),(x,v-.5,h+.7),
                             (x,v-1.0,max(h+1,h1)-.5),(x-.4,v-1.6,max(h+1,h1))])
            loft('column reveal',rows,WLEA,G,closed=False,caps=False,sharp=47)
        skirt+=half if s<0 else half[-2::-1]
    loft('column skirt',skirt,WLEA,G,closed=False,caps=False,sharp=48)


def passenger_finish(dash):
    """Fixed glove-compartment frame and its return above the kick trim."""
    from lc_lib import smooth
    from lc_cabin import UPPER
    # Both hinge-pillar ends of the pad return to the sheet metal above
    # the cowl trim. Side skirts remain in place with the fuse trim out.
    fold=[]
    for x,y,z in ((675.4,707,1063),(675,708,1070),(674,709,1080),
                  (673,715,1114),(672.6,720,1162),(672.4,722,1191.9)):
        d=float(np.interp(z,[1040,1064,1094,1130,1192],[8,9,12,20,20]))
        fold.append([(x,y,z),(x-.32*d,y-.15,z),(x-.65*d,y-1.6,z),
                     (x-.85*d,y-3.4,z),(x-d,y-6,z)])
    for s in (-1,1):
        loft('pad pillar return',np.array(fold)*[1,s,1],UPPER,G,closed=False,caps=False,sharp=45)
    # Outer edge of the liner follows the fixed pad, which narrows
    # towards the top. The actual box turns inside these two edges.
    rails=[]
    for z in (900,924,954,960,979,999,1000,1016,1034,1035):
        y=584-max(0,z-976)*.08
        x=float(np.interp(z,[899,954,999,1035],[929,1005,1051,1070]))
        v=585*(1-.055*float(smooth(960,1120,z)))
        u=640+(float(np.interp(z,[900,960,1000,1034,1046],
                              [930,1010,1050,1070,1080]))-640)*(1-.05*(585/762)**3)
        a=np.array([x,-y,z])
        b=np.array([u,-v,z])
        rails.append([a,a*.79+b*.21+[.23,0,0],a*.39+b*.61+[.15,0,0],b])
    loft('glove frame shoulder',rails,dash,G,closed=False,caps=False,sharp=48)
    rows=[[(926,-585,900),(932,-600,900),(937,-620,900),(939,-663,900)],
          [(955,-584,890),(950,-600,890),(949,-620,890),(946,-663,890)],
          [(987,-584,878),(977,-600,878),(954,-620,877),(946,-663,876)],
          [(1004,-584,872),(997,-599,871),(971,-618,869),(945,-663,863)],
          [(1010,-584,868),(1004,-597,867),(976,-616,862),(945,-663,848)],
          [(1015,-584,864),(1002,-595,860),(974,-611,855),(945,-640,847)],
          [(1016,-584,859),(1003,-590,854),(966,-601,852),(947,-610,851)],
          [(1014,-584,854),(1004,-588,853),(965,-590,852),(951,-587,854)]]
    loft('glove frame foot',rows,dash,G,closed=False,caps=False,sharp=46)


def outlet_relief():
    """Shallow tray in front of the 12 V flap.

    Clearance is estimated from the swing of the bottom-hinged lid. The
    rounded through-cut affects all three layers of the console skin.
    The tray is attached to the console panel, not the outlet or cap.
    """
    from lc_lib import cut
    from lc_mat import BLACK
    def u(k,z,x=1119.72):
        r=5.6+k
        p=[(x,-100.4-r,z)]
        for y,h in ((-100.4,-90),(-75.6,0)):
            for a in np.radians(np.linspace(h,h+90,8)):
                p.append((1147.4+r*np.cos(a),y+r*np.sin(a),z))
        return p+[(x,-75.6+r,z)]
    cut(loft('outlet seat',[u(k,z,1110) for k,z in
             ((0,861),(0,871.1),(.28,872.8),(2,875.5),(2.5,885))],BLACK,G))
    # Rolled side walls, open at the socket end. The finger tab lies
    # just above the tray at full travel. Keep the silver edge above.
    loft('outlet tray',[u(k,z) for k,z in
         ((-1.7,864.23),(-1.7,865.62))],BLACK,G,sharp=39)
    loft('outlet tray bevel',[u(k,z) for k,z in
         ((-1.7,865.62),(-.95,865.83),(-.45,866.32),(-.19,867.21),
          (-.12,869.55),(.07,870.23),(.45,870.42),(.48,865.8),
          (.18,864.91),(-.48,864.45),(-1.7,864.23))],
          BLACK,G,closed=False,caps=False,sharp=42)
