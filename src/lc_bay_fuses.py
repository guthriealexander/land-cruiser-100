"""2006 U.S. 100-series engine-room fuse and relay units.

Toyota EM0011U pp 20, 22-23, 68 (installed under manuals/EM0010U)
and OM60B63U pp 345-347. Follow the active EWD cavities. AHC is an
option. Blank or market-dependent slots are deliberately left unfilled.
Envelope sizes, mounts, vehicle orientation and colors are estimates.
The relay function marks are educational labels.
"""
import numpy as np
from lc_lib import box, loft, tube, lathe_v, part, bolt, cut
from lc_mat import mat, BLACK, DARK, STEEL, SATIN, BRASS, RESERV
from lc_engine import PLASTIC,BOLT,COVER
from lc_controls import label
from lc_frame import rrect

G='Engine bay'
ELEC='Engine electrical'
M='Engine room R/B cover'
A='Engine room R/B No.8 cover'
BASE='Engine room relay block (R/B)'
AUX='Engine room relay block No.8'
COLOR={n:mat('Fuse '+str(n)+' A',c,0,.34) for n,c in {
       7.5:(123,73,53),10:(180,40,37),15:(37,92,170),20:(208,168,42),25:(201,201,194),
       30:(56,136,85),40:(185,103,49),50:(154,57,55),80:(39,43,47)}.items()}
# Cartridge colors differ from those of mini blades at the same rating.
CARTRIDGE={**COLOR,30:mat('Cartridge 30 A',(203,76,55),0,.34),
           40:mat('Cartridge 40 A',(35,92,79),0,.34)}
SLOT=mat('Fuse socket',(48,50,50),0,.44)
MARK=mat('Fuse print',(234,233,212),0,.57)
PINK=mat('Motor relay 1',(207,125,139),0,.52)
BLUE=mat('Motor relay 2',(72,135,190),0,.5)
BROWN=mat('Starter relay',(127,61,44),0,.45)
CREAM=mat('Circuit opening relay',(180,157,131),0,.55)
TAB=mat('Relay shell',(97,102,111),0,.5)
DECK=1062
from lc_battery_fit import install
# Projected centers of R/B positions using the EJB plan.
def pos(u,v):
    return -160+(v-268)/394*280, 725-(u-200)/296*190
def top(s,x,y,z,h,w,c=MARK):
    label(s,(x,y,z),h,w,c,(0,-1,0),(-1,0,0),G)
def rim(c,xr,yr,z1,z2,thick,m=PLASTIC):
    x,y=c
    def ring(a,z):
        return [(x+u,y+v,z) for u,v in rrect(-xr+a,xr-a,-yr+a,yr-a,3.5,3)]
    loft('rim',[ring(0,z1),ring(0,z2),ring(thick,z2),ring(thick,z1),ring(0,z1)],m,G,caps=False)
def sheet(n,c,w,d,h,col=BLACK,b=1):
    a=np.array(c);e=np.array((w,d,h))*.5
    return box(n,a-e,a+e,col,G,b,seg=2)

def blade(name,amps,x,y,z,cover=M):
    with part(name,ELEC,'estimated',45,'blade fuse','',(0,0,1),cover):
        sheet('base',(x,y,z+2.5),8.8,19,5,SLOT,.62)
        sheet('body',(x,y,z+8.7),7.7,16.8,8,COLOR[amps],.65)
        sheet('lip',(x,y,z+13.8),8.5,18.4,2.4,COLOR[amps],.4)
        for a in (-7.05,7.05):
            sheet('test pad',(x,y+a,z+14.96),2.6,1.8,.35,STEEL,.1)
        top(str(amps),x,y,z+15.16,3.5,10,BLACK if amps in (20,25) else MARK)
def cartridge(name,amps,x,y,z,cover=M,assembly=ELEC,wide=20,deep=16):
    with part(name,assembly,'estimated',50,'cartridge','',(0,0,1),cover):
        sheet('socket',(x,y,z+2.1),deep+2,wide+2,4.2,BLACK,.9)
        sheet('main',(x,y,z+11.8),deep,wide,16,CARTRIDGE[amps],1.35)
        rim((x,y),deep/2,wide/2,z+19,z+22,1.6,CARTRIDGE[amps])
        sheet('window',(x,y,z+19.85),deep-3,wide-3,.8,DARK,.3)
        for e in (-1,1):
            sheet('link',(x,y+e*(wide/2-4.2),z+20.55),deep-6,2,.56,BRASS,.15)
        top(str(amps),x,y,z+20.7,4.6,10)
