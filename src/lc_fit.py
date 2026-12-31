"""fit stage: blender -b ../out/raw.blend -P lc_fit.py -- clash.json K N out.npz   works on share K of N of the parts
              blender -b ../out/raw.blend -P lc_fit.py -- join a.npz b.npz ...     puts the shares together as work.blend
A part that touches another gets the pocket, hole or edge that the joint needs, GAP mm clear. Overlaps deeper than LIMIT are left
alone unless JOINT says why the two parts nest, so a part in the wrong place still shows up in the fit test."""
import os, bpy, bmesh, sys, json, re, time, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lc_lib import strip_unreferenced
from mathutils import Vector
from mathutils import Vector; from mathutils.bvhtree import BVHTree
GAP, LIMIT = .4, 12.0
JOINT = [
 (r'^Engine crossmember', r'^Front differential filler plug$', .55, 'clearance at front of differential'),
 (r'^Water inlet$', r'^Thermostat gasket$', .12, 'gasket recess'),
 (r'^Solenoid lock plate,', r'^Transmission solenoid', .1, 'seat on the retaining shoulder'),
 (r'^Power steering pump$', r'^Power steering (pressure port union|flow control valve|valve spring)', .15, 'bore for the part'),
 (r'^Cylinder head [LR]$', r'^Oil control valve filter', .05, 'bore for the part'),

 (r'^Tail gate panel',r'^(Rear combination light, tail gate|Tail gate (?:lock|key|service)|Upper back door striker)',.6,'bore for the part'),
 (r'^Hatch panel',r'^(Rear combination light, tail gate|Rear wiper|Back door (?:inside|outside|lock)|Hatch lower stopper|License plate light|Television camera)',.6,'bore for the part'),
 (r'^Rear combination light, body',r'^(Rear turn signal bulb|Back-up bulb)',.35,'bore for the part'),
 (r'^Inner side panel',r'^Rear combination light,',.45,'bore for the part'),
 (r'^Rear No\.2 seat cushion',r'^Rear No\.2 (?:lap belt|seat inner belt)',.25,'recess for rear buckle'),
 (r'^(Front wheel and tire|Rear wheel and tire|Spare tire$)',r' tire pressure valve and transmitter',.16,'bore for the part'),
 (r'^Outer rear view mirror',r'^Tire pressure antenna',.2,'bore for the part'),
 (r'^Front seat back',r'^Seat side airbag',.4,'bore for the part'),
 (r'^Cylinder head', r'^(Camshaft|Oil control valve|VVT)', .3, 'bore for the part'), (r'^Camshaft timing tube', r'^(Camshaft, intake|VVT-i|Camshaft oil seal|Camshaft timing pulley|Camshaft drive gear)', .1, 'bore for the part'), (r'^(VVT-i vane rotor|Camshaft (timing pulley|drive gear|sub gear|oil seal|bearing caps))', r'^(VVT-i|Camshaft)', .1, 'bore for the part'),
 (r'^Intake manifold', r'^(Intake air control|ACIS|Throttle)', .2, 'bore for the part'), (r'^Air injection pump', r'^Air pump motor', .2, 'bore for the part'), (r'^Air (injection|switching|pressure)', r'^Air (injection|switching|pressure)', .1, 'pushed over the pipe'), (r'^(ACIS|Air (injection|switching))', r'^(ACIS|Air (injection|switching))', .1, 'pushed on'), (r'^Exhaust manifold', r'^Air injection (rail|pipe)', .1, 'part of the casting'), (r'^Cylinder block', r'^(Piston oil jet|Knock sensor)', .2, 'bolted'), (r'^Air cleaner', r'^Air cleaner charcoal', .2, 'fixed in the cap'),
 (r'^Cylinder head [LR]', r'^(Camshaft|Intake valves|Exhaust valves|Spark plug)', .5, 'bearing bores and guides'), (r'^Cylinder block', r'^(Crankshaft|Oil pump)', .5, 'bearing bores'), (r'^Fuel tank$', r'^(Fuel|EVAP)', .3, 'opening for the pump'), (r'^Timing belt cover', r'^(Camshaft|Crankshaft)', 2, 'hole for the shaft'), (r'^Oil filter bracket', r'^(Cylinder block|Engine oil cooler)', .2, 'bolted'), (r'^Inner side panel', r'^Fuel filler', 1, 'opening for the filler'), (r'^Accelerator pedal$', r'^Accelerator pedal position', .2, 'bolted'), (r'^(Front floor|Rear floor)', r'^EVAP line', 2, 'channel under the floor'), (r'^No.[12] oil pan', r'^(Oil strainer|Oil pump|Oil level|Oil pan)', .3, 'opening'), (r'^(Rear floor service|Front floor)', r'^(Fuel pump wire|Rear floor service|Fuel)', .4, 'grommet'),
 (r'^Water inlet housing', r'^(Thermostat|Water pump$|Water inlet$)', .1, 'bore for the part'), (r'^Water (inlet|outlet|pump|bypass)|^Engine oil cooler', r'^(Water (inlet|outlet|pump|bypass)|Oil filter|Engine coolant)', .1, 'bolted'), (r'(hose, in|hose, out|valve to heater|reservoir hose)$', r'^(Water|Heater water|Engine oil cooler|Radiator|Throttle)', .1, 'pushed over the pipe'),
         (r'^Dash panel', r'^Engine room No.2 wire', .4, 'grommet'), (r'^Dash panel', r'^Steering (main shaft|sliding yoke|intermediate|column)', 4, 'hole for the shaft'), (r'^Steering gear$', r'^Steering (rack|control valve|gear bolts|gear bushings|turn pressure)', .1, 'bore for the part'), (r'^(Steering|Power steering|Tie rod)', r'^(Steering|Power steering|Tie rod)', .1, 'joint'), (r'^Dash panel', r'^Brake master cylinder', .1, 'bolted to it'), (r'^AHC (control valve|damping|height control acc|pump)', r'^AHC (line|pressure hose|globe|bleeder)', .2, 'screwed into the port'), (r'^Front pillar garnish', r'^(Front door panel|Door opening frame)', 1, 'trim clear of the door'), (r'^Quarter trim panel, upper', r'^Quarter trim panel [LR]', .4, 'upper trim laps the lower one'),  # (part that is cut, part that stays, gap, why they nest)
 (r'^(Lower arm bracket|Rear (upper|lower) link bracket|Rear lateral rod bracket|Body mount bracket|Rear spring seat|Front shock tower)', r'^(Frame side rail|.*crossmember)', .2, 'welded'),
 (r'crossmember$', r'^Frame side rail', .2, 'welded'), (r'^Body mount cushion', r'^(Frame side rail|Body mount bracket)', .5, 'bolted through'),
 (r'^Engine mount', r'^Engine crossmember', .2, 'bolted'), (r'^Front shock tower', r'^Front shock absorber', .4, 'clamped between the cushions'), (r'^Engine crossmember', r'^Steering gear bracket', .1, 'welded'), (r'^Engine crossmember', r'^Steering rack boot', 3, 'clear of the boot'), (r'^Engine crossmember', r'^(Tie rod|Steering rack end)', 10, 'clear of the moving tie rod'), (r'^Front fender apron|^Wheel house', r'^(Front upper suspension arm|AHC height sensor|AHC pressure hose|Front brake flexible hose)', 8, 'opening for the moving part'), (r'^Engine under cover', r'^(Front lower suspension arm|Lower arm bracket|Tie rod|Steering gear bracket|Torsion)', 8, 'opening for the moving part'),
 (r'^Front shock tower|^Lower arm bracket|^Rear (upper|lower) link bracket|^Rear lateral rod bracket|^Rear spring seat|^Front suspension crossmember|^Upper link crossmember', r'^(Front (upper|lower) suspension arm|Rear (upper|lower) control arm|Rear lateral control rod|Rear shock absorber|Torsion bar)', .6, 'pivot bolt and bush'), (r'^Torsion bar anchor|^Torsion bar torque arm', r'^Torsion bar spring', .3, 'splined'), (r'^Front lower suspension arm', r'^(Torsion bar|Steering knuckle|Front stabilizer link|Front shock)', .3, 'bolted'), (r'^Front upper suspension arm', r'^Steering knuckle', .3, 'ball joint'),
 (r'^Rear axle housing', r'^Rear (upper|lower|lateral|stabilizer|shock)', .3, 'bolted to the ear'), (r'^Rear stabilizer link bracket|^Front stabilizer bar$', r'stabilizer link', .3, 'bolted through'),
 (r'^Front shock tower', r'^Front shock absorber', 4, 'the shock absorber stands in the tower'), (r'^Rear axle housing', r'^Rear differential carrier', .3, 'bolted into the housing'),
 (r'^Steering knuckle', r'^Front axle hub', .4, 'bearing bore'), (r'^No\.1 oil pan', r'^Cylinder block', .2, 'bolted'), (r'^Cylinder block', r'^(A/C compressor|Alternator|Starter|Power steering pump)', .4, 'bolted to a pad'),
 (r'^Timing belt cover', r'^(Timing belt|Water pump|Camshaft|VVT-i|Crankshaft|Timing belt idler|Timing belt tensioner|Radiator hose, upper|Water inlet)', 2, 'hollow cover'), (r'^Radiator hose', r'^(Radiator|Water)', .2, 'pushed over the neck'),
 (r'^(Hatch panel|Tail gate panel)', r'(hinge|striker|High mounted|inside handle)', .5, 'bolted into a recess'), (r'^(Front|Rear) door (panel|trim board)', r'(hinge|door lock|striker)', .5, 'bolted into a recess'), (r'^Door opening frame', r'(hinge|door lock|striker)', .5, 'bolted into a recess'),
 (r'^Instrument panel$', r'(Steering column|Upper steering column|register|Glove|Lower No|Center lower|A/C control|Combination meter|Cluster finish|passenger airbag|Multi-display|Defroster)', .6, 'opening in the dash'), (r'^(Cluster finish panel|Combination meter|Meter lens)', r'^(Upper steering column|Steering column)', 2, 'cut out for the column'), (r'^(Upper steering column cover|Steering column cover)', r'^(Combination switch|Headlight dimmer switch|Wiper and washer switch|Tilt and telescopic switch|Steering lock and ignition)', .8, 'lever slots'),
 (r'^(Front floor carpet|Cargo floor carpet)', r'(hinge|lock|adjuster|leg|hook|striker|Foot rest|console|pedal)', .8, 'cut-out in the carpet'), (r'(seat hinge|seat lock|seat adjuster)', r'^(Front|Rear) floor panel', .2, 'bolted to the floor'), (r'^(Front|Rear) console', r'(lever|adjuster)', 3, 'slot for the lever'),
 (r'^Front mud guard|^Front fender|^Rear mud guard', r'^(Side step|Wheel house)', .4, 'screwed on'), (r'^Wheel house', r'(bumper cover|Frame side rail|mud guard)', 2, 'tucked behind'), (r'^Side body outer|^Back door opening frame', r'^Rear bumper cover', .4, 'hidden behind the cover'),
 (r'^Back door opening frame', r'^(Roof panel|Roof headlining|Inner side panel|Side body)', .2, 'welded flange'), (r'^Quarter trim', r'(Tail gate panel|Back door|Hatch)', 3, 'trimmed at the door'), (r'^(.*seat cushion)', r'seat back', 1, 'soft seat parts press together'),
 (r'seat cushion', r'^Quarter trim', 3, 'corner cut away for the wheel well'), (r'^Radiator support [LR]', r'^Radiator support$', .2, 'welded'), (r'^Front bumper reinforcement', r'^Frame side rail', .3, 'bolted to the rail end'),
 (r'^Brake tube clamps', r'^(Brake tube|Frame side)', .2, 'clamped'), (r'^Front brake caliper|^Rear brake caliper', r'(brake piston|pad pins|sliding pins|flexible hose|caliper hose)', .1, 'bolted or pressed in'), (r'^(Front|Rear) axle hub', r'(hub nuts|hub bearings|drive flange|center cap)', .2, 'bolted'), (r'^Steering knuckle', r'(hub bearings|speed sensor|drive shaft|brake caliper)', .3, 'bore for the part'), (r'^Rear axle housing', r'(torque plate|axle hub|speed sensor|backing plate)', .3, 'bolted to the axle end'), (r'^(Front floor|Dash panel|Front fender apron|Rear floor|Wheel house|Rear console)', r'^(Brake|Parking brake|Rear speed|Front speed|Yaw)', 3, 'hole for the part'),
 (r'^Front console box', r'^Front console panel', .5, 'opening under the panel'), (r'^Radiator grille', r'^(Hood lock|Headlight)', 1, 'opening for the part'), (r'handle|moulding|cover$', r'^(Front door panel|Rear door panel|Quarter trim panel|Side body)', .2, 'sits on the panel'),
 (r'opening trim', r'striker', 2, 'the seal runs behind the striker'), (r'^Back door opening frame', r'^Hatch panel', 2, 'gap around the closed hatch'), (r'^Rear bumper cover', r'^Tail gate panel', 3, 'gap under the closed tail gate'),
 (r'^(Automatic transmission|Transmission oil pan$|Transfer case|Front differential$|Rear differential carrier|Rear axle housing|Torque converter$)', r'^(Input|Intermediate|Center|Front (sun|planet|and|propeller|differential)|Rear (carrier|planet|propeller|differential|axle shaft)|Clutch|Brake B|One-way|Parking lock|Transmission|Transfer|High and low|ATF|Output speed|Lock-up|Torque|Neutral start|No.1 vehicle)', .2, 'bore for the part'),
 (r'^Transmission valve body', r'^(Transmission|ATF)', .1, 'screwed on'), (r'^A/C compressor$', r'^A/C (clutch|compressor)', .2, 'bore for the part'), (r'^(Front cooling|Front heater|Blower) unit case|^Rear (cooling|heater) unit case', r'(servomotor|damper|Evaporator|evaporator|radiator|blower|valve|motor|core|duct|sensor|transistor|controller)', .4, 'opening in the case'),
 (r'^(Dash panel|Front floor|Rear floor|Front fender apron|Inner side panel|Radiator support|Wheel house|Body mount seat)', r'^(A/C|Evaporator|Heater radiator|Rear heater hose|Rear heater radiator pipes|Rear cooler|Front expansion)', 3, 'hole with a grommet'), (r'^(Quarter trim|Rear console|Front floor carpet|Cargo floor)', r'^(Rear (cool|heater|evap|exp)|A/C)', 2, 'opening for the part'),
 (r'^Exhaust (front pipe|center pipe|catalytic|manifold)', r'^Oxygen sensor', .1, 'screwed in'), (r'^Air duct', r'register$', .2, 'pushed together'), (r'^Instrument panel$', r'^Air duct', 1, 'the duct runs behind the panel'), (r'^Exhaust (muffler|catalytic|center|front)', r'^(Muffler|Converter core|Exhaust pipe gasket)', .1, 'inside the part'), (r'^(Front|Rear) floor', r'^Exhaust hanger', .2, 'bolted'), (r'^Roof headlining', r'^(Rear A/C|Room temperature|Rear cooler air)', .4, 'opening in the headlining'),
 (r'^Front floor panel', r'^Dash panel', .2, 'welded'), (r'^Rear A/C duct', r'^Rear cooler air duct', .2, 'pushed together'), (r'^Timing belt cover', r'^(Thermostat|Water inlet|Power steering reservoir)', 1.5, 'recess in the cover'), (r'^Engine crossmember', r'^Front differential$', .2, 'bolted'), (r'^A/C (suction|discharge|liquid)', r'^(Evaporator tubes|A/C magnetic valve|Rear evaporator|Front expansion)', .1, 'connected'), (r'^Cowl side trim', r'reinforcement', 2, 'hole for the bar'),
]
MESH = r'(Camshaft, exhaust|gear|planet|[Cc]arrier|Clutch C\d|Brake B\d|One-way clutch|Input shaft|output shaft|Intermediate shaft|intermediate shaft|pinion|sleeve|differential case|axle shaft|drive shaft|spider|flange yoke|propeller shaft|A/C compressor (piston|shaft)|Parking lock|shift fork|turbine|stator$|Lock-up|Torque converter)'
RANK = [r'(carpet|headlining|insulator)', r'(seal|trim|garnish|scuff|cover$|hose|harness|cable|insulat)', r'(Inner side panel|Wheel house|liner|under cover|floor panel|Dash panel|apron|inner panel)', r'(bracket|support|tower|brace|stay|clamp)', r'.']
SOLID = r'(wire(?: [LR])?$|wire, (left|right)$|^Connector|^Ground point|glass|Windshield|window|emblem|[Nn]ozzle|tire$|wheel [LR]$)'      # never cut
if any(re.search(r'(?:^|[/\\])work\d+$',a) for a in sys.argv): GAP *= 1.6; JOINT = [(p, q, g*1.3+.1, w) for p, q, g, w in JOINT]      # second round: a little more room
SKIN = r'(?i)(paint|glass|lens|chrome|alloy|emblem|Door card finish|Grille shadow|Tweeter shadow|Fascia lettering|Instrument marking)'      # visible outer surfaces: loose pieces with these materials are never cut
def ob(n): return bpy.data.objects[n]
DONE = set()
def choose(a, b, deep):
    # Open-ended sheet lofts are not valid Boolean volumes. A reverse
    # Boolean on the open dashboard would erase a complete duct branch.
    # The service face of a shaft, screw, union or seal must remain intact.
    pair={re.sub(r' [LR]$', '', x) for x in (a,b)}
    # Preserve the small mating lands of the four sensor connectors.
    if deep<1 and (pair=={'Rear speed sensor','Frame wire'} or
        ('Front speed sensor' in pair and any(p.startswith('Engine room No.2 wire, ') for p in pair))):return None
    # Front evaporator / motor interface geometry is already machined.
    # Keep seal faces, fin clip, connector latches and the glove-box
    # hinge axes intact. A clearance cut here will perforate the seals
    # or shear the thermistor tip at its seat between core fins.
    if pair <= {'Evaporator temperature sensor','Front evaporator','Front cooler cover No.1'}:return None
    if pair <= {'Front evaporator','Front expansion valve','Front expansion valve seals',
                'Evaporator tubes','Evaporator tube grommet','Evaporator tube clamps',
                'Evaporator tube seals','A/C suction tube','A/C liquid tube, to the cooling unit'} and deep<1:return None
    if 'Glove compartment damper cord' in pair or pair=={'Glove compartment door','Instrument panel'}:return None
    if 'Lamp wire' in pair and deep<.6:return None
    if 'Dash wire' in pair and any(p in ('Blower motor wire','Air inlet servomotor','Automatic antenna relay',
                'Front passenger airbag','Evaporator temperature sensor') for p in pair) and deep<.6:return None
    if pair <= {'Blower unit case','Blower motor wire','Blower motor controller','Air inlet servomotor',
                'Air inlet damper','Front blower motor'} and deep<.4:return None
    if pair <= {'A/C pressure switch','A/C pressure switch O-ring','A/C liquid tube, condenser to pressure switch'}:return None
    if pair=={'A/C condenser','A/C condenser dryer'}:return None
    # The attachment pads are modeled against their mating faces.
    # Do not cut a generic 3 mm grommet in the radiator support here.
    if 'Radiator support' in pair and any(p.startswith('A/C condenser') for p in pair) and deep<.45:return None
    if pair=={'A/C condenser','A/C liquid tube, condenser to pressure switch'} and deep<1:return None
    if 'Rear floor panel' in pair and any(p.startswith('Rear cooler drain hose') for p in pair) and deep<1:return None

    # Rear lines use a common support plate with two bores. Keep
    # the pipe collars, sealing lands and compressible rings intact.
    if pair <= {'Rear evaporator','Rear evaporator pipes','Rear cooler tube plate',
            'Rear cooler floor tubes','Rear expansion valve with magnetic valve',
            'Rear cooler floor tube seals','Rear evaporator pipe seals','Rear expansion valve seals',
            'A/C liquid tube, rear, under the floor','A/C suction tube, rear, under the floor'}:return None
    if pair=={'Rear cooler blower housing','Rear cooler blower motor'} and deep<.4:return None
    if pair <= {'Throttle body','Throttle valve','Throttle body gasket'}:return None
    # lc_compressor.front_relief already forms the recess and the three
    # mounting lands on the block. These coplanar seats should meet.
    # Inflating the entire 64-piece compressor to "fit" them can also
    # cause runaway memory use in the exact Boolean solver.
    if pair=={'Cylinder block','A/C compressor'} and deep<.15:return None
    if pair=={'Oil pump O-ring','Cylinder block'}:return None
    # These joints have sleeves, grooves and clearance bores explicitly
    # modeled. An offset Boolean will tear a thin seat, tube or collar.
    # The paired sockets and hose beads have physical bores. Do not
    # erase the elastomer at an installed compression fit. Contacts
    # remain in the clash report, including the two under-seat seals.
    if deep<.5 and ('Rear heater radiator pipes' in pair and
           pair & {'Rear heater pipe O-rings','Rear heater pipe grommet'}
        or 'Fuel pump hose' in pair and 'Fuel pump housing' in pair
        or any(p.startswith('Rear heater hose,') for p in pair)
           and pair & {'Rear heater inlet pipe','Rear heater outlet pipe'}):return None
    if pair=={'Radiator drain cock','Radiator drain cock packing'}:return None
    if 'Radiator' in pair and any(p.startswith(('Radiator drain cock',
            'Radiator hose,','Transmission oil cooler hose,')) for p in pair):return None
    if pair=={'Radiator hose, lower','Water inlet'}:return None
    if pair=={'Radiator hose, upper','Water bypass joint, front'}:return None
    if 'Radiator' in pair and 'Radiator cap' in pair and deep<.3:return None
    if all(p.startswith('Radiator ') for p in pair) and any(p.startswith(
            ('Radiator upper ','Radiator lower ','Radiator side plate')) for p in pair) and deep<.35:return None
    if pair=={'Instrument panel','Air duct (vent)'}:return None
    # Front and rear rail studs have explicit round bores. Preserve
    # washers and the nut faces when adding clearance to nearby features.
    if pair=={'Fuel delivery pipe and injectors','Intake manifold'}:return None
    if pair=={'Brake master cylinder and booster','Brake pedal bracket'}:return None
    # Keep the bands that surround each motor and the sliding hardware.
    # Seat foam yields at embedded heating pads and sinuous wire springs.
    if any(p.startswith('Front seat ') and p.endswith(' motor') for p in pair) and 'Front seat power drive' in pair:return None
    if all(p.startswith(('Front seat','Seat No.2 wire','Passenger seat belt reminder sensor',
                         'Seat position sensor','Seat side airbag','Lumbar support switch',
                         'Power seat switch','Connector BM','Connector BO','Connector BN1','Connector Ba1'))
            for p in pair):return None
    if any(re.match(r'^(Intake|Exhaust) valves, cylinder ',p) for p in pair):
        # Seat and stem bores already follow lc_inner.valve. Never form
        # a clearance by removing moving valve heads or machining cams.
        return None
    # Machined thread, end seat and spring recess already exist.
    # Boolean offsets would machine away the relief plug itself.
    if 'Oil pump relief plug' in pair and pair & {'Oil pump','Oil pump relief spring','No.1 oil pan'}:return None
    if pair <= {'Oil dipstick guide','Dipstick guide O-ring','Engine oil dipstick','No.1 oil pan'}:return None
    # The sockets, shock stem, retainers and elastomers already have
    # matching bores. Preserve the seating faces and moving clearances.
    if any(re.match('Front (upper|lower) ball joint ',p) for p in pair):return None
    if any(p in ['Steering knuckle bush','Steering knuckle oil seal'] for p in pair):return None
    if any(p.endswith('shock top nut') for p in pair):return None
    if any(p.startswith('AHC pressure hose, ') for p in pair) and any(
        p.endswith(('shock upper cushion','shock absorber')) for p in pair):return None
    if 'Timing belt cover No.3 gasket' in pair:return None
    if pair=={'AHC control valve gasket','AHC control valve cover'}:return None
    if 'Air tube gaskets' in pair:return None
    if any(p.startswith('Piston oil jet ') for p in pair) and 'Cylinder block' in pair:return None
    if 'Rear No.1 seat lower anchors' in pair or 'Rear No.1 seat lower anchor cover' in pair:
        if 'Rear No.1 seat cushion' in pair:return (a if 'cushion' in a else b,b if 'cushion' in a else a,.5,'gap between cushion and backrest')
        return None
    if pair=={'Rear No.1 seat inner belt','Rear No.1 seat cushion'}:return ('Rear No.1 seat cushion '+a[-1], 'Rear No.1 seat inner belt '+a[-1], .42, 'recess for buckle') if a[-1]==b[-1] else None
    if pair <= {'Fluid coupling','Fan','Fan bracket','Fan pulley'}:return None

    if any(p.startswith(('Cylinder head gasket','Cylinder head cover gasket','Cylinder head bolt set',
             'Cylinder head cover fasteners','Oil filler housing gasket','Oil cooler O-ring',
             'Oil cooler union bolt','Oil cooler plate washer','Intake manifold gasket',
             'Exhaust manifold gasket','Exhaust pipe gasket')) for p in pair):
        # Use the modeled bolt bores and gasket lands. Boolean operations
        # on thin hardware at a seated joint erase rims and screw heads.
        return None
    if pair=={'Engine drain cock','Engine drain plug'}:return None
    if 'Water pump rotor' in pair and 'Water pump' in pair:
        # The shaft and bearing pass through the fixed casting.
        # Leave the rotating group intact.
        return ('Water pump','Water pump rotor',.12,'bore for the part') if ('Water pump','Water pump rotor') not in DONE else None
    if any(p in ('Coolant temperature sensor gasket','Water pump gasket','Water inlet housing O-ring','Water inlet housing seal packing',
              'Water bypass pipe O-ring','Rear water bypass joint gaskets',
              'Front water bypass joint gaskets') for p in pair):return None
    # Explicit, hollow hose ends seat on the neck bead. Inflating this
    # contact into a cutter erases the bead or leaves a torn hose end.
    if deep<2 and any(p.startswith(('Throttle body water hose','Oil cooler hose')) for p in pair) and any(
            p in ('Water inlet housing','Water bypass joint, front','Oil cooler pipe',
                  'Cylinder block','Throttle body','Engine oil cooler') for p in pair):return None
    if 'Power steering pressure port union' in pair and any(
            x in pair for x in ('Power steering valve spring','Power steering pressure hose',
                                'Power steering flow control valve','Power steering port O-ring')):return None
    if 'Power steering valve spring' in pair and 'Power steering flow control valve' in pair:return None
    if any(p.startswith(('Camshaft bearing cap seal washers','Camshaft oil feed pipe')) for p in pair):return None
    if 'Camshaft bearing caps' in pair and 'Oil control valve filter' in pair:return None
    # A base lies flat on its mounting surface. Inflating every seated
    # contact into a cutting tool erases the carrier and locator ribs.
    # These contacts are still measured and kept in the overlap report.
    # Preserve working faces where the back of the belt rides a roller.
    # A polygon chord impinging by a few microns is not a slot in a pulley.
    if 'Timing belt' in (a,b) and any(k.startswith(('Water pump','Timing belt idler')) for k in (a,b)) and deep<.2:return None
    if deep<.3 and any(k.startswith(('Engine room relay block','Engine room R/B',
                               'Fuse ','Fuses, engine room')) for k in (a,b)):
        return None
    if {re.sub(r' [LR]$', '', a), re.sub(r' [LR]$', '', b)} == {'Steering rack', 'Steering control valve'}: return None      # the teeth of rack and pinion mesh
    if re.search(MESH, a) and re.search(MESH, b): return None                                    # gears, splines, clutch discs and pistons that work together
    for p, q, g, w in JOINT:                                 # the first rule that fits wins, in either order of the two parts
        for x, y in ((a, b), (b, a)):
            if re.search(p, x) and re.search(q, y):
                if (x, y) in DONE and w in ('bore for the part', 'opening in the dash'): return None        # a housing never cuts the parts that sit in its bore
                if (x, y) in DONE and not re.search(SOLID, y): return (y, x, g, w) if deep < 18 else None
                return x, y, g, w
    if deep > LIMIT: return None
    r = [next(i for i, p in enumerate(RANK) if re.search(p, x)) + (.5 if ob(x).get('src') in ('traced', 'Toyota') else 0) + (.2 if len(ob(x).data.vertices) > 12000 else 0) + (50 if re.search(SOLID, x) else 0) for x in (a, b)]
    if min(r) >= 50: return None
    return (a, b, GAP, 'touching') if r[0] <= r[1] else (b, a, GAP, 'touching')
