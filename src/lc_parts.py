"""Give every outer body object a part name, put torques and moving groups on all parts, add hinge data and measured points."""
import re, json, math, bpy
import lc_lib, lc_points as M
from lc_torque import T
# (object name pattern, part name, assembly, source, +- mm, way off (x back, y left, z up))
R = [(r'^(Front|Rear) door (skin|frame)', '{0} door panel', '{0} door', 'traced', 12, (0,1,0)), (r'^(Front|Rear) door glass', '{0} door glass', '{0} door', 'traced', 12, (0,1,0)), (r'^Rear quarter light', 'Rear door quarter window', 'Rear door', 'traced', 12, (0,1,0)),
 (r'^Mirror (sail|arm|housing|glass)', 'Outer rear view mirror', 'Front door', 'estimated', 25, (0,1,0)), (r'^(Front|Rear) (door handle|handle bezel|handle recess)', None, None, 'traced', 15, (0,1,0)), (r'^Belt moulding (front|rear)', '{0} door belt moulding', '{0} door', 'traced', 15, (0,1,0)), (r'^(Front|Rear) door moulding', '{0} door outside moulding', '{0} door', 'traced', 15, (0,1,0)),
 (r'^Fender moulding', 'Front fender outside moulding', 'Trim', 'traced', 15, (0,1,0)), (r'^Quarter moulding', 'Quarter outside moulding', 'Trim', 'traced', 15, (0,1,0)), (r'^Pillar vent', 'Quarter vent louver', 'Trim', 'traced', 15, (0,1,0)), (r'^(Front|Rear) mud flap', '{0} mud guard', 'Trim', 'traced', 20, (0,1,0)), (r'^(Side step|Step rib)', 'Side step', 'Trim', 'traced', 25, (0,1,0)),
 (r'^Tailgate garnish|^LAND CRUISER', 'Back door outside garnish', 'Hatch', 'traced', 20, (1,0,0)), (r'^Tailgate emblem', 'Back door emblem', 'Hatch', 'estimated', 20, (1,0,0)), (r'^(Plate recess|Rear plate)', 'Rear license plate and holder', 'Tail gate', 'estimated', 20, (1,0,0)), (r'^Rear wiper', 'Rear wiper', 'Hatch', 'estimated', 25, (1,0,0)),
 (r'^Roof (cross|rub)', 'Roof rack cross bars', 'Roof rack', 'estimated', 40, (0,0,1)), (r'^Roof rail', 'Roof rack side rail', 'Roof rack', 'estimated', 25, (0,0,1)), (r'^Cowl$', 'Cowl top ventilator louver', 'Front body', 'estimated', 25, (0,0,1)), (r'^(Driver|Passenger) wiper', 'Front wiper, {0}', 'Wipers', 'estimated', 25, (0,0,1)), (r'^Washer nozzle', 'Washer nozzles', 'Washer', 'estimated', 25, (0,0,1)),
 (r'^Back door glass', 'Hatch glass', 'Hatch', 'traced', 12, (1,0,0)), (r'^Back door$', 'Hatch panel', 'Hatch', 'traced', 12, (0,0,1)), (r'^Tail gate$', 'Tail gate panel', 'Tail gate', 'traced', 12, (1,0,0)), (r'^Windshield', 'Windshield', 'Glass', 'traced', 15, (-.4,0,1)), (r'^Moonroof', 'Sliding roof glass', 'Glass', 'estimated', 25, (0,0,1)), (r'^Quarter (glass|window)', 'Quarter window', 'Glass', 'traced', 12, (0,1,0)),
 (r'^Seam liner', 'Inner side panel', 'Body shell', 'estimated', 25, (0,1,0)), (r'^Body side', 'Side body outer panel', 'Body shell', 'traced', 10, (0,1,0)), (r'^Rocker', 'Rocker outer panel', 'Body shell', 'traced', 12, (0,1,0)), (r'^Front fender', 'Front fender', 'Front body', 'traced', 12, (0,1,0)), (r'^Fuel door', 'Fuel filler door', 'Body shell', 'traced', 12, (0,1,0)), (r'^Hood$', 'Hood panel', 'Hood', 'traced', 15, (0,0,1)), (r'^Lamp filler', 'Headlight filler', 'Front body', 'traced', 15, (-1,0,0)), (r'^Roof$', 'Roof panel', 'Body shell', 'traced', 15, (0,0,1)),
 (r'^(Grille|Emblem base)', 'Radiator grille', 'Front body', 'traced', 15, (-1,0,0)), (r'^(Front bumper|Intake)', 'Front bumper cover', 'Front body', 'traced', 30, (-1,0,0)), (r'^Front plate', 'Front license plate and holder', 'Front body', 'estimated', 20, (-1,0,0)), (r'^Fog lamp', 'Fog light', 'Front body', 'traced', 25, (-1,0,0)), (r'^(Rear bumper|Rear step pad|Step pad)', 'Rear bumper cover', 'Rear body', 'traced', 30, (1,0,0)), (r'^Rear reflector', 'Rear reflex reflector', 'Rear body', 'traced', 25, (1,0,0)),
 (r'^Turn signal rear|^Tail lamp (body|LEDs) outer|^Reverse lamp outer', 'Rear combination light, body', 'Lights', 'traced', 20, (1,0,0)), (r'^Tail lamp (body|LEDs) inner|^Reverse lamp inner', 'Rear combination light, tail gate', 'Tail gate', 'traced', 20, (1,0,0)), (r'^High-mounted', 'High mounted stop light', 'Hatch', 'traced', 20, (1,0,0)), (r'^(Headlamp|High beam|Low beam|Turn signal)', 'Headlight assembly', 'Lights', 'traced', 20, (-1,0,0)),
 (r'^(Front|Rear) lug nut', '{0} hub nuts', 'Wheels', 'traced', 10, (0,1,0)), (r'^(Front|Rear) (centre cap|cap mark)', '{0} wheel center cap', 'Wheels', 'traced', 15, (0,1,0)), (r'^(Front|Rear) (tyre|rim|wheel)', '{0} wheel and tire', 'Wheels', 'published', 10, (0,1,0))]