def relay(name,asm,s,x,y,z,h,w,d,col,cover=M):
    with part(name,asm,'estimated',40,'relay','',(0,0,1),cover):
        sheet('seat',(x,y,z+2.8),d,w,5.6,SLOT,.8)
        sheet('relay',(x,y,z+5.4+(h-5.4)*.5),d-1.5,w-1.5,h-5.4,col,1.35)
        for a in (-1,1):
            sheet('key',(x+a*(d/2-.65),y,z+8),1.6,w*.5,5,PLASTIC,.4)
        sheet('legend',(x,y,z+h+.1),min(d-4,14),w-4,.25,COVER,.08)
        top(s,x,y,z+h+.35,3.45,w-6)

# External 90987-04010 and RM0000018SM000X §3. View the relay from
# underneath with terminal 1 at the top. The socket is a mirror image.
# Do not infer circuit state from the appearance or color of the shell.
HTR_COLOR=mat('HTR relay plastic',(60,122,144),0,.48)
HTR_POS=[(-10.85,.0,1.,5.85),(10.85,.0,1.,5.85),(.0,8.1,1.12,8.65),
         (.0,.26,5.81,.95),(.0,-8.5,8.65,1.12)]

def heater_socket(platform):
    x,y=pos(453,312)
    rim((x,y),15.47,14.91,DECK,DECK+3.1,1.17,SLOT)
    for a,b,dx,dy in HTR_POS:
        u,v=x+a,y+b
        cut(sheet('pin recess',(u,v,DECK-3),dx+1.74,dy+1.74,9,BLACK,.17),[platform])
        for k in (-1,1):
            px=k*(dx/2+.32) if dx<dy else 0
            py=k*(dy/2+.32) if dy<dx else 0
            sheet('spring contact',(u+px,v+py,DECK-5.2),
                  .41 if px else dx,dy if px else .41,9.88,BRASS,.065)

def heater_relay():
    x,y=pos(453,312)
    with part('Heater relay','Air conditioning','traced',30,'5 blades','',(0,0,1),M):
        sheet('insert',(x,y,DECK+2.2),26.5,24.6,4.04,MARK,1.08)
        rim((x,y),14.15,13.42,DECK+1.03,DECK+5,1.12,HTR_COLOR)
        sheet('housing',(x,y,DECK+15.21),28.11,26.66,22.66,HTR_COLOR,1.69)
        for s in (-1,1):
            sheet('detent',(x+s*14,y,DECK+7.27),1.4,4,2.18,HTR_COLOR,.23)
            sheet('key',(x+s*10.85,y,DECK+.54),2.4,10.7,.95,MARK,.24)
        for i,(a,b,dx,dy) in enumerate(HTR_POS,1):
            u,v=x+a,y+b
            wide=i in (3,5)
            depth=12.7 if wide else 10.6
            scale=.71 if wide else .77
            blade=loft('blade '+str(i),[
                   [(u+dx*m*f,v+dy*l*f,DECK-z) for m,l in ((-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5))]
                   for z,f in ((-.86,1),(depth-1.31,1),(depth,scale))],
                   SATIN if wide else BRASS,G,sharp=36)
            if not wide:
                d=np.array((2.,0,0) if dx<dy else (0,2.,0))
                c=np.array((u,v,DECK-depth+3.12))
                cut(tube('blade hole',[c+d,c-d],.88,STEEL,G,14),[blade])
        top('HTR',x-4,y,DECK+26.73,4.7,17)
        top('12 V',x+2.45,y,DECK+26.73,2.56,12)
        top('90987 04010',x+6.48,y,DECK+26.73,1.85,20)