def pieces(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen: continue
        st, g = [f], []; seen.add(f.index)
        while st:
            c = st.pop(); g.append(c)
            for e in c.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        out.append(g)
    return out
def cutter(b, box, gap):
    """the loose pieces of b that reach into box: solids grown by gap, sheets given a thickness"""
    src = bmesh.new(); src.from_mesh(ob(b).data); bmesh.ops.remove_doubles(src, verts=src.verts, dist=2e-6); src.faces.index_update(); lo, hi = box; made = []
    for g in pieces(src):
        V = {v for f in g for v in f.verts}; P = np.array([v.co for v in V])
        if (P.min(0) > hi).any() or (P.max(0) < lo).any(): continue
        bm = bmesh.new(); m = {v: bm.verts.new(v.co) for v in V}
        for f in g:
            try: bm.faces.new([m[v] for v in f.verts])
            except ValueError: pass
        closed = all(len(e.link_faces) == 2 for e in bm.edges)
        if closed:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces); 
            if bm.calc_volume() < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.normal_update(); mv = [(v, v.normal*min(1.6, v.calc_shell_factor())*gap/1000) for v in bm.verts]
            for v, d in mv: v.co += d
        me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cut', me); bpy.context.scene.collection.objects.link(o)
        if not closed: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = (2*gap+.4)/1000; s.offset = 0; s.use_even_offset = True
        made.append(o)
    src.free(); return made
