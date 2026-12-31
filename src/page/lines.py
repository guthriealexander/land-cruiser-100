"""python -I lines.py SRC PG : write the flow and wire paths that the page needs"""
import json,sys,re,types
sys.path.insert(0,sys.argv[1]); P=sys.argv[2]+'/'
J=lambda n:json.load(open(f'{sys.argv[1]}/{n}.json'))
sm=lambda q:[[round(v) for v in p] for p in q]
def thin(q,d=6):
    o=[q[0]]
    for p in q[1:-1]:
        if sum((a-b)**2 for a,b in zip(p,o[-1]))>d*d: o.append(p)
    return sm(o+[q[-1]])
# The wiring generator reads the built SEG and N structures,
# including the vehicle-specific submodules. Never overwrite its
# results by re-parsing only the literal entries in lc_wiring.py.
# Run src/tools/sync_wires.py in Blender for wiring changes.
# tools/sync_wires.py exports the installed cooling circuit including
# both heater branches. Its curves share the model's fitted end stops.
F={k:thin(v) for k,v in J('lc_fuel_lines').items()}; json.dump(F,open(P+'fue_lines.json','w'),separators=(',',':')); print('fuel',{k:len(v) for k,v in F.items()})
sys.path.insert(0,P)
from air_paths import circuit
R,MAP=circuit(J('lc_air_lines'))
json.dump(R,open(P+'air_lines.json','w'),separators=(',',':')); json.dump(MAP,open(P+'air_map.json','w'),separators=(',',':'))
from lc_exhaust_path import points as gas_paths
E=gas_paths()
json.dump(E,open(P+'exh_lines.json','w'),separators=(',',':')); print('air',len(R),'exhaust',len(E))
