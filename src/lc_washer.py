"""Washer hardware, paired front horns and wiper linkage for a left-hand
drive US 100. Locations per EM0011U engine routing and RM0010U 906000X,
3O6002X and A02000X. Hose bends and hidden surfaces are approximate.
The front and rear outputs share W1, see FWW and RWW circuit plates.
"""
import math
import numpy as np
from lc_lib import part,lathe_x,lathe_v,loft,tube,pipe,box,bolt,fillet,cut
from lc_frame import turn
from lc_engine_plugs import connector
X,Y,Z=np.eye(3)
from lc_mat import mat,STEEL,SATIN,BLACK,DARK,ALLOY,RUBBER,RESERV
from lc_engine import HOSE,BOLT,PLASTIC
from lc_bay_detail import plate,INK,TIN
G='Engine bay'
TRUNK=mat('Washer loom',(42,41,40),.11,.63)
J='Washer'
HOSE_A=(511,726,1153)
HOSE_B=(432,548,1218)
W='Wipers'
F='Front body'
MOLD=mat('Washer bottle HDPE',(193,195,177),0,.6)
SHIELD=mat('Washer protector',(57,58,56),.07,.78)
ARM=mat('Wiper link galvanizing',(129,125,112),.56,.52)
SHELL=mat('Horn scroll',(40,43,43),.12,.52)
def washer():
    import lc_washer_jar as jar
    jar.tank()
    jar.shield()
    with part('Washer jar filter',J,'estimated',36,out=(0,0,1),move='Washer jar cap'):
        p=(-488,478,1020)
        lathe_v('screen cup',p,[(10.5,-18),(12,-18),(12.8,10.8),(14.8,11.4),
            (14.8,13.7),(11.9,13.7),(10.5,-17)],MOLD,G,28)
        for off in np.arange(-9,10,1.8):
            w=math.sqrt(11.3**2-off**2)
            tube('screen',[(-488-w,478+off,1002),(-488+w,478+off,1002)],.35,SATIN,G,6)
            tube('screen',[(-488+off,478-w,1002.5),(-488+off,478+w,1002.5)],.35,SATIN,G,6)
    with part('Windshield washer hose, supply',J,'estimated',80,out=(0,0,1)):
        # The supply stops inside the left apron. Only the free bend
        # between this support and the hood moves relative to both ends.
        jar.feed(0,[(-668,610,749),(-616,611,788),(-607,619,823),(-604,625,850),
             (-570,676,864),(-499,716,883),(-482,722,952),(-468,732,1018),
             (-320,728,1043),(-219,732,1053),(-162,736,1060),(-88,736,1072),(48,736,1088),
             (151,734,1088),(342,728,1100),
             (474,731,1112),(500,730,1126),HOSE_A],3.6,15)
        for x,y,z in [(-320,728,1043),(-219,732,1053),(151,734,1088),(342,728,1100)]:
            lathe_x('clip',(x,y,z),[(3,-5),(6,-5),(6,5),(3,5),(3,-5)],BLACK,G,10)
            plate('shoe',(x,y+5,z),(9,6,7),DARK,1.5)
        tube('sleeve',[(506,728,1142),HOSE_A],5.9,BLACK,G,14)
        plate('retainer',(510,741,1158),(11,29.4,8),DARK,1.5)
    with part('Windshield washer hose, joint','Hood','estimated',76,
              out=(0,1,0),strut=[HOSE_A,HOSE_B]):
        # The amount of free hose is illustrative. The viewer follows
        # the fixed apron exit at one end and the hood at the other.
        pipe('hose',[HOSE_A,(498,701,1166),(473,663,1170),
             (445,609,1175),(430,573,1194),HOSE_B],3.6,HOSE,G,12,False,7)
def nozzles():
    from lc_panels import HOODF
    # Underskin loom in the gap immediately below the insulating pad.
    def under(x,y,drop=44):
        p=HOODF(HOODF.inv([(x,y)],(0,1)))[0]
        return np.array([x,y,p[2]-drop])
    def fixed(n,y):
        p=under(392,y,0)
        lathe_v(n,p,[(.1,-15),(4,-15),(5,-2),(10,-1),(10,3),(8,6),(4,8),(.1,8)],BLACK,G,16)
        for a in (-3,3):
            lathe_x('orifice',p+[7,a,4],[(.1,0),(1.55,0),(1.5,1.8),(.1,2)],STEEL,G,10)
        tube('stem',[p-[0,0,14],p-[0,0,41]],3.5,DARK,G,9)
        return p-[0,0,41]
    with part('Washer nozzles',J,'estimated',36,out=(0,0,1)):
        ends=[fixed('nozzle',s*250) for s in (1,-1)]
    with part('Windshield washer hose, hood',J,'estimated',65,out=(0,0,-1)):
        # Catalog 85373 and related branches. Illustrate the tee and
        # separate nominal 560 mm cross-run and two 160 mm legs. Check
        # routing, model split and original hose lengths on the truck.
        left=under(236,279,47)
        right=under(236,-279,47)
        pipe('feed',[HOSE_B,(420,521,1230),under(394,478,46),
             under(322,408,47),under(263,359,47),left],3.6,HOSE,G,10,False,12)
        tube('sleeve',[HOSE_B,(426,534,1224)],5.75,BLACK,G,14)
        pipe('cross',[left]+[under(236,y,47) for y in (170,80,0,-80,-170)]+
             [right],3.35,HOSE,G,10,False,12)
        for side,joint,end in zip((1,-1),(left,right),ends):
            pipe('leg',[joint,under(291,272*side,47),
                 under(354,261*side,45),end],3.3,HOSE,G,10,False,8)
            plate('union',joint,(12,18,10),INK,2)
        for x,y in ((236,-184),(236,12),(236,196),(270,364)):
            p=under(x,y,47)
            plate('clamp',p,(11,8,10),DARK,1.8)
            tube('clip foot',[p+np.array([0,0,4]),p+np.array([0,0,16])],2.3,BLACK,G,8)