def area(me): a = np.empty(len(me.polygons)); me.polygons.foreach_get('area', a); return a.sum()
def bounds(me): v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); return v.min(0), v.max(0)
def split(me):
    """solids, open sheets and visible skins of a mesh as three meshes. Skins keep their points exactly as built."""
    pt = [bool(k and re.search(SKIN, k.name) and not re.search('(?i)bay', k.name)) for k in me.materials]; bm = bmesh.new(); bm.from_mesh(me); tag = bm.faces.layers.int.new('src'); bm.faces.index_update()
    for f in bm.faces: f[tag] = f.index
    w = bm.copy(); bmesh.ops.remove_doubles(w, verts=w.verts, dist=1e-6); w.faces.index_update(); tw = w.faces.layers.int['src']; kind = {}
    for g in pieces(w):
        k = 2 if sum(f.calc_area() for f in g if pt[f.material_index]) > .3*sum(f.calc_area() for f in g) else int(any(len(e.link_faces) != 2 for f in g for e in f.edges))
        for f in g: kind[f[tw]] = k
    r = []
    for i, b in ((0, w), (1, w), (2, bm)):
        c = b.copy(); t = c.faces.layers.int['src']; bmesh.ops.delete(c, geom=[f for f in c.faces if kind.get(f[t], 2) != i], context='FACES')
        if i == 0: bmesh.ops.recalc_face_normals(c, faces=c.faces)
        if i < 2:                                        # merged points: folds stay crisp
            for e in c.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6: e.smooth = False
        c.faces.layers.int.remove(c.faces.layers.int['src']); m = bpy.data.meshes.new('half'); c.to_mesh(m); c.free(); r.append(m); [m.materials.append(k) for k in me.materials]
    bm.free(); w.free(); return r