def cover(n,x,y,z,w,d,h):
    # A thin skirt with a real interior. Closed covers formerly occupied
    # the relay bodies and were automatically carved around each one.
    with part(n,ELEC,'estimated',50,'retaining tabs','',(0,0,1)):
        def sec(k,t):
            return [(x+u,y+v,z+t) for u,v in rrect(-d/2+k,d/2-k,-w/2+k,w/2-k,6,4)]
        loft('cover',[sec(9,h-3),sec(5,h-9),sec(3,0),sec(0,0),
              sec(2,h-8),sec(7,h-1),sec(10,h)],COVER,G,sharp=36)
        for sign in (-1,1):
            a=x+sign*(d/2)
            sheet('lock',(a,y,z+7),5,27,18,BLACK,.86)
            sheet('grip',(a+sign*3,y,z+10),3.4,20,6,PLASTIC,.78)
            for j in (-1,1):
                sheet('ear',(a+sign*.5,y+9.5*j,z-3),3.4,3.2,12,BLACK,.55)
            sheet('cross',(a+sign*.5,y,z-8),3.4,22,3.2,BLACK,.45)
        if n==M:
            top('RELAY & FUSE',x,y,z+h+.17,6.2,91,DARK)

@install(link_block=False)
def main():
    with part(BASE,ELEC,'estimated',50,'bolts','',(0,0,1),M):
        rim((-20,630),140,95,985,1062,3,BLACK)
        sheet('floor',(-20,630,987),278,188,4,BLACK,1.2)
        platform=sheet('relay carrier',(-20,630,1059),278,188,6,BLACK,1.2)
        heater_socket(platform)
        rim((-20,630),140,95,1055,1072,2.8,SLOT)
        for a in (-96,-27,47,95):
            for side in (536,724):
                sheet('rib',(a,side,1017),5,6,52,PLASTIC,1.5)
        # Outboard mounting ears return below the two washer lines to
        # the apron. Plate profile and mounting pitch are illustrative.
        for y in (550,638):
            sheet('ear',(126,y,1000),22,27,6,SLOT,1.4)
            profile=[(115,998),(145,998),(146,986),(166,986),
                     (164.5,968),(165.20,968),(166.69,989),(149,989),
                     (148,1001),(115,1001)]
            loft('bracket',[[(x,y+s,z) for x,z in profile] for s in (-10,10)],
                 STEEL,G,sharp=25)
            bolt((131,y,1003),6,'z',1,G,BOLT)
        x,y=pos(382,329)
        for off in (-16,-5,6,17):
            rim((x+off,y),4.6,10,1062,1067,1.3,SLOT)
        sheet('guide',(*pos(358,503),1067),192,2.9,10,SLOT,.7)
        sheet('support',(*pos(449,349),1067),2.9,47,10,SLOT,.7)
        for u,v in ((379,390),(402,390)):
            x,y=pos(u,v)
            sheet('stud',(x,y,1067),13,13,10,BLACK,.6)
            bolt((x,y,1072),6,'z',1,G,BOLT)
        # The MG CLT relay is on the internal junction assembly (p 23).
        # A separate inspection filter removes the enclosing shell.
        for y in (621,679):
            sheet('inner board',(-16,y,1026),173,31,5,PLASTIC,.9)
    cover(M,-20,630,1050,202,292,53)
    with part('Fuses, engine room',ELEC,'estimated',45,'fuse carrier','',(0,0,1),M):
        rim((1,669),110,42,DECK,DECK+8,2.6,SLOT)
        for u,v in ((244,395),(263,481)):
            x,y=pos(u,v)
            if v==481:
                sheet('short pin',(x,y,DECK+6),8.6,70,12,PLASTIC,1)
                top('B',x,y,DECK+12.25,4,10)
            else:
                sheet('short pin',(x,y,DECK+7),15,19,14,PLASTIC,1)
                top('A',x,y,DECK+14.25,4,10)
        for u,v in ((244,434),(244,554),(318,502),(318,554)):
            rim(pos(u,v),4.4,10,DECK,DECK+6,1.4,SLOT)
    for u,slots in ((244,[(419,'BAT',30),(449,'AMP',30),(464,'EFI No.1',25),
             (502,'AM2',15),(524,'ETCS',10),(539,'HORN',10),(569,'HEAD RH-LWR',10),
             (584,'HEAD LH-LWR',10),(599,'HEAD RH-UPR',20),(614,'HEAD LH-UPR',20)]),
            (318,[(404,'TOWING',30),(419,'MIR HTR',15),(434,'RR HTR',10),
             (449,'HAZ-TRN',15),(464,'ALT-S',7.5),(524,'FR FOG',15),
             (539,'TOWING BRK',30),(569,'FR-IG',10),(584,'PANEL',7.5),
             (599,'TOWING TAIL',30),(614,'TAIL',15)])):
        for v,name,a in slots:
            blade(f'Fuse {name} {a} A',a,*pos(u,v),DECK)
    for u,v,name,a,group,w,d in ((244,300,'MAIN No.2',80,ELEC,25,21),(300,300,'STARTER',30,'Starting',16,20),
           (391,421,'AHC',50,'Height control (AHC)',19,16),(431,421,'ABS No.1',50,'Brakes',19,16),
           (470,421,'ABS No.2',40,'Brakes',19,16)):
        cartridge(f'Fuse {name} {a} A',a,*pos(u,v),DECK,M,group,w,d)
    heater_relay()
    for u,v,n,asm,s,d,w,col in (

        (454,373,'ABS motor relay 1','Brakes','MTR1',30,27,PINK),
        (397,471,'AHC relay','Height control (AHC)','AHC',29,26,BLACK),
        (458,471,'ABS motor relay 2','Brakes','MTR2',29,26,BLUE),
        (397,522,'Circuit opening relay (C/OPN)','Fuel','C/OPN',22,26,CREAM),
        (458,549,'ABS solenoid relay','Brakes','SOL',31,31,BLACK),
        (397,567,'Fuel pump relay (F/PUMP)','Fuel','F/P',22,26,TAB),
        (391,623,'Starter relay','Starting','ST',33,31,BROWN),
        (459,623,'EFI relay',ELEC,'EFI',28,22,BLACK)):
        relay(n,asm,s,*pos(u,v),DECK,26,w,d,col)
    # The parts mounted internally are for identification, not instructions
    # to disassemble a loaded junction block.
    for x,y,n,s,asm in ((-65,679,'A/C magnetic clutch relay','MG CLT','Air conditioning'),
        (-23,679,'Horn relay','HORN',ELEC),(9,679,'Headlamp relay','HEAD',ELEC),
        (45,679,'Headlamp high beam relay','HI',ELEC),(-82,621,'Rear heater relay','RR HTR','Air conditioning'),
        (-53,621,'Mirror heater relay','MIR',ELEC),(-18,621,'Front fog lamp relay','FOG',ELEC),
        (15,621,'Ignition relay No.1','IG1',ELEC),(49,621,'Tail light relay','TAIL',ELEC)):
        relay(n,asm,s,x,y,1028.7,22,23,24,TAB,BASE)