# what else is in the way of common jobs: my own suggested order, not a Toyota procedure
FIRST = {'Front wheel and tire': 'Front wheel center cap; Front hub nuts', 'Rear wheel and tire': 'Rear wheel center cap; Rear hub nuts', 'Front brake caliper': 'Front wheel and tire; Front brake flexible hose', 'Rear brake caliper': 'Rear wheel and tire', 'Rear brake disc': 'Rear brake caliper; Rear caliper torque plate',
    'Front axle hub': 'Front brake caliper; Front drive flange; Front hub outer bearing', 'Front drive flange': 'Front wheel center cap', 'Front brake disc': 'Front axle hub', 'Steering knuckle': 'Front brake dust cover; Front speed sensor', 'Front drive shaft': 'Steering knuckle', 'Rear axle hub': 'Rear brake disc', 'Front shock absorber': 'Front wheel and tire', 'Front upper suspension arm': 'Front wheel and tire', 'Front lower suspension arm': 'Front shock absorber; Torsion bar spring',
    'Tie rod end': 'Front wheel and tire', 'Rear coil spring': 'Rear wheel and tire; Rear shock absorber', 'Front bumper cover': 'Radiator grille', 'Front bumper reinforcement': 'Front bumper cover; Front bumper energy absorber', 'Front bumper energy absorber': 'Front bumper cover', 'Fog light': 'Front bumper cover', 'Rear bumper reinforcement': 'Rear bumper cover', 'Headlight assembly': 'Radiator grille', 'A/C condenser': 'Radiator grille',
    'Timing belt cover No.3': 'V-bank cover', 'Timing belt tensioner': 'Timing belt cover No.1', 'Oil filter': 'Oil filter service cover', 'Oil pan drain plug': 'Engine under cover No.3', 'Steering gear': 'Steering wheel; Oil filter bracket; Steering intermediate shaft; Power steering pressure hose; Power steering return hose; Power steering tube clamp; Tie rod end; Steering gear bolts', 'Front differential': 'Front drive shaft; Front propeller shaft; Front suspension crossmember', 'Brake master cylinder and booster': 'Brake fluid reservoir', 'Battery': 'Negative battery cable; Positive terminal cover; Positive battery cable; Battery hold-down clamp'}
FIRST.update({'Power steering pressure hose': 'Power steering tube clamp',
    'Power steering return hose': 'Power steering tube clamp'})