def tree(ms):
    """one search tree over a list of (mesh, matrix)"""
    V, F = [], []
    for m in ms: k = len(V); V += [v.co.copy() for v in m.vertices]; F += [[k+i for i in f.vertices] for f in m.polygons]
    return BVHTree.FromPolygons(V, F) if F else None
RAY = Vector((.4371, .2113, .8742)).normalized()
def inside(t, p):
    """how many closed shapes hold point p: faces passed on the way out minus faces passed on the way in"""
    n = 0; q = p.copy()
    for _ in range(200):
        h, nn, i, d = t.ray_cast(q, RAY)
        if h is None: break
        n += 1 if nn.dot(RAY) > 0 else -1; q = h+RAY*1e-6
    return n
def damage(a, b, C, tol=.004):
    """area in cm2 that went missing, or appeared, away from the cutters. Faces buried in the same part do not count."""
    if not len(a.polygons): return 0
    tb, tc, ta = tree([b]), tree(C), tree([a]); bad = 0
    for one, t in ((a, tb), (b, ta)):
        for f in one.polygons:
            W = [one.vertices[i].co for i in f.vertices]; P = [(W[i-1]+W[i])/2 for i in range(len(W))]; s = f.area/len(P)*1e4      # edges: the middle of a warped face is not on its surface
            for q in P:
                q = q.copy(); h = t.find_nearest(q)[3] if t else 9
                if h is None or h <= tol: continue
                if one is b:                             # a new surface can only be inside the part that was cut
                    if inside(ta, q) > 0: continue
                else:
                    c = tc.find_nearest(q)[3]
                    if (c is not None and c <= tol) or inside(tc, q) > 0 or inside(ta, q+f.normal*3e-4) > 0: continue
                bad += s
    return bad