def horns():
    # RM0000013O6002X front elevation. Both sit to the right of the
    # latch. LH is the higher pitch unit nearer the vehicle centerline.
    for name,y in [('high',-88),('low',-289)]:
        x,z=(-695 if y>-100 else -687),944
        with part('Horn, '+name,F,'estimated',33,out=(-1,0,0)):
            lathe_x('driver',(x,y,z),[(.1,-5),(17,-5),(31,1),(39,2),(39,6),
                 (41,6),(41,10),(34,16),(19,19),(.1,19)],BLACK,G,30)
            lathe_x('band',(x,y,z),[(37,3),(42,3),(42,6),(37,6),(37,3)],DARK,G,32)
            a=np.linspace(.5,5.8,39)
            path=np.c_[np.full(len(a),x+5),y+(50-4*a)*np.sin(a),z-(50-4*a)*np.cos(a)]
            path=np.vstack([[x+5,y+23,z-59],path])
            tube('scroll',path,np.linspace(23,12,len(path)),SHELL,G,16,False,(1,.47),up=(1,0,0),transport=True)
            # Oval downward facing trumpet lip.
            path=fillet(np.array([[-8,-22],[9,-22],[9,22],[-8,22]],float),6,4)
            loft('mouth',[[(x+6+i*scale,y+23+j*scale,h) for i,j in path]
                           for h,scale in ((898,.84),(887,1),(884,1.1),(880,1.1),(880,.96),(889,.84))],
                 BLACK,G,sharp=35)
            tube('bracket',[(x+7,y,z+30),(x+8,y,1029),(x+12,y,1054)],8.4,ARM,G,10,False,(1,.31),up=(1,0,0))
            lathe_x('spacer',(x+11,y,1054),[(.1,0),(7,0),(7,-673-x),(.1,-673-x)],DARK,G,14)
            bolt((x+7,y,1054),7,'x',-1,G,BOLT)
            plate('spade',(x+6,y-41,z-5),(13,15,19),DARK,1.3)
            plate('rubber boot',(x+6,y-53,z-5),(13,13,15),SHIELD,2)
def wipers():
    # Short motor crank into the plenum, tie rod between pivots.
    with part('Windshield wiper motor',W,'estimated',36,out=(-1,0,0)):
        # On the LHD truck the black can lies across the cowl, with
        # its connector pointing outboard. The short output spindle
        # remains on the crank axis under the plenum opening.
        plate('mount',(581,-453,1130),(29,102,75),ALLOY,10)
        plate('gear cover',(550,-454,1128),(37,87,66),ALLOY,8)
        plate('motor socket',(528,-495,1131),(18,36,27),BLACK,6)
        lathe_x('cover',(534,-458,1130),[(.1,-10),(29,-10),
                 (35,-8),(37,-6),(37,12),(.1,12)],SATIN,G,30)
        lathe_x('cap',(523,-458,1130),[(.1,-8),(28,-8),(33,-5),
                 (33,-2),(34,0),(33,2),(.1,2)],ARM,G,32)
        for a in np.linspace(0,math.tau,5,endpoint=False):
            p=(515.4,-458+28*math.cos(a),1130+28*math.sin(a))
            lathe_x('staking',p,[(.1,-1.8),(2.65,-1.8),(3.1,.1),(.1,.1)],SATIN,G,12)
        p=np.array([496.,-425.,1132.])
        d=np.array([-.088,.997,-.132])
        d/=np.linalg.norm(d)
        tube('motor saddle',[(532,-446,1132),(512,-436,1132),p],
             (19,19,18),ALLOY,G,20,transport=True)
        turn('motor',p,d,[(-12,.1),(-12,27.3),(-6,29),(-1,29.5),(2,28.1),
             (7,27.5),(11,27.9),(69,27.9),(73,27.4),(82,22),(84,17),
             (85,10),(90,8.4),(91,6.5),(91,.1)],BLACK,32)
        for t in (-3,8,67):
            turn('band',p,d,[(t,27.3),(t,28.6),(t+2.,28.7),(t+2.1,27.3)],
                 STEEL if t<0 else ARM,26)
        tube('driven hub',[(562,-439,1130),(575,-418,1139),(576,-418,1160)],
             (18,15,14),ALLOY,G,20,transport=True)
        for y in (-497,-400):
            for z in (1096,1166):
                lathe_x('bush',(565,y,z),[(4,-15),(12,-15),(12,35),(4,35),(4,-15)],RUBBER,G,14)
                bolt((550,y,z),6,'x',-1,G,BOLT)
        # F5 in EM0011U FWW p.1. Lower row high speed and earth.
        connector('F5','Engine room No.2 wire, right',(520,-516,1132),X,Z,
                  (520,-545,1132),30,22,{1:'L-B',2:'L',3:'L-W',4:'L-R',5:'W-B'},17)
        tube('drive',[(576,-418,1160),(576,-418,1200)],8,STEEL,G,14)
    with part('Windshield wiper link',W,'estimated',42,out=(0,0,1),
              move='Windshield wiper motor; Cowl top ventilator louver'):
        import lc_hood
        lc_hood.link(ARM)