FIRST.update({'Torsion bar spring': 'Torsion bar adjusting bolt; Torsion bar anchor swivel; Torsion bar adjusting seat',
    'Torsion bar anchor arm': 'Torsion bar spring',
    'Torsion bar adjusting bolt': 'Front wheel and tire; Engine under cover No.2',
    'Torsion bar adjusting seat': 'Torsion bar adjusting bolt',
    'Torsion bar anchor swivel': 'Torsion bar adjusting bolt',
    'Torsion bar torque arm nuts': 'Torsion bar spring',
    'Torsion bar torque arm bolt': 'Torsion bar torque arm nuts',
    'Torsion bar torque arm': 'Torsion bar spring; Torsion bar torque arm nuts; Torsion bar torque arm bolt',
    'Torsion bar anchor bracket bolt': 'Torsion bar spring',
    'Torsion bar anchor bracket': 'Torsion bar anchor bracket bolt',
    'Torsion bar anchor bushing': 'Torsion bar anchor bracket',
    'Front lower arm bushing No.1': 'Front lower suspension arm',
    'Front lower arm bushing No.2': 'Front lower suspension arm',
    'Lower arm pivot bolt, front': 'Torsion bar spring',
    'Lower arm pivot bolt, rear': 'Torsion bar spring',
    'Front brake bleeder plug': 'Front brake bleeder cap',
    'Rear brake bleeder plug': 'Rear brake bleeder cap', 'Front lower suspension arm': 'Front shock absorber; Torsion bar spring; Torsion bar torque arm; Front stabilizer link; Steering knuckle', 'Steering knuckle arm': 'Tie rod end', 'Front stabilizer bar': 'Front stabilizer link; Front stabilizer bar bracket',
    'Rear coil spring': 'Rear wheel and tire; Rear shock absorber; Rear stabilizer link; Rear lateral control rod', 'Rear stabilizer bar': 'Rear stabilizer link; Rear stabilizer bar bracket', 'Rear spring insulator': 'Rear coil spring', 'Rear follow spring': 'Rear coil spring'})
FIRST.update({'AHC globe, front': 'AHC damping actuator, front', 'AHC globe, rear': 'AHC damping actuator, rear', 'AHC damping actuator, front': 'AHC actuator cover, front; AHC line, front; AHC pressure hose, front', 'AHC damping actuator, rear': 'AHC actuator cover, rear; AHC line, rear; AHC pressure hose, rear',
    'AHC control valve cover': 'AHC control valve assembly', 'AHC control valve gasket': 'AHC control valve cover',
    'AHC height control accumulator': 'AHC damping actuator, front L; AHC line, attenuator to accumulator; AHC line, accumulator to control valve', 'AHC control valve assembly': 'AHC line, accumulator to control valve; AHC line, front L; AHC line, front R; AHC line, rear L; AHC line, rear R',
    'AHC pump and motor': 'AHC line, pump to attenuator', 'AHC fluid reservoir': 'AHC pump and motor', 'AHC pump attenuator': 'AHC line, pump to attenuator; AHC line, attenuator to accumulator'})
FIRST.update({f'{e} door {n}': f'{e} door trim board' for e in ('Front', 'Rear') for n in ('speaker', 'glass', 'lock', 'outside handle', 'window regulator')})
FIRST.update({'Front door lock cylinder':'Front door outside handle',
              'Front door unlock switch':'Front door lock cylinder',
              'Outer rear view mirror':'Front door trim board; Front door tweeter',
              'Front door tweeter':'Front door frame bracket garnish, lower; Front door trim board'})
for _end in ('Front','Rear'):
    _door=_end+' door '
    FIRST[_door+'inside handle bezel']=_door+'bezel cap'
    FIRST[_door+'inside handle']=_door+'trim board'
    FIRST[_door+'trim board']=(_door+'power window switch; '+_door+'courtesy lamp; '+_door+'inside handle bezel'
            +('; Front door frame bracket garnish, lower; Front door trim screw caps' if _end=='Front' else ''))
def assign():
    left = []
    # Temporary clearance tools are removed by fuse(). Do not report
    # these as untagged service parts, including named seat cutouts.
    cutters=set(lc_lib.TOOLS)
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'pid' in o: continue
        n = re.sub(r'\.\d+$', '', o.name)
        if o in cutters: continue
        for pat, name, asm, src, tol, out in R:
            m = re.search(pat, n)
            if not m: continue
            q = m.group(1).capitalize() if m.groups() and m.group(1) else 'Front'
            if name is None: name, asm = q+' door outside handle', q+' door'
            nm, a = name.format(q if not name.startswith('Front wiper') else q.lower()), asm.format(q); s = re.search(r' ([LR])(?: ?\d)?$', n)
            sd = (s.group(1) if s.group(1).strip() else s.group(2)) if s else ''
            if a == 'Hatch' or nm in ('Front bumper cover',): sd = sd if 'light' in nm else ''
            pid = nm+(' '+sd if sd else ''); o['pid'] = pid; x, y, z = out
            lc_lib.REG.setdefault(pid, dict(asm=a, src=src, tol=tol, fix='', tq='', out=(x, -y if sd == 'R' else y, z), move=None)); break
        else: left.append(o.name)
    return left