def loose(me):
    bm = bmesh.new(); bm.from_mesh(me)
    # Do not replicate leftover Boolean edges and vertices into every
    # disconnected sheet. Only the referenced geometry defines a piece.
    strip_unreferenced(bm)
    t = bm.faces.layers.int.new('pc'); bm.faces.index_update(); n = 0
    for n, g in enumerate(pieces(bm), 1):
        for f in g: f[t] = n
    r = []
    for i in range(1, n+1):
        c = bm.copy(); k = c.faces.layers.int['pc']; bmesh.ops.delete(c, geom=[f for f in c.faces if f[k] != i], context='FACES'); c.faces.layers.int.remove(c.faces.layers.int['pc']); strip_unreferenced(c); m = bpy.data.meshes.new('pc'); c.to_mesh(m); c.free(); [m.materials.append(x) for x in me.materials]; r.append(m)
    bm.free(); return r
def each(me, C, solver, sheet):
    """cut every loose piece on its own; a piece that a cut would spoil stays whole"""
    bx = [bounds(c.data) for c in C]; bm = bmesh.new(); left = 0; mt = list(me.materials)
    for q in loose(me):
        lo, hi = bounds(q); D = [c for c, (l, h) in zip(C, bx) if (l < hi+.002).all() and (h > lo-.002).all()]; n = q
        if D:
            E = shapes(D)
            for sv in (solver, 'FLOAT'):
                try: n = boolean(q, D, sv, sheet)
                except Exception: continue
                if within(q,n) and damage(q, n, E) < max(.6, .01*area(q)*1e4): break
            else: n = q; left += 1
        ix = [next((i for i, k in enumerate(mt) if k == m), 0) for m in n.materials]; k = len(bm.faces); bm.from_mesh(n); bm.faces.ensure_lookup_table()
        for f in bm.faces[k:]: f.material_index = ix[f.material_index] if f.material_index < len(ix) else 0
        # Vertices and material indices are now copied. Large sheet fits
        # can try hundreds of disconnected pieces in one worker.
        if n != q: bpy.data.meshes.remove(n)
        bpy.data.meshes.remove(q)
        if D:
            for surf in E: bpy.data.meshes.remove(surf)
    out = bpy.data.meshes.new('each'); bm.to_mesh(out); bm.free(); [out.materials.append(m) for m in mt]; return out, left
