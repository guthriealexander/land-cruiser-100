"""Accumulators, electronics and connectors on the LHD brake booster.

Toyota RM0000019ZC000X plates 1 and 2, RM0000019ZD000X disconnect
diagram, EM0011U and external photos of 47050-60043. The position of a
connection is estimated. Use the EWD pin view for terminal identification.
"""
from lc_mat import BLACK,DARK
from lc_lib import bolt,tube,pipe,lathe_v,part
from lc_frame import turn
from lc_bay_detail import plate
from lc_connectors import INS
from lc_underhood import CAST,PHOS,G
from lc_engine import BOLT
import lc_abs_plugs as ports

X=(1,0,0)
Y=(0,1,0)
NX=(-1,0,0)
Z=(0,0,1)

def harness():
    """Vehicle-side plugs stay attached to the engine room harness."""
    import bpy
    from mathutils import Vector
    from lc_brake_pose import BRAKE_OFFSET
    from lc_lib import to_b
    import lc_m4
    # The plug inserts and their boolean tools share the booster datum.
    # Only these parts of the body harness follow the hydraulic unit.
    before=set(bpy.data.objects)
    lc_m4.harness()
    for code in ports.LOCATION:
        ports.plug(code)
    shift=Vector(to_b(BRAKE_OFFSET))
    for ob in bpy.data.objects:
        if ob not in before:ob.location+=shift

def master():
    # The lid has a shallow horizontal rib field below the three plugs.
    # A metal tab retains the lower loom at the rear of the unit.
    plate('connector ledge',(459,399,992),(57,52,72),BLACK,5)
    plate('lower socket land',(420,399,974),(36,52,32),BLACK,4)
    plate('plug boss',(490,430,1006),(55,23,30),BLACK,3)
    for code in ('A37','A38','A39'):ports.socket(code)
    for x,z in ((463,954),(563,1020),(568,945)):
        turn('tapped land',(x,441,z),Y,[(0,.1),(0,7),(3,7),(3,.1)],INS,16)
        bolt((x,444,z),5,'y',1,G,PHOS,'cover screw')
    for a in range(6):
        plate('rib',(525,442.4,967+a*3.2),(99,1.9,.9),INS,.38)
    plate('lip',(552,448,949),(11,13,13),INS,1)
    plate('cable tab',(552,454,949),(21,3,19),PHOS,1)
    turn('cable eye',(552,455,949),Y,[(0,.1),(0,5),(1,5),(1,.1)],BLACK,18)
    # The four line outlets are built with lc_brake_pipes.master_outlets().
    for x in (414,545):
        for y in (297,364):
            # The forward outboard land stops above the M4 passage.
            h=9.12 if (x,y)==(414,364) else 0
            lathe_v('boss',(x,y,1006),[(.1,h),(9,h),(9,13),(.1,13)],CAST,G,14)
    for x in (412,458,507,563):
        for y in (300,374):plate('rib',(x,y,994),(5,7,45),CAST,1.2)
    # Both vertical reservoir screws are at the back of the casting.
    for y in (317,341):
        lathe_v('reservoir seat',(584,y,1020),[(2.7,0),(8,0),(8,9),
            (7.4,10),(7.4,12),(2.7,12),(2.7,0)],CAST,G,24)
    # The central stop in the casting is separate from the pressure
    # sender above and outboard of it. MM plate and 47050-60043.
    c=398,331,972
    turn('cast stop',c,NX,[(0,.78),(0,19),(6,19),(7,17),
          (7,12.3),(4.5,12.3),(4.5,.78)],CAST,36)
    turn('stop',c,NX,[(4.2,.65),(4.2,12),(5.3,11),(5.3,7),(6,6.6),(6,.65)],PHOS,26)
    turn('ring',c,NX,[(5.4,12.5),(5.4,14.2),(6,14.2),(6,12.5)],DARK,28)
    import lc_m4
    lc_m4.boss(CAST)
    for y,z in [(308,977),(309,991)]:
        turn('machine seat',(398,y,z),NX,[(0,5.7),(0,8.8),(4,8.7),(5,7.3),
            (5,5.8)],CAST,20)
        turn('plug',(398,y,z),NX,[(0,.1),(0,5.6),(2.5,5.6),(2.5,.1)],PHOS,6)
def sender():
    import lc_m4
    lc_m4.sender(BOLT)

def fluid_switch():
    ports.socket('A40')
    # Short level-switch lead and the spring-steel plug holder.
    pipe('level lead',[(393,299,1067),(383,295,1065),(377,302,1059),
         (377,317,1058),(377,333,1058)],4.6,BLACK,G,12,step=3)
    plate('support',(381,333,1045),(8,26,3),PHOS,.65)
    # Retain the two-position socket by its outer wall. Keep the
    # flat tab clear of the detachable plug and both terminal bores.
    plate('clamp',(381,337,1046.55),(8,18,4.3),INS,.8)

def pump_wire():
    with part('Brake booster pump wire','Brakes','estimated',40,
              out=(0,.7,-.4),move='Brake booster pump brackets'):
        # The replacement harness bridges the two end fittings on the
        # pump. It is not a sixth connection at the vehicle harness.
        for x,z in ((426,886),(512,890)):
            y=356 if x==426 else 337
            p=x,y,z
            turn('isolator',p,Y,[(-18,.1),(-18,10),(-4,14),(2,14),
                 (5,11),(5,.1)],INS,22)
            plate('pin base',(x,y-2,z),(35,5,11),INS,2)
            for a in (-1,1):
                bolt((x+a*13,y,z),4,'y',1,G,BOLT,'lead screw')
        for s in (-1,1):
            pipe('pump lead',[(426+s*4,361,886),(430+s*5,368,880),
                 (459,363+s*4,870),(490,357+s*4,874),
                 (510+s*4,350,887),(512+s*4,342,890)],3.45,BLACK,G,10,step=5)
        tube('wrap',[(454,364,872),(468,361,869),(486,356,873)],7.8,INS,G,12)