for side in ('front','rear'):
    FIRST['AHC hose O-ring, '+side]='AHC pressure hose, '+side
    FIRST['AHC hose backup ring, '+side]='AHC pressure hose, '+side
    FIRST[side.title()+' shock top nut']='AHC pressure hose, '+side
    FIRST[side.title()+' shock upper cushion']=side.title()+' shock top nut'
    FIRST[side.title()+' shock lower cushion']=side.title()+' shock absorber'
    FIRST['AHC globe backup ring, '+side]='AHC globe O-ring, '+side
    FIRST['AHC globe O-ring, '+side]='AHC globe, '+side

def lower():
    """the frame and what hangs on it were traced at the base line height; lower them by M.drop (see there). Parts that also touch the engine
    or the engine bay follow only at the end that the frame carries"""
    import numpy as np; step = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); k = 0
    for o in bpy.data.objects:
        if o.type != 'MESH' or 'pid' not in o or o.get('low'): continue
        n = o['pid']; a = lc_lib.REG.get(n, {}).get('asm', ''); f = None
        if n.startswith('Torsion bar anchor bracket'): continue
        if a == 'Frame' or a == 'Underbody' or n in ('Fuel tank', 'Spare tire', 'Spare tire pressure valve and transmitter') or n.startswith('Tow hitch') or re.match(r'AHC (damping|globe|hose|bleeder|actuator|height control acc|control valve|pump attenuator|line|pressure hose)', n): f = lambda x, z: 1.
        if a=='Exhaust' and not n.startswith(('Exhaust manifold','Air injection rail')):
            from lc_exhaust_path import delta
            # Shared smooth transition to the installed frame datum.
            f=lambda x,z:delta(x)/M.drop(x)
        if n == 'AHC line, pump to attenuator': f = lambda x, z: 1-step((z-745)/230)
        if f is None: continue
        c = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); x, z = c[:, 1]*1000, c[:, 2]*1000; c[:, 2] -= M.drop(x)*f(x, z)/1000; o.data.vertices.foreach_set('co', c.ravel()); o.data.update(); o['low'] = 1; k += 1
    print('lowered with the frame:', k)
    import lc_powertrain
    lc_powertrain.install()
    import lc_dash_scan
    lc_dash_scan.install()
FIRST['AHC pressure hose, front']='Front wheelhouse shield, aft'
FIRST.update({'Steering wheel pad (airbag)': 'Negative battery cable',
    'Steering wheel pad screw': 'Negative battery cable',
    'Spiral cable': 'Steering wheel',
    'Spiral cable wheel leads': 'Steering wheel pad (airbag)',
    'Steering intermediate shaft': 'Steering wheel',
    'Steering shaft lower joint': 'Steering wheel',
    'Steering upper intermediate shaft': 'Steering sliding yoke; Steering column',
    'Steering lower joint cross': 'Steering intermediate shaft',
    'Steering upper joint cross': 'Steering upper intermediate shaft',
    'Steering column': 'Steering intermediate shaft; Steering column hole cover'})