def shapes(C): dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return [bpy.data.meshes.new_from_object(c.evaluated_get(dg)) for c in C]
def boolean(me, C, solver, sheet):
    if not len(me.polygons): return me
    o = bpy.data.objects.new('w', me); bpy.context.scene.collection.objects.link(o)
    for c in C: m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = solver; m.object = c; m.material_mode = 'TRANSFER' if solver == 'EXACT' else m.material_mode
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); bpy.data.objects.remove(o)
    tag = [i for i, k in enumerate(new.materials) if k and k.name.startswith('CUTFACE')]
    if tag:                                              # faces made by the cutter: removed from sheets, given the main material on solids
        bm = bmesh.new(); bm.from_mesh(new); F = [f for f in bm.faces if f.material_index in tag]
        if sheet: bmesh.ops.delete(bm, geom=F, context='FACES')
        else:
            n = np.bincount([f.material_index for f in bm.faces if f.material_index not in tag] or [0]); k = int(n.argmax())
            for f in F: f.material_index = k; f.smooth = False
        bm.to_mesh(new); bm.free()
    return new
def within(a,b):
    # A subtractive operation cannot enlarge its input. FLOAT may
    # generate shards outside the workpiece when a thin sheet grazes
    # a bore. Retry other solvers and retain the original if needed.
    if not len(a.polygons) or not len(b.polygons):return True
    lo,hi=bounds(a)
    low,high=bounds(b)
    return bool((low>=lo-.00016).all() and (high<=hi+.00016).all())

