"""US MY06 dash and floor junctions, EWD EM0011U InpaneL-P3/W2 and BodyL-P1.

Pins use the published mating-face diagrams, viewed here from the back.
For a joint marked by letter Toyota specifies a common group, not an
individual hole in it. Representative colors are restricted to the
circuits traced in the viewer. Spare positions are unassigned.
"""
import numpy as np
from lc_lib import part,loft,tube,curve
from lc_mat import BLACK
import lc_connectors as plugs
from lc_engine_plugs import lead
from lc_power_leads import neck

X,Y,Z=np.eye(3)
G='Wiring'
WHITE,GRAY=plugs.SHELL,plugs.LOCK
PANEL='Instrument panel integration wire'
DASH='Dash wire'

# Group colors. InpaneL-P3, GP, AHCS, ABS, SL, ECS, ECT, IS, SH, ILL,
# AC-FRO/REA, TPWS, MPX-CAN and MPX-BEA. Some circuits have several
# take-offs. The cap joins the group inside the housing.
JOINT={
    'J1':{'A':'W-B'}, 'J3':{'A':'W-B'}, 'J4':{'A':'B-R'},
    'J6':{'A':'SB'}, 'J8':{'A':'G-W','B':'W-B','C':'R','D':'W-B'},
    'J11':{'A':'W-B'},'J12':{'A':'SB'},'J14':{'A':'SB','B':'SB'},
    'J17':{'D':'BR','A':'L-R'}, 'J25':{'H':'W-B','C':'Y-G','G':'V',
     'A':'L-Y','E':'R-B','F':'GR'},'J26':{'A':'R-B','E':'L-Y','H':'GR'},
    'J27':{'A':'B-R'},
    'J18':{'E':'W-B','A':'R-G','B':'B-R','D':'W-G'},
    'J19':{'D':'W-B','C':'R-G','B':'B-R','E':'W-G'},
    'J20':{'E':'L-W','A':'R-L','B':'B','D':'G'},
    'J21':{'D':'L-W','C':'R-L','B':'B','E':'G'},
    # J28 has numbered terminals. See the ten-row insert in P3 sheet 4.
    'J28':{18:'Y',28:'Y',17:'R-W',27:'R-W',75:'V-W',55:'V-W',91:'GR',72:'GR',84:'B-W',74:'B-W',
           89:'W-B',80:'W-B',90:'W-B',64:'B-W',65:'V-W',67:'P-B',57:'P-B'}}
# In-line plugs on the Dash wire. Id1 and Id3 are separate from ID3.
INLINE={
    # EM0011U POS 1. The second positions are present in the EWD face
    # but no wire is inferred for those cavities from this circuit.
    'Ia2':{1:'G-R'}, 'Ib1':{1:'W-B'},
    'Ia3':{3:'B',2:'B-R',7:'W-L'},
    'Ia4':{6:'R-L',7:'B-R',8:'B-R',1:'G',10:'G-R',3:'B',2:'B-R'},
    'Ic2':{5:'P-L',4:'P-B'},
    'Id1':{1:'L-R',2:'BR',5:'B-R',4:'Y-B'},
    'Id3':{3:'W',8:'G-W',1:'G-W',2:'G-R'}}

def latch(f,w,h,col):
    for sign in (-1,1):
        x=3.3*sign
        loft('guide rail',[[f(x+a,b+h/2,c) for a,b in
            [(-.68,-1),(.68,-1),(.68,2),(-.68,2)]] for c in (-5,1.3)],col,G)
    loft('release',[[f(a,b+h/2+lift,c) for a,b in
            [(-2.2,0),(2.2,0),(2.2,1.18),(-2.2,1.18)]]
            for c,lift in [(-4,.1),(1.9,.45),(5.5,1.6),(6.7,1.6)]],col,G)

def inline(code,p,u,v,w,h,length,color=WHITE):
    """Both housings and cavity grids in the local branch frame."""
    f=plugs.frame(p,u,v)
    for a,b,m,scale in [(-.42,-.05,color,.95),(-.12,.025,color,1.02),
                        (.024,.08,plugs.INS,.87),(.075,.42,color,.91)]:
        plugs.collar(f,'plug shell',length*a,length*b,w*scale,h*scale,1.5,m)
    for sign,which in ((1,0),(-1,1)):
        side=plugs.frame(p,u*sign,v)
        plugs.collar(side,'locking insert',length*.407,length*.5,w-2,h-1.8,1,color)
        plugs.blank(side,code,w-3.3,h-3,length*.5,which)
    latch(f,w,h,color)