FIRST.update({'Steering rack end': 'Tie rod end; Steering rack boot', 'Steering rack boot': 'Tie rod end', 'Steering rack': 'Steering rack end; Steering rack guide; Steering control valve housing', 'Steering control valve': 'Steering control valve housing', 'Steering control valve housing': 'Steering intermediate shaft; Steering turn pressure tubes', 'Power steering pump': 'Drive belt; Power steering suction hose; Power steering pressure hose; Power steering idle-up hoses', 'Steering sliding yoke': 'Steering intermediate shaft', 'Steering main shaft': 'Steering wheel; Steering column; Steering upper intermediate shaft'})
FIRST.update({'Alternator': 'Drive belt; Fan; Fan shroud; Fluid coupling; Fan pulley; Power steering pump'})  # RM0010U 2UZ-FE CH
PIV = {}
def pivots():
    from lc_bay import HPIV
    import lc_checks as jc
    A,D=M.TAIL['A'],M.TAIL['D']
    for name in ('Front','Rear'):
        x,y,z=jc.data(name)[0]
        for side,s in (('L',1),('R',-1)):
            PIV[name+' door '+side]=dict(p=(x,s*y,z),axis=(0,0,1),sign=s,max=66)
    import lc_glove
    import lc_console_audio as caudio
    import lc_roofslider as moon
    PIV['Roof shade']=dict(p=moon.PIVOT,axis=(0,1,0),sign=1,max=moon.SWEEP)
    for name in ('Console lid','Lower box','Tray cups'):
        PIV[name]=dict(p=caudio.PIVOT,axis=(0,1,0),sign=1,max=caudio.ANGLE)
    import lc_small_trim as lower06
    import lc_quarter_trim as qtr
    PIV['Third-row cup']=dict(p=(qtr.CX,qtr.CY,qtr.CZ),axis=(1,0,0),sign=1,max=90)
    PIV['Third-row ring']=dict(p=(qtr.CX,qtr.CY+12,qtr.RZ),axis=(1,0,0),sign=-1,max=90,drop=qtr.SLIDE)
    PIV['Ashtray']=dict(p=(0,0,0),axis=(0,0,1),sign=1,max=0,
                       slide=(lower06.PULL,0,round(lower06.PULL*lower06.SLOPE,3)))
    PIV['Rear cups']=dict(p=(0,0,0),axis=(0,0,1),sign=1,max=0,
                          slide=(caudio.STROKE,0,0))
    PIV[lc_glove.M] = dict(p=lc_glove.PIVOT,axis=(0,1,0),sign=1,max=lc_glove.ANGLE)
    PIV['Hood'] = dict(p=HPIV, axis=(0,1,0), sign=1, max=48); PIV['Hatch'] = dict(p=(A[0]+14, 0, A[2]+2), axis=(0,1,0), sign=-1, max=78); PIV['Tail gate'] = dict(p=(D[0]-28, 0, D[2]), axis=(0,1,0), sign=1, max=88)
FIXED = r'hinge|striker|scuff|opening|Hood support|Hatch support|stay$|Tail gate stay|Hood lock|scuff plate'
def group(pid, asm):
    if pid=='Glove compartment door' or pid.startswith('Glove compartment lock '):return 'Glove box'
    if pid=='Sliding roof sunshade':return 'Roof shade'
    if pid in ('Console box lid','Console box lock'):return 'Console lid'
    if pid=='Console upper tray':return 'Lower box'
    if pid=='Console folding cup holder':return 'Tray cups'
    if pid=='Rear console cup holder':return 'Rear cups'
    if pid=='Folding cup holder tray':return 'Third-row cup'
    if pid=='Folding cup holder ring':return 'Third-row ring'
    if pid=='Front ash receptacle box':return 'Ashtray'
    # The lock in the hatch closes onto a striker fixed to the lower leaf.
    # Side jamb strikers are fixed to the body.
    if ' door hinge leaf, ' in pid:return asm+' '+pid[-1]
    if ' door check bracket ' in pid or ' door check cover ' in pid:return ''
    if ' door courtesy switch ' in pid:return ''
    if pid.startswith('Hood hinge leaf'):return 'Hood'
    if pid in ('Washer nozzles','Windshield washer hose, hood'):return 'Hood'
    if pid in ('Rear washer nozzle','Rear washer hose, hatch'):return 'Hatch'
    if pid=='Upper back door striker':return 'Tail gate'
    if re.search(FIXED, re.sub(r' [LR]$', '', pid)): return ''
    if pid in ('Connector BH1','Connector BH2','Back door upper wire','Pillar No.1 wire, hatch section'): return 'Hatch'
    if pid=='Back door lower wire':return 'Tail gate'
    if asm in ('Hood', 'Hatch', 'Tail gate'): return asm
    s = pid[-1] if pid[-2:] in (' L', ' R') else ''
    for k in ('Front door', 'Rear door'):
        if s and (asm == k or pid.startswith(k)): return f'{k} {s}'
    return ''
for _ax in ('Front','Rear'):
    FIRST[_ax+' shock lower bolt']=_ax+' wheel and tire'+('; Front shock lower nut' if _ax=='Front' else '')
    FIRST[_ax+' shock lower bush']=_ax+' shock absorber'
    FIRST[_ax+' shock absorber']=_ax+' wheel and tire; '+_ax+' shock upper cushion; '+_ax+' shock lower bolt'
FIRST['Front shock lower nut']='Front wheel and tire'
FIRST['Fuel return pipe clamp']='V-bank cover'
FIRST['Fuel return pipe']='Fuel return pipe clamp'
FIRST['Fuel return hose, to the frame']='Fuel return and EVAP hose clips'
FIRST['EVAP line, canister to purge valve']='V-bank cover; Fuel return and EVAP hose clips'

