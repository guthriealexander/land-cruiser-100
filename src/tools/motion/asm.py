from common import *
A={ # root part: (name on the page, members)
'A/C compressor':('A/C compressor',r'A/C (clutch |compressor (manifold|piston|pulley|shaft|lock))'),
'Alternator':('alternator',r'Alternator (brush|coil|drive|pulley|rear|rotor)'),
'Starter motor':('starter',r'Starter (armature|brush|drive|end|idler|magnetic|pinion|wire prot)'),
'Water pump':('water pump',r'Water pump (gasket|rotor)'),
'Oil pump':('oil pump',r'Oil pump |Front crankshaft oil seal'),
'Power steering pump':('power steering pump',r'Power steering (pump |flow|air control|port O|pressure port|suction port|valve spring)'),
'Front brake caliper':('front brake caliper',r'Front (brake (bleeder|pads|pistons)|pad )'),
'Rear brake caliper':('rear brake caliper',r'Rear (brake (bleeder|pads|piston)|caliper (sliding|torque)|pad )'),
'Transfer case (HF2A)':('transfer case',r'Transfer (?!breather|ground|shift lever|L pos|neutral)|Transfer shift lever rod|Center differential (?!lock relay|lock ind|lock sw)|High and low'),
'Automatic transmission (A750F)':('transmission',r'ATF|Brake B\d|Center (carrier|planet)|Clutch C\d|Front (and center|planet|sun)|Input shaft|Intermediate shaft with|One-way|Parking lock|Rear (carrier|planet)|Solenoid lock|Lock-up|Torque converter(?! set)|Transmission (control|drain|front pump|inner|input|oil (pan|pump|strainer)|overflow|pump|refill|solenoid|valve body)'),
'Front differential':('front differential',r'Front differential (?!mount|support)'),
# The removable third member carries the gear train. Both oil plugs
# thread into the pressed housing and stay there with the carrier out.
'Rear differential carrier':('rear differential',r'Rear differential (?!filler plug|drain plug)'),
'Rear axle housing':('rear axle housing',r'Rear differential (?:filler|drain) plug$|Rear axle shaft$|Rear stabilizer bar bracket$'),
'Cylinder head':('cylinder head',r'Camshaft (bearing|drive|housing|oil (feed|seal)|sub|timing (oil|pulley))|Camshaft, |Cylinder head (cover|bolt)|(Exhaust|Intake) valves|Valve springs|Spark plug|VVT-i|Ignition coils|Oil control valve filter'),
'Cylinder block':('engine block',r'Connecting rod|Piston|Crankshaft($| timing| pulley| position sensor rotor)|No\.[12] oil pan|Oil (pan|strainer)|Rear (crankshaft|oil seal)|Drive plate|Cylinder head gasket'),
'Intake manifold':('intake manifold',r'Intake (air control|manifold)|ACIS actuator|Throttle (body( gasket)?|valve)$|V-bank cover bracket'),
'Fuel pump plate and sender gauge':('fuel pump unit',r'Fuel pump (?!relay|resistor|plate)'),
'Front heater unit case':('front heater unit',r'Heater radiator|Air (mix|outlet)|Mode damper|Front heater asp|Heater pipe clamp'),
'Front cooling unit case':('front cooling unit',r'Front (evaporator|expansion|cooler cover)|Evaporator t(emp|ube seals)'),
'Blower unit case':('blower unit',r'Front blower|Air inlet|Blower motor controller'),
'Rear cooling unit case':('rear cooling unit',r'Rear (evaporator|expansion|cooler (blower|power))'),
'Rear heater unit case':('rear heater unit',r'Rear (heater (blower|power|radiator|inlet (cover|temp))|air mix)'),
'Steering gear':('steering gear',r'Steering (control valve|gear (bracket|bush)|rack|turn)'),
'Steering column':('steering column',r'Steering (lock|main|telescopic|tilt|angle|column cover|sliding)|Combination switch|Spiral cable$|Headlight dimmer|Wiper and washer|Unlock warn|Upper steering column|Tilt and telescopic switch'),
'Steering wheel':('steering wheel',r'Steering wheel |Cruise control|Spiral cable wheel'),
'Front shock absorber':('front shock absorber',r'Front shock (?!tower)'),
'Rear shock absorber':('rear shock absorber',r'Rear shock '),
'Front drive shaft':('front drive shaft',r'Front drive shaft (?!snap)'),
'Front axle hub':('front wheel hub',r'Front (hub (?!nuts)|drive (flange|shaft snap)|brake disc)|Front hub nuts'),
'Front propeller shaft':('front propeller shaft',r'Front propeller shaft '),'Rear propeller shaft':('rear propeller shaft',r'Rear propeller shaft '),
'Torsion bar spring':('torsion bar',r'Torsion bar '),
'Front door panel':('front door',r'Front door (?!courtesy sw|check br|check guide|hinge($|,)|lock str|weather|opening|scuff)|Outer rear view|Tire pressure antenna'),
'Rear door panel':('rear door',r'Rear door (?!courtesy sw|check br|check guide|hinge($|,)|lock str|weather|opening|scuff)'),
'Hatch panel':('hatch',r'Back door (emblem|inside|lock|outside)|Center back|Hatch (assist|glass|lower|trim)|High mounted|License|Rear window|Rear wiper|Television camera \(|V8'),
'Tail gate panel':('tailgate',r'Tail gate (?!hinge|panel|wiring|scuff|stay)|Rear combination light, tail|Rear license|Upper back door striker'),
'Front seat adjuster':('front seat',r'Front seat (?!mounting|outer|heater sw|inner belt|wire)|Front seat inner belt|Front seatback|Power seat|Lumbar|Seat side airbag'),
'Rear No.1 seat hinge':('second-row seat',r'Rear No\.1 seat (?!floor|center belt|outer belt)'),
'Rear No.2 seat leg':('third-row seat',r'Rear No\.2 (seat (?!outer belt)|lap)'),
'AHC pump and motor':('AHC pump',r'AHC (pump |fluid (res|temp|press)|reservoir)'),
'AHC control valve assembly':('AHC control valve',r'AHC control valve'),
'Headlight assembly':('headlight',r'(High|Low) beam bulb|Turn and parking|Front turn signal'),
'Air cleaner case':('air cleaner',r'Air cleaner|Air flow'),
'Radiator':('radiator',r'Radiator (cap|drain|lower|side|upper)'),
'A/C condenser':('A/C condenser',r'A/C condenser'),
'Exhaust catalytic converter':('catalytic converter',r'Converter core'),
'Exhaust muffler':('muffler',r'Muffler'),
'Air injection pump':('air injection pump',r'Air pump'),
'Charcoal canister':('charcoal canister',r'Canister (pump|filter|air)'),
'Windshield washer jar':('washer tank',r'Washer jar|(Front|Rear) washer motor'),
'Brake master cylinder and booster':('brake master cylinder and booster',r'Brake (booster (acc|pump m|pump br)|fluid)|Master cylinder'),
'Front console box':('front console',r'Console |Front console panel|Rear console |Shift lever|Transfer shift lever( knob)?$|Seat heater switch'),
'Sliding roof housing':('sliding roof',r'Sliding roof (?!drain)'),
'Integration control housing':('A/C control panel',r'Integration'),
'Front wheel and tire':('front wheel',r'Front (wheel center|tire press)'),'Rear wheel and tire':('rear wheel',r'Rear (wheel center|tire press)'),
'Engine room relay block (R/B)':('engine bay fuse and relay box',None),'Engine room relay block No.8':('fuse and relay box No.8',None),
'Cowl side junction block, left':('left dash fuse box',None),'Cowl side junction block, right':('right dash fuse box',None),
# The damper cylinder and lamp are on the fixed panel. Release the
# cord clip before the bin comes off. The lock rides with the bin.
'Glove compartment door':('glove box',r'Glove compartment lock '),
'Center lower cluster finish panel':('lower center fascia',r'Cigarette lighter |Front power outlet|Lighter knob'),
'Front power outlet':('front outlet',r'Front power outlet cover$'),
'Rear power outlet':('cargo outlet',r'Rear power outlet cover$'),
'Cigarette lighter socket':('lighter',r'Lighter knob and element$'),
'Quarter trim panel':('quarter trim',r'Quarter trim lower board, left|Rear cup holder$|Quarter trim pocket|Rear power outlet$|Rear cooler intake grille|Jack storage lining'),
'Quarter trim lower board, left':('left quarter board',r'Rear cup holder$|Quarter ash receptacle$'),
'Rear cup holder':('cup holder',r'Folding cup holder '),
'Rear door trim board':('rear door trim',r'Rear door ash receptacle$'),
'Overhead console':('overhead console',r'Front personal|Moon roof switch|Overhead (junction|microphone)|Microphone amp'),
}
def members(meta,pid,lo,hi):
    out={}; taken={}
    for r,(name,rx) in A.items():
        roots=[i for i,m in enumerate(meta) if m['part']==r]
        for i in roots:
            s=meta[i].get('side'); l=[]
            for j,m in enumerate(meta):
                if j==i: continue
                t=m.get('side')
                if s and t and s!=t: continue
                if rx is None:
                    c=(lo[j]+hi[j])/2
                    if not re.match(r'(Fuse|Relay|.* relay|.*R/B.*cover)',m['part']) or not ((c>lo[i]-25)&(c<hi[i]+25)).all(): continue
                elif not re.match(rx,m['part']): continue
                if s and not t:                         # one part for both sides: keep only when it is near this side
                    c=(lo[j]+hi[j])/2
                    if not ((c>lo[i]-60)&(c<hi[i]+60)).all(): continue
                if j in taken and taken[j]!=i and not rx: continue
                l.append(j)
            if not s: l=[j for j in l]
            if l: out[i]=(name,l); [taken.setdefault(j,i) for j in l]
    return out
if __name__=='__main__':
    Z,V,T,vo,to,meta,pid=load(); lo=np.array([V[vo[i]:vo[i+1]].min(0) for i in range(len(pid))]); hi=np.array([V[vo[i]:vo[i+1]].max(0) for i in range(len(pid))])
    M=members(meta,pid,lo,hi); print(len(M)); [print(pid[i],'|',n,len(l),'|',', '.join(pid[j] for j in l)[:330]) for i,(n,l) in M.items()]
    print('missing',[r for r in A if r not in [meta[i]['part'] for i in M]])