def housing(code,p,u,v,w,h,length,col):
    f=plugs.frame(p,u,v)
    if code=='J28':
        # P3 draws ten banks of ten, with guide slots on both ends.
        plugs.collar(f,'junction stack',-length/2,length/2-3,w,h,1.6,col)
        plugs.collar(f,'cap flange',-length/2-1,-length/2+2,w+1,h+1,1.4,GRAY)
        for k in range(10):
            t=h/10*(4.5-k)
            g=plugs.frame(p+t*v,u,v)
            plugs.collar(g,'terminal bank',length/2-3.2,length/2,w-.6,h/10-.48,.5,col)
            for sign in (-1,1):
                rail=plugs.frame(p+t*v+sign*.406*w*u,u,v)
                plugs.collar(rail,'key',length/2-.17,length/2+.16,4.5,1.6,.38,GRAY)
        plugs.blank(f,code,w*.56,h-1.55,length/2)
        return
    plugs.collar(f,'junction shell',-length/2+.6,length/2-1.6,w,h,1.5,col)
    plugs.collar(f,'shorting cap',-length/2-1,-length/2+2.5,w+1,h+.9,1.45,col)
    plugs.collar(f,'cap edge',-length/2+2.2,-length/2+2.8,w+.4,h+.3,1.3,plugs.INS)
    plugs.collar(f,'rear lock',length/2-2,length/2,w-1.1,h-1.3,1.2,col)
    plugs.blank(f,code,w-2.75,h-2.6,length/2)
    latch(f,w,h,col)

def fan(code,p,u,v,w,h,length,colors,tail,r,which=0):
    f=plugs.frame(p,u,v)
    w,h=(w*.56,h-1.55) if code=='J28' else ((w-2.75,h-2.6) if code[0]=='J' else (w-3.3,h-3))
    pts,pitch=plugs.centers(code,w,h,which)
    rr=min(.78,.292*pitch)
    # Keep the unwrapped tips inside the final ferrule.
    scale=min(.30,r*1.27/max(w,h))
    for (n,*_),(a,b)in zip(plugs.CAV[code][0][which+2],pts):
        col=colors.get(n)
        if not col:continue
        z=length/2
        q=tail+scale*(a*u+b*v)
        start=f(a,b,z+.11)
        path=curve([start,f(a,b,z+2.2),.57*f(a,b,z+3.6)+.43*q,q],1.9)
        lead(code+' tail',path,col,(v if b>=0 else -v)+.22*u,rr)


