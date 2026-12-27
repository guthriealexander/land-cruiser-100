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
C=J('lc_cooling_lines'); C={k:thin(v) for k,v in C.items()}
X=json.load(open(P+'coo_ends.json')); O,I=X['OUT'],X['INL']; JF,JR,JZ,PZ,EX=X['JF'],X['JR'],X['JZ'],X['PZ'],X['EX']
C['Radiator hose, upper']=thin([O,[O[0]-22,O[1],O[2]+3],[-420,110,1006],[-430,230,1012],[-446,296,1020],[-546,300,1020]]); C['Radiator hose, lower']=thin([[-546,-290,632],[-500,-296,632],[-470,-318,660],[-446,-314,790],[-414,-236,930],I])
C['Water bypass pipe']=thin([[236,-62,880],[150,-62,866],[-200,-62,862],[EX[1],-50,PZ+20],[EX[0],-40,PZ+18]]); C['Bypass']=thin([O,[JF,0,JZ],[JF,-70,JZ],I])
F={k:thin(v) for k,v in J('lc_fuel_lines').items()}; json.dump(F,open(P+'fue_lines.json','w'),separators=(',',':')); print('fuel',{k:len(v) for k,v in F.items()})
# Preserve the pipe drawn from the model by tools/sync_wires.py.
cp=json.load(open(P+'coo_lines.json',encoding='utf8'))
if 'Oil cooler pipe' in cp:C['Oil cooler pipe']=cp['Oil cooler pipe']
for k in J('lc_cooling_lines'):
    C[k]=sm(J('lc_cooling_lines')[k])
C['Oil cooler hose, block side'].reverse()
if 'Radiator hose, upper' in cp:C['Radiator hose, upper']=cp['Radiator hose, upper']
if 'Radiator hose, lower' in cp:C['Radiator hose, lower']=cp['Radiator hose, lower']
json.dump(C,open(P+'coo_lines.json','w'),separators=(',',':')); print({k:len(v) for k,v in C.items()})

sys.path.insert(0,P)
from air_paths import circuit
R,MAP=circuit(J('lc_air_lines'))
json.dump(R,open(P+'air_lines.json','w'),separators=(',',':')); json.dump(MAP,open(P+'air_map.json','w'),separators=(',',':'))
from lc_exhaust_path import points as gas_paths
E=gas_paths()
json.dump(E,open(P+'exh_lines.json','w'),separators=(',',':')); print('air',len(R),'exhaust',len(E))