def kept(a, b):
    """no material may all but vanish: thin ribs and letters are too small for the damage test"""
    def T(me):
        d = {}
        for f in me.polygons: k = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ''; d[k] = d.get(k, 0)+f.area
        return d
    x, y = T(a), T(b); return all(y.get(k, 0) > .35*v for k, v in x.items())
def mark(g):
    """what tells one loose piece from another: its area and its middle, to about 0.1 mm"""
    s = sum(f.calc_area() for f in g); V = {v for f in g for v in f.verts}; c = sum((v.co for v in V), Vector())/len(V); return (round(s*1e6, -1), *(round(x, 4) for x in c))
def near(k, S):
    # Unmodified grille holes and lettering have identical centres and
    # areas. Hash those before doing the approximate sliver test.
    return k in S or any(abs(k[0]-q[0]) <= 20+.02*q[0] and all(abs(x-y) < 4e-4 for x, y in zip(k[1:], q[1:])) for q in S)
def marks(me): bm = bmesh.new(); bm.from_mesh(me); bm.faces.index_update(); r = [mark(g) for g in pieces(bm)]; bm.free(); return r
def surface_tools(halves, tools, surfaces):
    """Keep only cutting pieces that actually touch a service surface.

    A shared bounding box can contain hundreds of remote fasteners or
    sections of wire. Building a long sequential stack of exact Boolean
    modifiers for all of them is both expensive and unstable. Check the
    evaluated, expanded cutter (including its sheet thickness) against
    actual faces. A buried, disjoint cutter cannot form an opening.
    """
    if len(tools)<4:return list(zip(tools,surfaces))
    h=tree(halves[:2])
    keep=[]
    if h:
        for c,m in zip(tools,surfaces):
            t=tree([m])
            if t and t.overlap(h):keep.append((c,m))
    return keep

def valve_bore(b,gap):
    """Stepped seats on the inner face of each VVT head.

    Bore the smooth envelope that receives the valve or pickup. A mold of
    every land and oil slot would leave material in the oil passages.
    Interleaved tiny faces on the ring and spool can also exhaust the
    exact Boolean solver. Seat dimensions follow our illustrative parts.
    """
    from lc_vvti import OCV, VTS, DV, CI
    from lc_lib import to_b
    s=1 if b.endswith(' L') else -1
    if b.startswith('VVT sensor'):
        p=VTS[s]
        profile=[(-(abs(-96-CI)-22.6)-1,6.65),(-.24,6.65),(-.24,10.8),(9,10.8)]
    else:
        p=OCV[s]
        profile=[(-35,7.55),(-6.5,7.55),(-5.7,8.56),(-.60,8.56),(-.60,11.95),(6,11.95)]
    d=DV[s]
    u=np.array([1.,0,0])
    v=np.cross(d,u)
    ring=np.array([u*np.cos(th)+v*np.sin(th) for th in np.arange(32)*np.pi/16])
    vs=to_b(np.concatenate([p+h*d+(r+gap)*ring for h,r in profile]))
    # Right-handed in model coordinates. to_b reverses handedness.
    n=len(ring)
    fs=[tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))]
    for start in range(0,len(vs)-n,n):
        for i in range(n):
            j=start+(i+1)%n
            k=start+i
            fs.append((k,k+n,j+n,j))
    m=bpy.data.meshes.new('seat')
    m.from_pydata(vs.tolist(),[],fs)
    m.update()
    o=bpy.data.objects.new('seat',m)
    bpy.context.scene.collection.objects.link(o)
    return [o]