# p is housing center. u,v are the left-right and bottom-top directions
# viewed from the wire side. Their cross product points down the leads.
# Dimensions and breakouts are measured to fit the model, in millimeters.
FIXED={
'J1': ((811,687,855),Y,Z,18,9,14,BLACK),
'J3': ((913,438,1116),Y,Z,18,9,14,BLACK),
'J4': ((970,330,1098),-Y,Z,18,9,14,BLACK),
'J6': ((924,413,1059),Y,Z,36,15,16,GRAY),
'J8': ((928,129,1182),X,Z,25,12,16,WHITE),
'J11':((1008,-245,1082),X,Z,25,12,16,WHITE),
'J12':((911,-568,1176),-X,Y,35,15,17,GRAY),
'J14':((945,-613,1172),-X,Y,35,15,17,WHITE),
'J17':((938,-332,1007),-Y,Z,34,15,17,WHITE),
'J18':((1120,75,819),Y,Z,26,8.4,13,GRAY),
'J19':((1120,75,833),Y,Z,26,8.4,13,GRAY),
'J20':((1120,-59,819),Y,Z,26,8.4,13,WHITE),
'J21':((1120,-59,833),Y,Z,26,8.4,13,WHITE),
'J25':((3305,-675,843),Y,Z,34,15,17,WHITE),
'J26':((3285.5,-675,843),-Y,Z,34,15,17,WHITE),
'J27':((938,-339,982),-Y,Z,18,9,14,BLACK),
'J28':((973,-677,1046),-Y,Z,46,46,22,WHITE),
'Ia2':((888,311,1138),-X,Z,14,10,19,WHITE),
'Ib1':((973,-154,1050),-Y,X,14,10,19,WHITE),
'Ia3':((887,314,1118),-X,Z,21,14,22,WHITE),
'Ia4':((887,309,1096),-X,Z,26,15,23,WHITE),
'Ic2':((955,209,989),-X,Z,21,11,21,WHITE),
'Id1':((987,-345,1067),-X,Z,19,11,21,WHITE),
'Id3':((1016,-346,1078),-X,Z,21,14,22,WHITE)}
# Keep the rear junction at the right quarter separate from BW1.
# J18/J19 and J20/J21 are paired at the lower center stack.
NODE={k:('JC'+k[1:] if k[0]=='J' else k)for k in FIXED}
NODE.update(J19='JC18',J21='JC20')
POINTS={NODE[k]:a[0] for k,a in FIXED.items() if k not in ('J19','J21')}
POINTS.update(JC18=(1138,75,826),JC20=(1138,-59,826),JC6=(943,413,1059),
              DLB=(905,257,1115),DLC=(890,125,1178),
              DRA=(931,-165,1171),DRB=(978,-267,1096),DRC=(978,-523,1096),DRT=(935,-540,1145),
              DRE=(972,-236,1069),DRM=(948,-245,1017))
# The four right-dash circuits share one sleeve before separating
# behind the top of the center stack. Id plugs lie below this sleeve.
SEGMENTS=[
 (DASH,10,'DJ',[(922,342,1087)],'DLB'),
 (DASH,10,'DLB',[(882,240,1155),(863,221,1179),(866,169,1180)],'DLC'),
 (DASH,10,'DLC',[(903,78,1183),(906,46,1176)],'DC'),
 (DASH,10,'DC',[(932,-24,1175),(929,-72,1185),(924,-150,1185)],'DRA'),
 (DASH,10,'DRA',[(935,-163,1149),(946,-168,1122),(957,-185,1107),(967,-211,1107),(978,-239,1099)],'DRB'),
 (DASH,10,'DRB',[],'DRC'),
 (DASH,10,'DRC',[(973,-535,1096),(955,-541,1108),(943,-548,1119)],'DR'),
 (DASH,6.6,'DR',[],'DRT'),
 (DASH,7.4,'DRA',[(937,-165,1147),(947,-172,1120),(958,-186,1108),(967,-203,1098)],'DRE'),
 (DASH,3.2,'DRE',[(982,-255,1044),(982,-361,1044),(990,-382,1021),(1002,-381,996)],'A27'),
 (DASH,6.6,'DRE',[],'DRM'),
 (DASH,4,'DRM',[(940,-246,942),(943,-245,892)],'EVS'),
 (DASH,5,'DRM',[(926,-194,1002),(916,-188,968)],'ANT30')]

# Harness side groups. A branch ends at the wire-entry face. The
# tracer reaches the middle of a paired plug to switch sides.
BRANCH={
 'J1':('KL',DASH,2.5,[(841,670,818),(839,672,844),(838,682,855)]),
 'J3':('J5',DASH,2.4,[(950,456,1080),(942,441,1098),(937,438,1116)]),
 'J4':('DJ',DASH,3,[(940,327,1083),(945,330,1098)]),
 'J8':('DLC',DASH,3.3,[(902,102,1189),(928,102,1182)]),
 'J11':('DRB',DASH,3.1,[(992,-279,1096),(1008,-279,1083),(1008,-268,1082)]),
 'J12':('DRT',PANEL,3.3,[(914,-551,1145),(911,-568,1150)]),
 'J14':('DRT',PANEL,3.5,[(941,-572,1143),(945,-613,1145)]),
 'J17':('EU','Engine wire',3.6,[(893,-381,1011),(899,-362,1011),(907,-334,1007),(914,-332,1007)]),
 'J25':('RQ','Floor No.2 wire',3.6,[(3342,-697,813),(3339,-675,837),(3329,-675,843)]),
 'J26':('Qcam','Floor No.2 wire',3.3,[(3254,-666,826),(3254,-675,843)]),
 'J27':('EU','Engine wire',3,[(892,-384,1003),(898,-365,994),(907,-339,982),(914,-339,982)]),
 'J28':('DRT',DASH,5.8,[(926,-576,1150),(924,-651,1147),(913,-675,1100),
                         (919,-677,1052),(934,-677,1046)]),
 'Ia2':('DJ',DASH,2.14,[(918,359,1108),(888,353,1138),(888,339,1138)]),
 'Ib1':('DRA',DASH,2.14,[(952,-156,1134),(973,-154,1096),(973,-154,1079)]),
 'Ia3':('DJ',DASH,3.5,[(912,350,1108),(887,346,1118)]),
 'Ia4':('DJ',DASH,3.5,[(908,342,1089),(887,341,1096)]),
 'Ic2':('DLB',DASH,3.1,[(950,234,1090),(960,233,1034),(957,238,994),(955,234,989)]),
 'Id1':('DRB',DASH,3.3,[(988,-284,1088),(987,-307,1067)]),
 'Id3':('DRB',DASH,3.5,[(1000,-293,1098),(1016,-304,1082),(1016,-315,1078)])}