# The small relay block is outboard of the reservoir. Maintain the
# underside outlet above both A/C lines, with a pair of brackets reaching
# the inner fender. Plate size and the feet are estimates.
AUX_CENTER=(214,645,1131)
AUX_EXIT=(AUX_CENTER[0]-44,AUX_CENTER[1]+12,AUX_CENTER[2]-50)

def auxiliary():
    x,y,z=AUX_CENTER
    with part(AUX,ELEC,'estimated',55,'clip and bracket','',(0,0,1),A):
        sheet('body',(x,y,z-25),128,65,50,BLACK,4)
        rim((x,y),64,32.4,z-15,z+6,2.2,SLOT)
        for u in (x-48,x+47):
            sheet('mount',(u,y+36,z-34),20,29,5,SLOT,1)
            bolt((u,y+42,z-31.5),6,'z',1,G,BOLT)
            profile=[(y+39,z-36),(y+39,1058),(739,1058),(740,1040),
                     (742.7,1040),(743.85,1061),(y+42,1061),(y+42,z-36)]
            loft('brace',[[(u+t,v,h) for v,h in profile] for t in (-7,7)],STEEL,G,sharp=25)
        sheet('plug 8A',(x-44,y+12,z+8),19,17,16,PLASTIC,2)
        sheet('lock',(x-44,y+3,z+9),8,4,12,DARK,.55)
        for u,v in ((x+28,y-11),(x+48,y)):
            rim((u,v),8,9,z,z+9,2,SLOT)
    cover(A,x,y,z-10,76,139,47)
    cartridge('Fuse AIR PUMP 50 A',50,x-21,y+12,z,A,ELEC,21,17)
    blade('Fuse A/F HTR 15 A',15,x-4,y+12,z,A)
    relay('A/F sensor heater relay',ELEC,'A/F',x+16,y+12,z,24,20,21,TAB,A)