def cut(a, jobs):
    """cut every partner out of part a, then drop the slivers that were on the far side"""
    A = ob(a); log = []; lo, hi = bounds(A.data); mats = list(A.data.materials); T = bpy.data.materials.get('CUTFACE') or bpy.data.materials.new('CUTFACE'); halves = split(A.data); whole = {q for h in halves for q in marks(h)}
    for b, gap, why in jobs:
        bore=a.startswith("Cylinder head ") and b.startswith(("Camshaft timing oil control valve ","VVT sensor "))
        C = valve_bore(b,gap) if bore else cutter(b, (lo-.002, hi+.002), gap); [c.data.materials.append(T) for c in C]; a0 = sum(area(h) for h in halves if len(h.polygons)); ok = False; r = 0; d = []
        all_tools=C
        all_surfaces=shapes(C)
        active=surface_tools(halves,all_tools,all_surfaces)
        if not active:
            for c in all_tools:
                q=c.data
                bpy.data.objects.remove(c)
                bpy.data.meshes.remove(q)
            for m in all_surfaces:bpy.data.meshes.remove(m)
            log.append([a,b,'NOT CUT',1.0,'no crossing at offset'])
            continue
        C,E=map(list,zip(*active))
        lim = lambda h: max(1.0, .002*area(h)*1e4)
        left = 0
        for solver in ('EXACT', 'FLOAT', 'PIECES'):
            try:
                if solver == 'PIECES':
                    q = [each(h, C, 'EXACT', i == 1) if i < 2 and len(h.polygons) else (h, 0) for i, h in enumerate(halves)]; H = [x[0] for x in q]; left = sum(x[1] for x in q)
                else:
                    H = [boolean(h, C, solver, i == 1) if i < 2 else h for i, h in enumerate(halves)]
            except Exception as e: print('Error', a, b, e); continue
            G = [h for h in H if len(h.polygons)]
            if not G: continue
            if any(not within(before,after) for before,after in zip(halves,H) if before!=after):
                ok=False
                continue
            r = sum(area(h) for h in G)/a0; dm = [damage(halves[i], H[i], E) for i in (0, 1)]; ok = r > .25 and (solver == 'PIECES' or all(x < lim(halves[i]) and kept(halves[i], H[i]) for i, x in enumerate(dm))); d = [round(x, 1) for x in dm]
            if ok and a.startswith(('Air duct (','Oil control valve filter',
                    'Front differential filler plug','Power steering flow control valve',
                    'Solenoid lock plate,','Thermostat gasket','Fuel delivery pipe and injectors',
                    'EVAP hose,','Steering main shaft','Steering rack end',
                    'Power steering pressure port union','Power steering valve spring',
                    'Camshaft position sensor','Oil pressure sender')):
                # A small clearance cannot justify deleting a limb, a thin
                # seal, a section of rail or a complete duct. Report contact
                # in the fit log instead of silently losing the component.
                ok = .90 < r < 1.38
                if ok:
                    for old,new in zip(halves,H):
                        if not len(old.polygons):continue
                        if not len(new.polygons):ok=False;break
                        lo0,hi0=bounds(old);lo1,hi1=bounds(new)
                        if max(np.max(lo1-lo0),np.max(hi0-hi1))>.006:
                            ok=False;break
            if ok: break
        if ok and solver != 'EXACT': print('BY', solver, a, '|', b, 'damage', d, 'pieces left whole', left)
        for c in all_tools: q = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(q)
        for m in all_surfaces:bpy.data.meshes.remove(m)
        if ok: halves = H; log.append([a, b, why, round(r, 3), left])
        else: log.append([a, b, 'NOT CUT', round(r, 3), d])
    if any(l[2] != 'NOT CUT' for l in log):
        bm = bmesh.new()
        for h in halves:                                 # material slots back to those of the part
            ix = [next((i for i, k in enumerate(mats) if k == m), 0) for m in h.materials]; n = len(bm.faces); bm.from_mesh(h); bm.faces.ensure_lookup_table()
            for f in bm.faces[n:]: f.material_index = ix[f.material_index] if f.material_index < len(ix) else 0
        bm.faces.index_update(); G = pieces(bm); ar = [sum(f.calc_area() for f in g) for g in G]; tot = sum(ar); kill = [f for g, s in zip(G, ar) if s < .012*tot and s < 1.2e-3 and any(e.is_boundary for f in g for e in f.edges) and not near(mark(g), whole) for f in g]
        if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
        strip_unreferenced(bm)
        me = bpy.data.meshes.new('fit'); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; me.validate(); A.data = me
    return log
if __name__ == '__main__':
    av = sys.argv[sys.argv.index('--')+1:]
    if av[0] == 'join':
        import os; n = 0; logs = []
        for f in av[1:]:
            with bpy.data.libraries.load(f+'.blend') as (s, d): d.meshes = [m for m in s.meshes if m.startswith('FIT ')]
            for m in d.meshes:
                o = ob(m.name[4:].split('|')[0]); own = {x.name: x for x in bpy.data.materials}
                for i, k in enumerate(m.materials):
                    if k and re.sub(r'\.\d{3}$', '', k.name) in own: m.materials[i] = own[re.sub(r'\.\d{3}$', '', k.name)]
                o.data = m; m.name = o.name; n += 1
            logs += json.load(open(f+'.json'))
        bpy.data.orphans_purge(do_recursive=True); H = os.path.dirname(os.path.abspath(__file__)); json.dump(logs, open(H+'/../out/joints.json', 'w')); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(H+'/../out/work.blend')); print('FIT parts changed', n, 'joints', sum(l[2] != 'NOT CUT' for l in logs), 'not cut', [l[:2] for l in logs if l[2] == 'NOT CUT'])
    else:
        from tools.fit_memory import guard
        worker_memory_limit=guard()
        # Only the second pass has a file stem of work0 ... work7.
        # An ancestor directory may also be named work.
        from pathlib import Path
        if re.fullmatch(r'work\d+', Path(av[3]).name): DONE |= {(l[0], l[1]) for l in json.load(open(Path(av[3]).with_name('raw_joints.json'))) if l[2] != 'NOT CUT'}
        t0 = time.time(); K, N = int(av[1]), int(av[2]); J = {}
        for deep, a, b, *_ in json.load(open(av[0])):
            c = choose(a, b, deep)
            if c: J.setdefault(c[0], []).append((c[1], c[2], c[3]))
        cost = lambda a: sum(len(ob(a).data.vertices)+len(ob(b).data.vertices) for b, _, _ in J[a]); load = [0]*N; mine = []
        for a in sorted(J, key=cost, reverse=True):
            i = load.index(min(load)); load[i] += cost(a)
            if i == K: mine.append(a)
        out = []
        raw = {b: ob(b).data for a in mine for b, _, _ in J[a]}; done = {}
        for a in mine:                                       # every cut uses the shapes as built, so the order does not matter
            print("FIT start", a, len(J[a]), flush=True)
            original_meshes = set(bpy.data.meshes)
            t = time.time(); out += cut(a, J[a]); done[a] = ob(a).data
            # Discard only unreferenced trial meshes from this one cut.
            # The raw tool set and finished parts may still be reused.
            for tmp in set(bpy.data.meshes) - original_meshes:
                if not tmp.users and tmp != done[a]: bpy.data.meshes.remove(tmp)
            if a in raw: ob(a).data = raw[a]
            if time.time()-t > 5: print('SLOW', a, round(time.time()-t, 1), len(J[a]))
        S = set()
        for a, me in done.items(): me.name = 'FIT '+a+'|'; me.use_fake_user = True; S.add(me)
        bpy.data.libraries.write(av[3]+'.blend', S, fake_user=True); json.dump(out, open(av[3]+'.json', 'w')); print('SHARE', K, 'parts', len(mine), 'cuts', len(out), 'time', round(time.time()-t0))