def rearwash():
    """Show the rear feed between the pump and nozzle.

    Joins around the sill and pillar represent a possible path, not the
    position of factory fittings. Neither a drill guide nor hose lengths.
    """
    import lc_hatch as gate
    with part('Rear washer hose, body',J,'estimated',125,out=(0,1,0)):
        # Inboard of the wheelhouse, up to the left cowl.
        import lc_washer_jar as jar
        front=[(-625,644,752),(-618,652,800),
             (-602,641,810),(-606,643,852),(-568,694,856),
             (-490,724,870),(-458,723,941),(-455,732.4,987),(-437,732.6,1014),(-388,730,1025),(-320,728,1031),
             (-162,736,1045),(-88,736,1058),(48,736,1073),(151,734,1074),(342,728,1087),
             (469,727,1089),(545,691,1068),(587,670,1014)]
        # Pass outboard of the dash harness, then under the sill carpet.
        # The illustrated route stays inboard of the wheel arch until
        # it can turn behind the quarter trim ahead of the jack bin.
        sill=[(618,668,1009),(652,703,988),(659,776,955),(660,797,914),
           (660,795,878),(664,785,840),(676,775,817),(687,766,801),(695,757,790.5),(724,751,755),
           (757,752,717),(778,754,693),(790,755,682.4),(829,756,642),(866,755,607),(889,756,604),(918,755,608),
           (1232,756,609),(1550,756,613),(1930,756,613),(2032,758,612),(2074,758,612),
           (2109,766,628),(2160,768,673),(2195,763,694),(2268,759,692),
           (2304,754,684),(2312,745,680.55),(2320,735,680.55),(2336,707,682),
           (2368,660,683),(2390,628,685),(2404,612,689),(2424,593,720),(2470,575,754),(2542,562,781),
           (2670,560,793),(2836,562,801),(3028,547,800),(3087,545,840),(3110,546,866),
           (3148,598,898),(3200,694,916),(3280,727,948),(3380,734,1040),
           (3425,736,1192),(3490,726,1298),(3532,710,1342),
           (3498,697,1510),(3450,647,1662),(3407,579,1768),
           (3393,529,1778),(3390,469,1784),(3394,352,1782),(3401,245,1773),
           (3426,215,1770),(3440,211,1760),(3446,211,1750),(3468,211,1740)]
        jar.feed(1,front+sill,3.15,14)
        for x,y,z in [(-320,728,1031),(790,755,682.4),(1550,756,613),(3380,734,1040)]:
            plate('coupling',(x,y,z),(10,8,8),INK,1.6)
        lathe_x('grommet',(605,670,1012),[(3.4,-9),(9,-5),(12,1),(9,6),(3.4,8)],RUBBER,G,14)
    a,b=(3468,211,1740),(3496,211,1762)
    with part('Rear washer hose, joint','Hatch','estimated',48,out=(0,0,1),strut=[a,b]):
        tube('hose',[a,b],4,RUBBER,G,10)
        for f in (.02,.89):
            c=np.array(a)+(np.array(b)-a)*f
            tube('grommet',[c,c+[7,0,0]],6.7,BLACK,G,12)
    p=gate.hp(-281,1748,0)
    with part('Rear washer hose, hatch',J,'estimated',52,out=(-1,0,0),move='Center back door garnish'):
        pipe('feed',[b,(3525,197,1773),(3547,178,1767),(3558,158,1756),
            gate.hp(120,1753,41),gate.hp(-42,1754,38),gate.hp(-201,1757,30),
            gate.hp(-281,1748,25),gate.hp(-281,1748,12)],3.25,HOSE,G,9,False,10)
        lathe_x('fitting',p,[(.1,-18),(5,-18),(5,-10),(.1,-10)],INK,G,12)
    with part('Rear washer nozzle',J,'estimated',47,out=(1,0,0),move='Center back door garnish'):
        lathe_x('jet',p,[(.1,-14),(4,-14),(4,-3),(10,-1),(10,4),(6,8),(.1,8)],BLACK,G,16)
        q=np.array(p)+[5,0,-4]
        tube('spray head',[q,q+[2,0,-4]],3.4,DARK,G,12)
        tube('orifice',[q+[2,0,-4],q+[2.1,0,-4.3]],1.1,STEEL,G,8)
