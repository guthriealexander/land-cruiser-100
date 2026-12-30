"""blender -b X.blend -P joints.py : (1) distance between parts that must touch, at N; (2) moving parts against everything from Lo to Hi"""
import bpy,sys,re,json,numpy as np
sys.path.insert(0,(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/') + '/src'))
import lc_rig as R
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O={o['pid']:o for o in bpy.data.objects if o.type=='MESH' and 'pid' in o}; G={}
def geo(n):
    if n not in G:
        me=O[n].data; c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); G[n]=(c.reshape(-1,3)[:,[1,0,2]]*1000,[tuple(p.vertices) for p in me.polygons])
    return G[n]
def tree(P,F): return BVHTree.FromPolygons([tuple(p) for p in P],F)
T={}
def tr(n):
    if n not in T: T[n]=tree(*geo(n))
    return T[n]
def dist(a,b):
    if tr(a).overlap(tr(b)): return 0.
    m=1e9
    for p,q in ((a,b),(b,a)):
        P=geo(p)[0]; Q=geo(q)[0]; lo,hi=Q.min(0)-40,Q.max(0)+40; P=P[((P>lo)&(P<hi)).all(1)]
        if len(P)>6000: P=P[::len(P)//6000+1]
        for v in P:
            r=tr(q).find_nearest(Vector(v),m if m<1e8 else 1e4)
            if r[0] is not None: m=min(m,r[3])
    if m>=1e8:
        # Missing adapters once produced a billion-mm sentinel in the
        # report. If the boxes miss the small search band, measure the
        # entire smaller mesh before declaring a break.
        p,q=sorted([a,b],key=lambda x:len(geo(x)[0]))
        for v in geo(p)[0]:
            r=tr(q).find_nearest(Vector(v),m)
            if r[0] is not None:m=min(m,r[3])
    return round(m,2)
# Door service parts and the new jamb switch seats are checked at rest.
# The perimeter rides the leaf. The switch stays on the pillar.
J=[(d+a,d+b) for d in ('Front door ','Rear door ') for a,b in (
    ('lock','panel'), ('weatherstrip','panel'), ('courtesy switch','panel'),
    ('inside handle','panel'), ('trim board','panel'), ('wire','panel'),
    ('latch cables','inside handle'), ('lock','latch cables'), ('lock','wire'),
    ('inside handle','inside handle bezel'), ('inside handle bezel','bezel cap'),
    ('trim board','inside handle bezel'), ('trim board','power window switch'),
    ('trim board','courtesy lamp'), ('wire','courtesy lamp'))] + [
('Front door frame bracket garnish, lower','Front door panel'),
('Front door tweeter','Front door frame bracket garnish, lower'),
('Front door trim screw caps','Front door trim board'),
('Front door power window switch','Front door wire'),
('Rear door power window switch','Rear door wire'),
('Front door courtesy switch','Door opening frame'),
('Rear door courtesy switch','Door opening frame'),
# Upper and lower back doors. The side strikers and upper stay eyes
# remain on the body. The center striker travels with the lower gate.
('Tail gate lock cable','Tail gate lock'),
('Tail gate lock cable','Tail gate lock control|'),
('Tail gate lock','Tail gate panel|'),
('Back door striker','Back door opening frame|'),
('Tail gate stay','Back door opening frame|'),
('Tail gate stay','Tail gate panel|'),
('Tail gate lock control|','Tail gate panel|'),
('Tail gate key cylinder|','Tail gate panel|'),
('Tail gate inside handle|','Tail gate lock control|'),
('Tail gate key cylinder|','Back door lower wire|'),
('Tail gate trim panel|','Tail gate panel|'),
('Upper back door striker|','Tail gate panel|'),
('Back door lock|','Back door lock control|'),
('Back door inside handle|','Back door lock control|'),
('Back door outside handle|','Back door lock control|'),
('Back door lock|','Hatch panel|'),
('Back door lock|','Back door upper wire|'),
('Back door lock control|','Hatch panel|'),
('Back door lock control|','Back door upper wire|'),
# On the upper hatch the bezel stands between the lever and trim.
# Check both fits, plus the adjacent window trim and new cabin parts.
('Back door inside handle|', 'Back door inside handle bezel|'),
('Back door inside handle bezel|', 'Hatch trim panel|'),
('Center back door garnish|', 'Hatch panel|'),
('Center back door garnish|', 'Hatch trim panel|'),
('Folding cup holder tray|', 'Rear cup holder L|'),
('Folding cup holder ring|', 'Rear cup holder L|'),
('Rear cup holder L|', 'Quarter trim lower board, left|'),
('Quarter trim lower board, left|', 'Quarter trim panel L|'),
('Quarter ash receptacle|', 'Quarter trim lower board, left|'),
('Woofer with box|', 'Floor No.1 wire|'),
('Woofer with box|', 'Inner side panel L|'),
# The enclosure bolts to the inner side panel. Its acoustic opening
# faces the cloth insert across a gap. Check that path separately below.
('Rear power outlet|', 'Rear power outlet cover|'),
('Rear power outlet|', 'Floor No.1 wire|'),
('Rear power outlet|', 'Quarter trim panel L|'),
('Glove compartment door|', 'Glove compartment lock cover|'),
('Glove compartment lock cylinder|', 'Glove compartment lock cover|'),
('Glove compartment lock handle|', 'Glove compartment lock cover|'),
('Rear door ash receptacle L|', 'Rear door trim board L|'),
('Rear door ash receptacle R|', 'Rear door trim board R|'),
('Front ash receptacle box|', 'Front ash receptacle retainer|'),
('Front ash receptacle retainer|', 'Center lower cluster finish panel|'),
('Ashtray illumination|', 'Dash wire|'),
('Front power outlet|', 'Center lower cluster finish panel|'),
('Front power outlet|', 'Dash wire|'),
('Cigarette lighter socket|', 'Dash wire|'),
('Cigarette lighter socket|', 'Cigarette lighter illumination|'),
('Cigarette lighter illumination|', 'Dash wire|'),
('Cigarette lighter socket|', 'Lighter knob and element|'),
('Front power outlet|', 'Front power outlet cover|'),
('LH lower instrument panel|', 'Lower No.1 panel|'),
('Ignition key trim ring|', 'Lower No.1 panel|'),
('Cowl fuse access cover L|', 'Cowl side trim L|'),
('Cowl fuse access cover R|', 'Cowl side trim R|'),
('Front console box|', 'Front console panel|'),
('Front console box|', 'Front floor carpet|'),
('Hatch trim panel|','Hatch panel|'),
('Hatch assist grip|','Hatch trim panel|'),
('Back door outside handle|','Hatch panel|'),
('Back door outside handle|','Back door outside garnish|'),
('Back door outside garnish|','Hatch panel|'),
('Television camera (rear)|','Back door outside garnish|'),
('Television camera (rear)|','Back door upper wire|'),
('License plate light','Back door outside garnish|'),
('License plate light','Back door upper wire|'),
('Front lower suspension arm','Front lower arm bushing No.1'),
('Front lower suspension arm','Front lower arm bushing No.2'),
('Front lower arm bushing No.1','Lower arm bracket, front'),
('Front lower arm bushing No.2','Lower arm bracket, rear'),
('Front lower arm bushing No.1','Lower arm pivot bolt, front'),
('Front lower arm bushing No.2','Lower arm pivot bolt, rear'),
('Lower arm pivot bolt, front','Lower arm bracket, front'),
('Lower arm pivot bolt, rear','Front lower suspension arm'),
('Lower arm bracket, front','Engine crossmember|'),
('Front lower suspension arm', 'Front lower ball joint stud'),
('Front lower ball joint stud', 'Steering knuckle'),
('Front lower ball joint nut and cotter pin', 'Front lower ball joint stud'),
('Front lower ball joint nut and cotter pin', 'Steering knuckle'),
('Front lower ball joint dust cover', 'Front lower suspension arm'),
('Front lower ball joint dust cover', 'Front lower ball joint stud'),
('Front upper suspension arm', 'Front upper ball joint stud'),
('Front upper ball joint stud', 'Steering knuckle'),
('Front upper ball joint nut and cotter pin', 'Front upper ball joint stud'),
('Front upper ball joint nut and cotter pin', 'Steering knuckle'),
('Front upper ball joint dust cover', 'Front upper suspension arm'),
('Front upper ball joint dust cover', 'Front upper ball joint stud'),
('Front upper suspension arm','Front shock tower'),('Front shock tower','Frame side rail'),
('Front shock absorber','Front shock lower bush'),('Front shock lower bush','Front lower suspension arm'),
('Front shock lower bolt','Front shock lower bush'),('Front shock lower bolt','Front lower suspension arm'),
('Front shock lower nut','Front shock lower bolt'),('Front shock lower nut','Front lower suspension arm'),
('Front shock absorber', 'Front shock lower cushion'),
('Front shock lower cushion', 'Front shock tower'),
('Front shock upper cushion', 'Front shock tower'),
('Front shock absorber', 'Front shock upper cushion'),
('Front shock upper cushion', 'Front shock top nut'),
('Front shock top nut', 'Front shock absorber'),
('AHC pressure hose, front', 'Front shock upper cushion'),
('AHC pressure hose, front', 'AHC hose O-ring, front'),
('AHC pressure hose, front', 'AHC hose backup ring, front'),
('AHC hose O-ring, front', 'Front shock upper cushion'),
('AHC hose backup ring, front', 'Front shock absorber'),
# The lugs are on the fixed side rails, above the removable transmission support.
('Torsion bar torque arm','Front lower suspension arm'),
('Torsion bar torque arm bolt','Front lower suspension arm'),
('Torsion bar torque arm bolt','Torsion bar torque arm'),
('Torsion bar torque arm nuts','Torsion bar torque arm'),
('Torsion bar torque arm nuts','Front lower suspension arm'),
('Torsion bar torque arm nuts','Torsion bar torque arm bolt'),
('Torsion bar spring','Torsion bar torque arm'),
('Torsion bar spring','Torsion bar anchor arm'),
('Torsion bar anchor arm','Torsion bar adjusting seat'),
('Torsion bar adjusting bolt','Torsion bar adjusting seat'),
('Torsion bar adjusting bolt','Torsion bar anchor swivel'),
('Torsion bar anchor swivel','Torsion bar anchor bracket|'),
('Torsion bar anchor bushing','Torsion bar anchor bracket|'),
('Torsion bar anchor bushing','Torsion bar anchor lug'),
('Torsion bar anchor bracket bolt','Torsion bar anchor bushing'),
('Torsion bar anchor bracket bolt','Torsion bar anchor lug'),
('Torsion bar anchor lug','Frame side rail'),
('Center crossmember|','Frame side rail'),
('Front brake caliper','Front brake bleeder plug'),
('Front brake bleeder cap','Front brake bleeder plug'),
('Rear brake caliper','Rear brake bleeder plug'),
('Rear brake bleeder cap','Rear brake bleeder plug'),
('Front stabilizer link','Front lower suspension arm'),('Front stabilizer link','Front stabilizer bar|'),('Front stabilizer bar bracket','Front stabilizer bar|'),('Front stabilizer bar bracket','Frame side rail'),('Steering knuckle arm','Steering knuckle'),('Tie rod end','Steering knuckle arm'),('Tie rod end','Steering rack end'),('Steering rack end','Steering rack|'),('Steering rack boot','Steering gear|'),('Steering rack boot','Steering rack end'),('Steering gear bracket|','Engine crossmember|'),('Steering gear bolts|','Steering gear bracket|'),('Steering gear bolts|','Steering gear bushings|'),('Steering gear bushings|','Steering gear|'),
('Steering rack|','Steering gear|'),('Steering control valve|','Steering rack|'),('Steering control valve housing|','Steering gear|'),('Steering rack guide|','Steering rack|'),('Steering turn pressure tubes|','Steering gear|'),('Steering turn pressure tubes|','Steering control valve housing|'),
('Steering control valve|','Steering shaft lower joint|'),
('Steering shaft lower joint|','Steering lower joint cross|'),
('Steering lower joint cross|','Steering intermediate shaft|'),
('Steering intermediate shaft|','Steering sliding yoke|'),
('Steering sliding yoke|','Steering upper intermediate shaft|'),
('Steering upper intermediate shaft|','Steering column hole cover|'),
('Steering column hole cover|','Dash panel (firewall)|'),
('Steering upper intermediate shaft|','Steering upper joint cross|'),
('Steering upper joint cross|','Steering main shaft|'),
('Steering main shaft|','Steering wheel|'),('Steering main shaft|','Steering column|'),
('Steering column|','Instrument panel reinforcement|'),
('Steering main shaft|','Steering wheel nut|'),
('Steering wheel nut|','Steering wheel|'),
('Steering wheel lower cover No.2|','Steering wheel|'),
('Steering wheel lower cover No.3|','Steering wheel|'),
('Steering wheel pad screw','Steering wheel|'),
('Steering wheel pad screw','Steering wheel pad (airbag)|'),
('Steering wheel|','Cruise control switch|'),
('Spiral cable wheel leads|','Steering wheel pad (airbag)|'),
('Spiral cable wheel leads|','Spiral cable|'),
('Spiral cable|','Combination switch|'),
('Spiral cable wheel leads|','Steering wheel|'),
('Power steering pump rotor and vanes|','Power steering pump pulley|'),('Drive belt|','Power steering pump pulley|'),('Power steering suction hose|','Power steering reservoir|'),('Power steering suction hose|','Power steering suction port union|'),
('Power steering suction port union|','Power steering pump|'),('Power steering pressure hose|','Power steering pump|'),('Power steering pressure hose|','Steering control valve housing|'),('Power steering return hose|','Power steering oil cooler|'),
('Power steering oil cooler|','Power steering oil cooler return hose|'),
('Power steering oil cooler return hose|','Power steering reservoir|'),('Power steering return hose|','Steering control valve housing|'),('Power steering reservoir cap|','Power steering reservoir|'),('Front brake caliper','Steering knuckle'),('Front brake disc','Front axle hub'),('Front drive shaft outboard joint','Steering knuckle'),
('Front drive shaft outboard joint','Steering knuckle bush'),
('Steering knuckle oil seal','Steering knuckle'),
('Steering knuckle bush','Steering knuckle'),
('Front drive shaft hub dust seal','Steering knuckle oil seal'),('Front drive shaft inboard joint L|','Front differential intermediate shaft|'),
('Front differential intermediate shaft|','Front differential side gear, left|'),
('Front drive shaft inboard joint','Front differential side gear oil seal'),
('Front differential side gear oil seal L|','Front differential axle tube|'),
('Front differential axle tube|','Front differential|'),
('Front differential side gear oil seal R|','Front differential|'),
('Front differential|','Front differential carrier cover|'),
('Front differential carrier cover|','Front differential mount cushion|'),
('Front differential mount cushion|','Engine crossmember|'),
('Front differential axle tube|','Front differential support, left|'),
('Front differential support, left|','Front suspension crossmember|'),
('Front differential|','Front differential support, right|'),
('Front differential support, right|','Lower arm bracket, rear R|'),
('Front suspension crossmember|','Lower arm bracket, rear'),('Front bump stopper','Frame side rail'),('Front brake flexible hose','Front brake caliper'),('Front brake disc','Front axle hub'),
# Front axle and spindle seats, US 2006 8RG, 8RQ and 8RY.
('Front drive shaft', 'Front drive shaft inner race'),
('Front drive shaft inner race', 'Front drive shaft inner race snap ring'),
('Front drive shaft inner race snap ring', 'Front drive shaft'),
('Front drive shaft inner race', 'Front drive shaft cage'),
('Front drive shaft inner race', 'Front drive shaft balls'),
('Front drive shaft balls', 'Front drive shaft inboard joint'),
('Front drive shaft inboard joint', 'Front drive shaft dust cover'),
('Front drive shaft inboard joint', 'Front drive shaft setting ring'),
('Front drive shaft inboard joint', 'Front drive shaft tulip snap ring'),
('Front drive shaft outboard joint', 'Front drive shaft hub dust seal'),
('Front drive shaft inboard boot', 'Front drive shaft inboard joint'),
('Front drive shaft outboard boot', 'Front drive shaft outboard joint'),
('Front drive shaft inboard boot', 'Front drive shaft'),
('Front drive shaft outboard boot', 'Front drive shaft'),
('Front drive shaft', 'Front drive shaft outboard joint'),
('Front drive shaft outboard joint', 'Steering knuckle needle bearing'),
('Steering knuckle needle bearing', 'Steering knuckle'),
('Steering knuckle needle bearing', 'Steering knuckle bush'),
('Front drive shaft inboard joint R|', 'Front differential side gear, right|'),
('Front drive flange', 'Front drive flange cap'),
('Front drive flange', 'Front drive shaft snap ring'),
('Front drive shaft snap ring', 'Front drive shaft outboard joint'),
('Front hub inner bearing', 'Steering knuckle'),
('Front hub inner bearing', 'Front hub inner bearing cup'),
('Front hub inner bearing cup', 'Front axle hub'),
('Front hub outer bearing', 'Steering knuckle'),
('Front hub outer bearing', 'Front hub outer bearing cup'),
('Front hub outer bearing cup', 'Front axle hub'),
('Front hub oil seal', 'Front axle hub'),
('Front hub oil seal', 'Steering knuckle'),
('Front hub outer bearing', 'Front hub claw washer'),
('Front hub claw washer', 'Front hub adjusting nut'),
('Front hub adjusting nut', 'Front hub lock washer'),
('Front hub lock washer', 'Front hub lock nut'),
('Front hub adjusting nut', 'Steering knuckle'),
('Front hub lock nut', 'Steering knuckle'),
('Front drive flange','Front axle hub'),('Front drive flange','Front drive shaft outboard joint'),('Front axle hub','Front wheel and tire'),('Front brake pistons','Front brake caliper'),('Front brake pistons','Front pad shims and retainers'),('Front pad shims and retainers','Front brake pads'),('Front brake pads','Front brake disc'),('Front pad pins and clip','Front brake caliper'),('Front brake dust cover','Steering knuckle'),('Front speed sensor','Steering knuckle'),('Rear brake disc','Rear axle hub'),('Rear brake disc','Rear wheel and tire'),('Rear axle hub','Rear brake backing plate'),('Rear brake backing plate','Rear axle housing|'),('Rear caliper torque plate','Rear axle housing|'),('Rear brake caliper','Rear caliper sliding pins'),('Rear caliper sliding pins','Rear caliper torque plate'),('Rear brake piston','Rear brake caliper'),('Rear brake piston','Rear pad shims and support plates'),('Rear brake pads','Rear brake disc'),('Rear pad shims and support plates','Rear brake pads'),('Rear caliper hose','Rear brake caliper'),('Rear caliper hose','Rear axle brake tube'),('Rear axle brake tube L|','Rear brake flexible hose L|'),('Rear axle brake tube R|','Rear brake flexible hose R|'),('Rear brake flexible hose L|','Rear brake hose bracket|'),('Rear brake flexible hose R|','Rear brake hose bracket|'),('Rear brake hose bracket|','Upper link crossmember|'),('Brake tube, rear left|','Rear brake flexible hose L|'),('Brake tube, rear right|','Rear brake flexible hose R|'),('Brake tube, front left|','Front brake flexible hose L|'),('Brake tube, front right|','Front brake flexible hose R|'),('Brake tube, front left|','Brake master cylinder and booster|'),('Brake tube, front right|','Brake master cylinder and booster|'),('Brake tube, rear left|','Brake master cylinder and booster|'),('Brake tube, rear right|','Brake master cylinder and booster|'),('Parking brake cable','Parking brake bellcrank'),('Parking brake lever|','Parking brake cable, front|'),
('Parking brake cable, front|','Parking brake equalizer|'),
('Parking brake equalizer|','Parking brake cable'),('Parking brake bellcrank','Rear brake backing plate'),('Parking brake shoe lever','Parking brake bellcrank'),('Parking brake shoes','Parking brake shoe springs'),('Parking brake shoe strut and adjuster','Parking brake shoes'),('Brake fluid reservoir|','Brake master cylinder and booster|'),('Brake booster pump hose and tube|','Brake booster pump motor|'),('Brake booster pump hose and tube|','Brake fluid reservoir|'),('Brake booster pump hose and tube|','Brake master cylinder and booster|'),('Brake booster accumulator|','Brake booster pump motor|'),('Brake booster accumulator|','Brake booster pump brackets|'),('Master cylinder pressure sensor|','Brake master cylinder and booster|'),('Brake master cylinder and booster|','Dash panel (firewall)|'),('Brake pedal|','Brake pedal bracket|'),('Brake pedal lever and link|','Brake pedal bracket|'),('Brake pedal lever and link|','Brake master cylinder and booster|'),('Brake pedal lever and link|','Brake pedal|'),('Stop light switch|','Brake pedal bracket|'),('AHC damping actuator, rear','Frame side rail'),('AHC height control accumulator|','Frame side rail L|'),('AHC control valve assembly|','Frame side rail L|'),
('AHC height sensor, front','Frame side rail'),('AHC height sensor, front','Front upper suspension arm'),('AHC pressure hose, front','Front shock absorber'),('AHC pressure hose, rear','Rear shock absorber'),
('Rear lower control arm','Rear lower link bracket'),('Rear lower control arm','Rear axle housing|'),('Rear upper control arm','Rear upper link bracket'),('Rear upper control arm','Rear axle housing|'),('Rear lateral control rod|','Rear lateral rod bracket|'),('Rear lateral control rod|','Rear axle housing|'),('Rear lateral rod bracket|','Frame side rail R|'),('Rear coil spring','Rear axle housing|'),('Rear coil spring','Rear spring insulator'),('Rear spring insulator','Rear spring seat'),('Rear follow spring','Rear spring seat'),('Rear shock absorber','Rear shock lower bush'),('Rear shock lower bush','Rear axle housing|'),
('Rear shock lower bolt','Rear shock lower bush'),('Rear shock lower bolt','Rear axle housing|'),
('Rear shock absorber', 'Rear shock lower cushion'),
('Rear spring seat', 'Frame side rail'),
('Rear spring seat', 'Body mount stopper'),
('Upper link crossmember|','Rear upper link bracket'),
('Upper link crossmember|','Frame side rail'),
('Power steering tube clamp|','Power steering pressure hose|'),
('Power steering tube clamp|','Power steering return hose|'),
('Power steering tube clamp|','Steering gear|'),
# Washer tank, removable protector and filler, paired pumps and W1.
('Washer jar bolts|','Front fender apron L|'),
('Washer jar bolts|','Washer jar protector|'),
('Washer jar bolts|','Windshield washer jar|'),
('Washer jar protector|','Windshield washer jar|'),
('Washer jar filler|','Windshield washer jar|'),
('Washer jar filler|','Radiator support L|'),
('Washer jar filler|','Washer jar filter|'),
('Washer jar filler|','Washer jar cap|'),
('Washer wiring (W1)|','Engine room main wire|'),
('Washer wiring (W1)|','Front washer motor|'),
('Washer wiring (W1)|','Rear washer motor|'),
('Front washer motor|','Windshield washer jar|'),
('Rear washer motor|','Windshield washer jar|'),
('Front washer motor|','Windshield washer hose, supply|'),
('Rear washer motor|','Rear washer hose, body|'),
# BRM080E DI-9 A, E, F, H and K. Check the stack on both rails.
('Body mount seat 1','Radiator support|'),
('Body mount seat 1','Radiator support'),
('Body mount seat 2','Dash panel (firewall)|'),
('Body mount seat 3','Front floor panel|'),
('Body mount seat 4','Front floor panel|'),
('Body mount seat 5','Rear floor panel|'),
*[(f'Body mount seat {i}',f'Body mount cushion {i}') for i in (1,2,4,5)],
*[(f'Body mount cushion {i}',f'Body mount bracket {i}') for i in range(1,6)],
('Rear shock lower cushion', 'Rear spring seat'),
('Rear shock upper cushion', 'Rear spring seat'),
('Rear shock absorber', 'Rear shock upper cushion'),
('Rear shock upper cushion', 'Rear shock top nut'),
('Rear shock top nut', 'Rear shock absorber'),
('AHC pressure hose, rear', 'Rear shock upper cushion'),
('AHC pressure hose, rear', 'AHC hose O-ring, rear'),
('AHC pressure hose, rear', 'AHC hose backup ring, rear'),
('AHC hose O-ring, rear', 'Rear shock upper cushion'),
('AHC hose backup ring, rear', 'Rear shock absorber'),

('Rear stabilizer bar|','Rear stabilizer bar bracket'),('Rear stabilizer bar bracket','Rear axle housing|'),('Rear stabilizer bar|','Rear stabilizer link'),('Rear stabilizer link','Rear stabilizer link bracket'),('Rear stabilizer link bracket','Frame side rail'),('Rear axle hub','Rear brake backing plate'),('AHC height sensor, rear|','Upper link crossmember|'),('AHC height sensor, rear|','Rear upper control arm L|'),('Rear propeller shaft flange yoke, rear|','Rear differential drive pinion|'),('Rear propeller shaft flange yoke, front|','Transfer rear output flange|'),('Rear propeller shaft spider, rear|','Rear propeller shaft|'),('Rear propeller shaft spider, front|','Rear propeller shaft|'),('Front propeller shaft flange yoke, front|','Front differential drive pinion|'),('Front propeller shaft flange yoke, rear|','Transfer front output shaft|'),('Front propeller shaft spider, rear|','Front propeller shaft|'),('Front propeller shaft spider, front|','Front propeller shaft|'),
('Body mount seat 3','Body mount cushion 3'),('Transmission mount|','Transmission crossmember|'),('Transmission mount|','Automatic transmission (A750F)|'),('Engine mount','Engine crossmember|'),('AHC damping actuator, front','Frame side rail'),
# Front mount sandwich, block ears and frame perches.
('Engine mount','Engine mount stabilizer'),
('Engine mount stabilizer','Engine mount bracket'),
('Engine mount','Engine mount bracket'),
('Engine mount bracket','Cylinder block|'),
# Fuel return line from the regulator to the top of the tank.
('Fuel pressure regulator|','Fuel pressure regulator vacuum hose|'),
('Fuel pressure regulator|','Fuel return hose|'),
('Fuel return hose|','Fuel return pipe|'),
('Fuel return pipe|','Fuel return hose, to the frame|'),
('Fuel return pipe clamp|','Fuel return hose, to the frame|'),
('Fuel return hose, to the frame|','Fuel return tube|'),
# Service faces in RM0000018YD000X and RM0000018YC000X. Check
# both faces of each replacement gasket as well as the swept tubes.
('Cylinder head','Exhaust manifold gasket'),
('Exhaust manifold gasket','Exhaust manifold'),
('Exhaust manifold','Exhaust manifold heat insulator'),
('Exhaust manifold','Air injection rail on exhaust manifold'),
('Exhaust manifold','Air-fuel ratio sensor'),
('Exhaust manifold','Exhaust pipe gasket, front'),
('Exhaust pipe gasket, front','Exhaust front pipe'),
('Exhaust front pipe','Exhaust catalytic converter'),
('Exhaust catalytic converter','Oxygen sensor, between catalyst bricks'),
('Exhaust catalytic converter','Converter core 1'),
('Exhaust catalytic converter','Converter core 2'),
('Exhaust front pipe','Exhaust pipe gasket, rear'),
('Exhaust pipe gasket, rear L|','Exhaust front pipe No.2|'),
('Exhaust pipe gasket, rear R|','Exhaust center pipe|'),
('Exhaust front pipe No.2|','Exhaust pipe gasket, crossover|'),
('Exhaust pipe gasket, crossover|','Exhaust center pipe|'),
('Exhaust center pipe|','Muffler inner pipes and walls|'),
('Muffler inner pipes and walls|','Exhaust muffler|'),
('Muffler inner pipes and walls|','Muffler control valve|'),
('Muffler inner pipes and walls|','Exhaust pipe gasket, tail|'),
('Exhaust pipe gasket, tail|','Exhaust pipe clamp|'),
('Exhaust pipe gasket, tail|','Exhaust tail pipe|'),
('Exhaust tail pipe|','Exhaust resonator|'),
# Each rubber hanger spans the exhaust and its frame attachment.
('Exhaust hanger 1|','Exhaust front pipe No.2|'),
('Exhaust hanger 1|','Center crossmember|'),
('Exhaust hanger 2|','Exhaust muffler|'),
('Exhaust hanger 2|','Frame side rail R|'),
('Exhaust hanger 3|','Exhaust muffler|'),
('Exhaust hanger 3|','Exhaust support heat insulator|'),
('Exhaust hanger 4|','Exhaust muffler|'),
('Exhaust hanger 4|','Exhaust support heat insulator|'),
('Exhaust hanger 5|','Exhaust resonator|'),
('Exhaust hanger 5|','Frame side rail R|'),
('Exhaust hanger 6|','Exhaust resonator|'),
('Exhaust hanger 6|','Frame side rail R|'),
('Exhaust support heat insulator|','Exhaust pipe damper|'),
('Exhaust support heat insulator|','Frame side rail R|'),
# The lower cover pairs with the upper shell. All seven socket backs
# point at their own branch of the column wire.
('Steering column cover|','Upper steering column cover|'),
('Steering column|','Steering lock and ignition switch|'),
('Steering column|','Steering tilt motor|'),
('Steering column|','Steering telescopic motor|'),
# EM0011U InpaneL-W1 and PTPT 1/2. I18 and T4 branch from the
# dash loom directly. T9 is reached through the column sub-harness.
('Dash wire|','Steering lock and ignition switch|'),
# Moonroof in the closed, indexed position. Check all four housing
# outlets, body-side hose guides and rear grommets against the wheelhouses.
('Sliding roof weatherstrip|','Sliding roof glass|'),
('Sliding roof side garnish','Sliding roof glass|'),
('Sliding roof drive gear|','Sliding roof housing|'),
('Sliding roof drive gear|','Roof No.1 wire|'),
('Sliding roof drive cable','Sliding roof drive gear|'),
('Sliding roof drive cable','Sliding roof glass|'),
('Sliding roof drive cable','Sliding roof cable guide casing|'),
('Sliding roof drive cable','Sliding roof guide block'),
('Sliding roof rear drip channel|','Sliding roof drive cable'),
('Sliding roof sunshade|','Sliding roof housing|'),
('Sliding roof housing bracket, front','Roof panel|'),
('Sliding roof housing bracket, rear','Roof panel|'),
('Sliding roof drain hose, front','Door opening frame'),
('Sliding roof drain hose, rear','Door opening frame'),
('Sliding roof drain hose, rear','Wheel house'),
('Sliding roof housing bracket, front','Sliding roof housing|'),
('Sliding roof housing bracket, rear','Sliding roof housing|'),
('Sliding roof guide rail stopper','Sliding roof housing|'),
('Sliding roof panel stopper','Sliding roof housing|'),
('Sliding roof guide block','Sliding roof housing|'),
('Sliding roof wind deflector|','Sliding roof housing|'),
('Sliding roof rear drip channel|','Sliding roof housing|'),
('Sliding roof drive cable','Sliding roof housing|'),
('Sliding roof drain hose, front','Sliding roof housing|'),
('Sliding roof drain hose, rear','Sliding roof housing|'),
('Dash wire|','Connector II3|'),('Column wire|','Connector II3|'),
('Dash wire|','Connector II4|'),('Column wire|','Connector II4|'),
('Dash wire|','Connector II5|'),('Column wire|','Connector II5|'),
('Instrument panel integration wire|','Connector IH2|'),('Column wire|','Connector IH2|'),
('Column wire|','Steering tilt motor|'),
('Dash wire|','Steering telescopic motor|'),
('Column wire|','Combination switch|'),
('Column wire|','Headlight dimmer switch|'),
('Column wire|','Wiper and washer switch|'),
('Combination switch|','Tilt and telescopic switch|'),
('Combination switch|','Steering angle sensor|'),
# Each flexible hose is retained through an eye in the axle stay.
# The plate, not the two separate hose fittings, bolts to the housing.
('Rear brake flexible hose','Rear axle brake hose bracket|'),('Rear axle brake hose bracket|','Rear axle housing|'),
('Frame side rail','Front bumper reinforcement|'),('Front bumper reinforcement|','Front bumper energy absorber|'),
('Front bumper energy absorber|','Front bumper cover|'),('Front bumper cover|','Front bumper reinforcement|'),
('Front bumper cover|','Fog light'),
('Rear bumper cover|','Spare wheel carrier lid|'),
('Rear bumper reinforcement|','Back step reinforcement|'),
('Rear bumper reinforcement|','Rear bumper cover|'),
('Rear bumper extension mounting bracket','Back step reinforcement|'),
('Rear bumper extension mounting bracket','Frame side rail'),
# Engine dress cover and filler. The rear studs stay on their brackets.
('V-bank cover|','V-bank cover bracket No.1|'),
('V-bank cover|','V-bank cover bracket No.2|'),
('V-bank cover|','V-bank cover bracket No.3|'),
('V-bank cover|','V-bank cover bracket No.4|'),
('V-bank cover bracket No.1|','Intake manifold|'),
('V-bank cover bracket No.2|','Intake manifold|'),
('V-bank cover bracket No.3|','Intake manifold|'),
('V-bank cover bracket No.4|','Intake manifold|'),
('Oil filler cap|','Oil filler cap housing|'),
('Oil filler cap housing|','Oil filler housing gasket|'),
('Oil filler housing gasket|','Cylinder head cover L|'),
('Oil dipstick guide|','Engine oil dipstick|'),
('Oil dipstick guide|','No.1 oil pan|'),
('Dipstick guide O-ring|','No.1 oil pan|'),
('Dipstick guide O-ring|','Oil dipstick guide|'),
('EVAP line, canister to purge valve|','Purge valve (VSV for EVAP)|'),
('EVAP line, canister to purge valve|','EVAP service port|'),
('Fuel return and EVAP hose clips|','EVAP line, canister to purge valve|'),
('Fuel return and EVAP hose clips|','Fuel return hose, to the frame|'),
('Rear caliper hose','Rear caliper hose bracket'),('Rear caliper hose bracket','Rear axle housing|'),
('Front brake flexible hose','Front brake hose bracket'),('Front brake hose bracket','Frame side rail')]
# Front heater, heater pipes, both servos, the sample hose and each
# slip joint to the pad remain seated after fitting.
J += [(a+'|',b+'|') for a,b in [
    ('Front heater unit case', 'Air duct (foot)'),
    ('Front heater unit case', 'Air duct (vent)'),
    ('Front heater unit case', 'Air duct (defroster)'),
    ('Front heater unit case', 'Air mix servomotor'),
    ('Front heater unit case', 'Air outlet servomotor'),
    ('Front heater unit case', 'Heater pipe bracket'),
    ('Front heater unit case', 'Heater radiator (heater core)'),
    ('Front heater unit case', 'Heater pipe clamp'),
    ('Front heater unit case', 'Front heater aspirator'),
    ('Front heater unit case', 'Dash panel (firewall)'),
    ('Front heater unit case', 'Front cooling unit case'),
    ('Air mix servomotor', 'Air mix damper'),
    ('Air outlet servomotor', 'Air outlet damper'),
    ('Mode damper control link', 'Air outlet damper'),
    ('Heater radiator packing', 'Heater radiator (heater core)'),
    ('Heater radiator (heater core)', 'Heater pipe clamp'),
    ('Heater radiator (heater core)', 'Heater pipe bracket'),
    ('Room temperature sensor, front', 'Front heater aspirator'),
    ('Room temperature sensor, front', 'Lower No.1 panel'),
    ('Heater radiator packing', 'Dash panel (firewall)'),
    ('Dash wire', 'Room temperature sensor, front'),
    ('Dash wire', 'Air mix servomotor'),
    ('Dash wire', 'Air outlet servomotor'),
    ('Air duct (vent)', 'Heater to register duct No.2'),
    ('Air duct (vent)', 'Heater to register duct No.3'),
    ('Air duct (vent)', 'Heater to register duct No.4'),
    ('Air duct (vent)', 'Heater to register duct No.5'),
    ('Heater to register duct No.2', 'Heater to register duct No.1'),
    ('Air duct (defroster)', 'Defroster nozzle'),
]]
# Instrument panel crossbar, its service brackets, and the connector halves
# that separate with the rear switch and right-hand evaporator unit.
J += [(a+'|',b+'|') for a,b in [
    ('Instrument panel reinforcement', 'Dash panel (firewall)'),
    ('Instrument panel reinforcement', 'No.1 instrument panel brace'),
    ('Instrument panel reinforcement', 'Instrument panel to floor brace'),
    ('No.1 instrument panel brace', 'Instrument panel brace mounting bracket'),
    ('Instrument panel to floor brace', 'Instrument panel brace mounting bracket'),
    ('Instrument panel brace mounting bracket', 'Front floor panel'),
    ('Instrument panel reinforcement', 'Front passenger airbag'),
    ('Instrument panel reinforcement', 'AHC control unit (ECU)'),
    ('Instrument panel reinforcement', 'Gateway ECU'),
    ('Rear A/C control switch', 'Floor No.2 wire'),
    ('Rear A/C control switch', 'Roof headlining'),
    ('Room temperature sensor, rear', 'Floor No.2 wire'),
    ('Room temperature sensor, rear', 'Roof headlining'),
    ('Rear A/C amplifier', 'Floor No.2 wire'),
    ('A/C sub wire', 'Rear cooler blower motor'),
    ('A/C sub wire', 'Rear cooler relay'),
    ('A/C sub wire', 'Rear cooler power transistor'),
    ('A/C sub wire', 'Rear evaporator temperature sensor'),
    ('A/C sub wire', 'Rear expansion valve with magnetic valve'),
    ('Rear evaporator', 'Rear evaporator temperature sensor'),
    ('Front passenger airbag', 'Instrument panel'),
    ('Front passenger airbag', 'Dash wire'),
]]
# Rear cooling unit. Keep all three pairs of connections distinct.
# The shaped lower case must leave room to slide off the underbody plate.
J += [(a+'|',b+'|') for a,b in [
    ('Rear cooling unit case', 'Rear cooler air duct'),
    ('Rear cooling unit case', 'Rear cooler blower housing'),
    ('Rear cooling unit case', 'Rear cooler blower motor'),
    ('Rear cooling unit case', 'Rear A/C amplifier'),
    ('Rear cooling unit case', 'Rear cooler inlet seal'),
    ('Rear cooling unit case', 'Rear cooler drain hose No.1'),
    ('Rear cooling unit case', 'Rear cooler drain hose No.2'),
    ('Rear cooling unit case', 'Rear cooler power transistor'),
    ('Rear cooling unit case', 'Rear cooler relay'),
    ('Rear cooling unit case', 'Rear evaporator'),
    ('Rear cooler blower housing', 'Rear cooler blower motor'),
    ('Rear cooler inlet seal', 'Quarter trim panel R'),
    ('Rear cooler drain hose No.1', 'Rear floor panel'),
    ('Rear cooler drain hose No.2', 'Rear floor panel'),
    ('Rear cooler floor tubes', 'Rear cooler floor tube seals'),
    ('Rear cooler floor tubes', 'Rear cooler tube plate'),
    ('Rear cooler floor tubes', 'Rear evaporator pipes'),
    ('Rear cooler floor tubes', 'Rear evaporator pipe seals'),
    ('Rear evaporator pipes', 'Rear evaporator pipe seals'),
    ('Rear evaporator pipes', 'Rear expansion valve seals'),
    ('Rear expansion valve with magnetic valve', 'Rear evaporator pipes'),
    ('Rear evaporator', 'Rear expansion valve with magnetic valve'),
    ('Rear expansion valve with magnetic valve', 'Rear expansion valve seals'),
    ('Rear expansion valve seals', 'Rear evaporator'),
    ('Rear cooling unit case', 'Rear cooler floor tubes'),
    ('Rear cooling unit case', 'Rear evaporator pipes'),
    ('Rear cooler floor tubes', 'A/C liquid tube, rear, under the floor'),
    ('Rear cooler floor tubes', 'A/C suction tube, rear, under the floor'),
    ('Rear cooler tube plate', 'A/C liquid tube, rear, under the floor'),
    ('Rear cooler tube plate', 'A/C suction tube, rear, under the floor'),
    ('Rear cooler floor tube seals', 'A/C liquid tube, rear, under the floor'),
    ('Rear cooler floor tube seals', 'A/C suction tube, rear, under the floor'),
]]
# 2UZ rear seal and bypass, drive plate and A750F pump/cooler. Adjacent contacts
# to both seats of each spacer and each seal are intentional.
BELL_JOINTS=[
    ('Crankshaft', 'Drive plate front spacer'),
    ('Drive plate front spacer', 'Drive plate and ring gear'),
    ('Drive plate and ring gear', 'Drive plate rear spacer'),
    ('Drive plate mounting bolts', 'Drive plate rear spacer'),
    ('Drive plate mounting bolts', 'Crankshaft'),
    ('Drive plate and ring gear', 'Torque converter setting bolts'),
    ('Drive plate and ring gear', 'Torque converter'),
    ('Torque converter', 'Torque converter setting bolts'),
    ('Torque converter', 'Transmission pump drive gear'),
    ('Torque converter', 'Transmission front pump oil seal'),
    ('Transmission front pump oil seal', 'Transmission oil pump'),
    ('Automatic transmission (A750F)', 'Transmission oil pump'),
    ('Transmission pump driven gear', 'Transmission oil pump'),
    ('Transmission pump drive gear', 'Transmission pump driven gear'),
    ('Transmission pump stator shaft', 'Transmission oil pump'),
    ('Transmission pump stator shaft', 'Torque converter stator'),
    ('Transmission input shaft', 'Torque converter turbine'),
    ('Transmission input shaft', 'Transmission pump seal rings'),
    ('Transmission input shaft', 'Input shaft and clutch drum'),
    ('Crankshaft', 'Torque converter'),
    ('Cylinder block', 'Rear oil seal retainer'),
    ('Cylinder block', 'Automatic transmission (A750F)'),
    ('Cylinder block', 'Flywheel housing under cover'),
    ('Rear crankshaft oil seal', 'Crankshaft'),
    ('Rear crankshaft oil seal', 'Rear oil seal retainer'),
    ('Rear oil seal retainer', 'Rear oil seal retainer O-ring'),
    ('Cylinder block', 'Rear oil seal retainer O-ring'),
    ('Transmission pump outer O-ring', 'Automatic transmission (A750F)'),
    ('Transmission pump inner O-ring', 'Transmission oil pump'),
    ('Transmission pump outer O-ring', 'Transmission oil pump'),
    ('Transmission pump inner O-ring', 'Transmission pump stator shaft'),
    ('Transmission input shaft', 'Transmission pump stator shaft'),
    ('Water bypass pipe', 'Cylinder block'),
    ('Water bypass pipe', 'Engine No.2 wire'),
    ('Water bypass pipe O-ring', 'Water bypass pipe'),
    ('Water bypass pipe O-ring', 'Water pump'),
    ('Water bypass pipe', 'Heater hose, outlet tee to engine'),
    ('Automatic transmission (A750F)', 'Transmission oil cooler tube unions'),
    ('Transmission oil cooler tube union O-rings', 'Transmission oil cooler tube unions'),
    ('Transmission oil cooler tube union O-rings', 'Automatic transmission (A750F)'),
    ('Automatic transmission (A750F)', 'Transmission oil cooler tube clamp'),
    ('Transmission oil cooler tube clamp', 'Transmission oil cooler pipe, to the cooler'),
    ('Transmission oil cooler tube clamp', 'Transmission oil cooler pipe, from the cooler'),
    ('Transmission oil cooler tube unions', 'Transmission oil cooler pipe, to the cooler'),
    ('Transmission oil cooler tube unions', 'Transmission oil cooler pipe, from the cooler'),
    ('Transmission oil cooler pipe, to the cooler', 'Fan shroud'),
    ('Transmission oil cooler pipe, from the cooler', 'Fan shroud'),
    ('Transmission oil cooler pipe, to the cooler', 'Transmission oil cooler hose, to radiator'),
    ('Transmission oil cooler pipe, from the cooler', 'Transmission oil cooler hose, return'),
    ('Transmission oil cooler hose, to radiator', 'Radiator'),
    ('Transmission oil cooler hose, from radiator', 'Radiator'),
    ('Transmission oil cooler hose, from radiator', 'Transmission oil cooler pipe bracket'),
    ('Transmission oil cooler hose, return', 'Transmission oil cooler pipe bracket'),
    ('Transmission oil cooler pipe bracket', 'Transmission oil cooler inlet hose'),
    ('Transmission oil cooler pipe bracket', 'Transmission oil cooler outlet hose'),
    ('Transmission oil cooler', 'Transmission oil cooler inlet hose'),
    ('Transmission oil cooler', 'Transmission oil cooler outlet hose'),
]
J.extend((x+"|",y+"|") for x,y in BELL_JOINTS)
def full(n,s): return n[:-1] if n.endswith('|') else n+s
MODE=sys.argv[-1]
bad=0
checked=set()
# Both sides of the rear-axle register, plus the bearings, plugs and
# shaft ends shown in the 4101 inspection views. These envelopes test
# positioning of the model only, not actual bearing or gear clearances.
DIFF_JOINTS=[
    ('Rear axle housing','Rear differential '+suffix)
    for suffix in ('carrier','filler plug','drain plug')
] + [
    ('Rear differential '+a,'Rear differential '+b)
    for a,b in [('drive pinion','carrier'),('ring gear and case','carrier'),
                ('ring gear and case','drive pinion'),('spider','ring gear and case')]
] + [('Rear differential spider','Rear differential pinion '+str(i)) for i in range(1,5)]
for suffix,side in (('L','left'),('R','right')):
    DIFF_JOINTS.extend([
        ('Rear differential side gear, '+side,'Rear axle shaft '+suffix),
        ('Rear differential ring gear and case','Rear differential side gear, '+side),
        ('Rear axle shaft '+suffix,'Rear axle hub '+suffix)])
J.extend((a+'|',b+'|') for a,b in DIFF_JOINTS)
for a,b in (J if MODE=="joints" else []):
    for s in (' L',' R'):
        x,y=full(a,s),full(b,s)
        key=tuple(sorted((x,y)))
        if key in checked:continue
        checked.add(key)
        if x not in O or y not in O: print('MISSING',x if x not in O else y); bad+=1; continue
        d=dist(x,y)
        limit=.8 if x.startswith('Front bumper') or y.startswith('Front bumper') else 1.6
        if (x,y) in BELL_JOINTS:limit=.8
        if (x,y) in DIFF_JOINTS:limit=1.
        if x=='Steering column' and y=='Instrument panel reinforcement':limit=1.
        if d>limit: print(f'GAP {d:7.2f} mm  {x}  |  {y}'); bad+=1
if MODE=='joints':
    # The side flange itself can pass a nearest-surface check with
    # missing clips. Check each retainer against the top of the box.
    top='Front console panel'
    base='Front console box'
    if top in O and base in O:
        me=O[top].data
        markers=me.attributes.get('fst')
        slots={}
        if markers is not None:
            for face,mark in zip(me.polygons,markers.data):
                if mark.value%10==5:
                    slots.setdefault(mark.value,set()).update(face.vertices)
        if len(slots)!=6:
            print('Unexpected console retainer count',len(slots))
            bad+=1
        for key,ids in slots.items():
            points=geo(top)[0][list(ids)]
            gap=min(tr(base).find_nearest(Vector(v))[3] for v in points)
            if gap>1.6:
                print('GAP console retainer at',points.mean(0).round(1),round(gap,2))
                bad+=1
        print('Upper console clips checked',len(slots))
    # Check four points on the cone and four on the dust cap. A ray
    # outboard from the cabin should meet only the cloth, then the cone.
    # The 20–60 mm band is a model sanity check, not a Toyota dimension.
    speaker='Woofer with box'
    trim='Quarter trim panel L'
    cloth='Quarter trim lower board, left'
    if {speaker,trim,cloth} <= O.keys():
        for radius in (10,52):
            for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
                start=Vector((2980+dx*radius,680,1113+dz*radius))
                ray=Vector((0,1,0))
                outer=tr(trim).ray_cast(start,ray,110)[0]
                mesh=tr(cloth).ray_cast(start,ray,105)[0]
                cone=tr(speaker).ray_cast(start,ray,108)[0]
                if outer is not None or mesh is None or cone is None or not 20<cone.y-mesh.y<60:
                    print('BLOCKED speaker or missing grille',tuple(start),mesh,cone,outer)
                    bad+=1
        print('LH woofer aperture checked at 8 points')
    # A housing can remain at its device while the fit solver removes
    # every terminal inside it. Probe both sides of each blade pocket.
    # These are local mesh dimensions, not workshop measurements.
    import lc_accessory_wire as access
    devices={'A29':'Ashtray illumination','C10':'Cigarette lighter socket',
             'C11':'Cigarette lighter illumination','P4':'Front power outlet',
             'P9':'Rear power outlet','W4':'Woofer with box'}
    blades=0
    for code,device in devices.items():
        loom=access.FLOOR if code in ('P9','W4') else access.DASH
        if device not in O or loom not in O:
            print('Missing accessory housing',code,device,loom)
            bad+=1
            continue
        f,pins=access.cavities(code)
        axis=Vector(f(0,0,1)-f(0,0,0))
        for pin,(x,y) in pins.items():
            blade=tr(device).ray_cast(Vector(f(x,y,3)), -axis, 3)[3]
            seat=tr(loom).ray_cast(Vector(f(x,y,-.3)), axis, 4)[3]
            if blade is None or seat is None or abs(blade-1.14)>.05 or abs(seat-2.76)>.05:
                print('GAP missing or blocked terminal',code,pin,blade,seat)
                bad+=1
            else:blades+=1
    print('Accessory terminals and pockets checked',blades)
    print('joints checked',len(checked),'open',bad)
    sys.stdout.flush()
    import os
    os._exit(0)
# ---- motion
def moved(n,d,M): return R.moved(geo(n)[0],d,M)
RG={}
for n,o in O.items():
    r=R.rig_of(o['part'],{'left':'L','right':'R'}.get(o['side'],''))
    if r: RG[n]=r
MODE=='list' and print('moving parts',len(RG),'spec names not in the model:',[k for k in R.spec() if not any(o['part']==k for o in O.values())])
B={n:(geo(n)[0].min(0),geo(n)[0].max(0)) for n in O}
def PO(h):
    M=R.pose2(*h[:2]); return R.steered(M,h[2])[0] if len(h)>2 else M
def pairs(h):
    M=PO(h) if h else {}; Q={n:(moved(n,d,M) if h else geo(n)[0]) for n,d in RG.items()}; TT={n:tree(P,geo(n)[1]) for n,P in Q.items()}; out={}
    for n,P in Q.items():
        lo,hi=P.min(0),P.max(0)
        for m in O:
            if m==n or (m in RG and m<n): continue
            if m in RG and 'b' not in RG[m] and 'b' not in RG[n] and RG[m]['a']==RG[n]['a']: continue
            a,b=(Q[m].min(0),Q[m].max(0)) if m in RG else B[m]
            if (lo>b).any() or (hi<a).any(): continue
            k=TT[n].overlap(TT[m] if m in RG else tr(m))
            if k:
                F=geo(n)[1]; c=np.array([P[list(F[i])].mean(0) for i in {i for i,_ in k}]); out[tuple(sorted((n,m)))]=(len(k),[int(v) for v in np.median(c,0)],[int(v) for v in np.ptp(c,0)])
    return out
N=pairs(0)
def deep(k,h):
    a,b=k; M=PO(h) if h else None; g=lambda n: moved(n,RG[n],M) if (h and n in RG) else geo(n)[0]
    m=0
    for p,q in ((a,b),(b,a)):
        t=tree(g(q),geo(q)[1]); P=g(p); Q=g(q); P=P[((P>Q.min(0))&(P<Q.max(0))).all(1)]
        if len(P)>5000: P=P[::len(P)//5000+1]
        for v in P:
            x,nn,_,d=t.find_nearest(Vector(v),60)
            if x is not None and d>m and (Vector(v)-x).dot(nn)<0: m=d
    return round(m,1)
if MODE=='list':
    print('at N',len(N))
    for k,v in N.items(): print('  N',k,v)
for h in ([] if MODE=='list' else [dict(lo=(-50,-40),half=(-25,-20),up=(20,25),hi=(40,50),left=(0,0,89),right=(0,0,-89),leftlo=(-50,-40,89),rightlo=(-50,-40,-89),lefthi=(40,50,89),righthi=(40,50,-89))[MODE]]):
    X=pairs(h); print('height',h,'pairs',len(X),'new',len([k for k in X if k not in N]))
    for k,v in sorted(X.items()):
        d=deep(k,h); e=deep(k,None) if k in N else 0
        if (k not in N and d>1) or d>e+4: print('   ',k,'depth',d,'at N',e,v)