def stamp():
    """copy the part data onto the fused objects; report what is missing"""
    names = {o['pid'] for o in bpy.data.objects if 'pid' in o}; base = {re.sub(r' [LR]$', '', n) for n in names}; miss, unres, used = [], set(), set()
    for o in bpy.data.objects:
        if 'pid' not in o: continue
        pid = o['pid']; r = lc_lib.REG.get(pid)
        if r is None: miss.append(pid); continue
        b = re.sub(r' [LR]$', '', pid); t = T.get(pid) or T.get(b); fix, tq, pg = t if t else ('', '', '')
        # Booleans at both port bores triangulate the large flat pan
        # faces. Do not interpolate the wall normals across that plane.
        if b=='Front console panel':
            # Keep the brushed surface around the shift gate planar all
            # the way to the heater switch openings.
            for face in o.data.polygons:
                if abs(face.normal.z)>.997:face.use_smooth=False
        elif b == 'Glove compartment door':
            # Keep normals on the near-planar pad out of the lock recess.
            for face in o.data.polygons:
                if face.normal.y>.965:face.use_smooth=False
        elif b == 'Transmission oil pan':
            for face in o.data.polygons:
                if abs(face.normal.z)>.99925:face.use_smooth=False
        elif b in ('Cylinder head','Cylinder head cover','Cylinder head gasket'):
            for face in o.data.polygons:
                a,_,c=face.normal
                if (abs(a)+abs(c))>.9999*1.41421356237:face.use_smooth=False
        if t: used.add(pid if pid in T else b)
        o['part'] = b; o['side'] = {'L': 'left', 'R': 'right'}.get(pid[-1], '') if pid != b else ''; o['asm'] = r['asm']; o['src'] = r['src']; o['tol'] = r['tol']; o['fix'] = fix; o['tq'] = tq; o['page'] = pg; o['out'] = json.dumps([round(float(v), 3) for v in r['out']]); o['grp'] = group(pid, r['asm'])
        first = list(dict.fromkeys([q.strip() for q in ((r['move'] or '')+';'+FIRST.get(o['part'], '')).split(';') if q.strip()])); ok = [q for q in first if q in names or q in base]; unres |= set(first)-set(ok); o['first'] = '; '.join(ok)
        if 'spring' in r:o['spring']=json.dumps(r['spring'])
        if 'strut' in r:
            s=-1 if pid.endswith(' R') else 1
            o['strut']=json.dumps([[p[0],s*p[1],p[2]] for p in r['strut']])
            o['grp']=''
            o['on']=b.split(' door')[0]+' door '+pid[-1] if b.endswith((' door check',' door wire sleeve')) else r['asm']
            if pid=='Glove compartment damper cord':o['on']='Glove box'
    return miss, sorted(unres), sorted(set(T)-used)
def points():
    c = lc_lib.coll('Measured points')
    sites=set()
    def add(name, p, src, tol, hole):
        x,y,z=p
        site=tuple(round(float(k),1) for k in p)
        if site in sites:raise ValueError('Duplicate reference location '+name)
        if y and not name.endswith(' L' if y>0 else ' R'):
            raise ValueError('Wrong reference side '+name)
        sites.add(site)
        e=bpy.data.objects.new('PT '+name,None)
        e.empty_display_size=.02
        e.location=(y/1000,x/1000,z/1000)
        c.objects.link(e)
        e['pt'],e['src'],e['tol'],e['hole']=name,src,tol,str(hole)
    # lc_points already returns handed names and signed coordinates.
    # Mirroring them again doubles every pair and invents a left DI-9 J.
    for q in M.PTS:
        add(f"{q['group']}: {q['key']} {q['name']}",(q['x'],q['y'],q['z']),
            q['src'],q['tol'],q['hole'])
    import lc_roofrack
    for i,k,x,y in lc_roofrack.mounts():
        z=float(lc_roofrack.level(x,y))
        label='front' if k<0 else 'rear'
        location='M8 bolt'
        if i==2:location='covered position'
        if i==3 and k<0:location='locating pin and seal'
        # The roof-rack template supplies just one side.
        for s,side in ((1,'L'),(-1,'R')):
            add(f'Roof rack mount {i}, {label} {location} {side}',(x,s*abs(y),z),
                'IH8MUD field spacing, estimated position',60 if i==2 else 40,'M8')
    return len(sites)