RETURN={
 'Ia2':('DLB',[(888,279,1138),(901,248,1137)]),
 'Ib1':('IGC',[(973,-154,1023),(977,-153,987),(989,-158,955)]),
 'Ia3':('DLB',[(887,282,1118),(894,249,1124)]),
 'Ia4':('DLB',[(887,278,1096),(901,243,1102)]),
 'Ic2':('DLC',[(955,184,989),(953,191,1013),(953,190,1034),(967,176,1060),(967,171,1085),(935,168,1110),(922,157,1116),(892,126,1146),(874,126,1160),(874,126,1173)]),
 'Id1':('DRC',[(987,-379,1067),(984,-482,1069),(978,-510,1080)]),
 'Id3':('DRC',[(1016,-401,1078),(1015,-476,1078),(996,-512,1085)])}
for code,(start,loom,r,path)in BRANCH.items():
    SEGMENTS.append((loom,r,start,path,NODE[code]))
    if code in RETURN:
        end,route=RETURN[code]
        SEGMENTS.append((loom,r,NODE[code],route,end))
OFFSETS={('DJ','DC'),('DC','DR'),('DC','A27'),('DC','EVS'),('DC','ANT30')}
def wiring(n,seg):
    n.update(POINTS)
    seg[:]=[s for s in seg if (s[2],s[4])not in OFFSETS]
    seg.extend(SEGMENTS)

def connectors():
    for code,(p,u,v,w,h,l,col)in FIXED.items():
        p=np.array(p,float)
        paired=code in INLINE
        with part('Connector '+code,G,'estimated',100,'lock tab' if paired else 'junction cap and lock tab',
                  '',tuple(np.cross(u,v))):
            if paired:inline(code,p,u,v,w,h,l)
            else:housing(code,p,u,v,w,h,l,col)

SINGLE={NODE[k]:k for k in BRANCH}
def branch(a,b,route,r):
    if a in INLINE:code,side,sign,q=a,1,-1,route
    elif b in SINGLE:code,side,sign,q=SINGLE[b],0,1,route[::-1]
    else:return False
    xyz,u,v,w,h,l,_=FIXED[code]
    p=np.array(xyz,float)
    d=sign*np.cross(u,v)
    length=l*.5+(16 if code=='J28' else 9)
    tail=p+length*d
    colors=INLINE[code] if code in INLINE else JOINT[code]
    fan(code,p,sign*u,v,w,h,l,colors,tail,r,side)
    q=np.asarray(q,float)
    idx=np.flatnonzero((q-tail)@d>1.15)
    if not len(idx):raise ValueError('short junction lead '+code)
    path=np.vstack((tail,q[idx[0]:]))
    neck(path,r)
    tube('terminal branch',path,r,plugs.TAPE,G,10,transport=True)
    return True

def tails(n):
    for code in (('J6','J18','J19','J20','J21') if n==PANEL else ()):
        xyz,u,v,w,h,l,_=FIXED[code]
        p=np.array(xyz,float)
        fan(code,p,u,v,w,h,l,JOINT[code],np.array(POINTS[NODE[code]],float),3.6)
