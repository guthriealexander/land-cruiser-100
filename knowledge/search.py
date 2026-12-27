"""Search everything on file about this truck.
run: python -X utf8 search.py "front brake pads torque"            all kinds, best matches first
     python -X utf8 search.py "E5-21" -k circuit                   one kind: repair symptom code circuit part check system manual
     python -X utf8 search.py "knock sensor" -k manual -y 2006     manual pages of one year only
     -n 5 sets how many hits per kind, -f prints the full text of each hit"""
import sqlite3, sys, re, os, argparse
a = argparse.ArgumentParser(); a.add_argument('q'); a.add_argument('-k'); a.add_argument('-y'); a.add_argument('-n', type=int, default=4); a.add_argument('-f', action='store_true'); a = a.parse_args()
SAME = {'rotor': 'disc', 'rotors': 'disc', 'shock': 'absorber', 'shocks': 'absorber', 'sway': 'stabilizer', 'serpentine': 'belt', 'cv': 'shaft', 'gas': 'fuel', 'dash': 'instrument', 'ac': 'conditioning', 'tranny': 'transmission', 'sphere': 'globe', 'spheres': 'globe', 'emergency': 'parking', 'smog': 'injection', 'ecm': 'ecu', 'windshield': 'glass', 'caliper': 'cylinder', 'generator': 'alternator', 'cat': 'converter', 'muffler': 'exhaust'}
db = sqlite3.connect('file:'+os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.db').replace('\\', '/')+'?mode=ro', uri=True)
W = [w for w in re.findall(r'[\w.-]+', a.q) if w.lower() not in ('the', 'a', 'of', 'how', 'do', 'i', 'to', 'is', 'what', 'my', 'on', 'for', 'and', 'in', 'does', 'where', 'why', 'truck', 'car', 'vehicle', 'land', 'cruiser', 'when', 'it', 'be', 'should', 'are', 'much', 'many')]
if not W: sys.exit('Give at least one word that is not a common word.')
term = lambda w: f'("{w}" OR "{SAME[w.lower()]}")' if w.lower() in SAME else f'"{w}"'
def run(k, j):
    s = 'select kind, grp, title, body, place, bm25(t, 0, 3, 8, 1) from t where t match ? and kind = ?'+(' and grp like ?' if a.y else '')+' order by 6 limit ?'
    return db.execute(s, [j.join(map(term, W)), k]+([f'%({a.y})%'] if a.y else [])+[a.n]).fetchall()
def has(r, w): x = (r[2]+' '+r[3]).lower(); return any(re.search(r'(?<![a-z0-9])'+re.escape(v[:-1] if len(v) > 4 and v.endswith('s') else v), x) for v in {w.lower(), SAME.get(w.lower(), w.lower())})
full, close = [], []
for k in ([a.k] if a.k else ['repair', 'symptom', 'code', 'circuit', 'part', 'check', 'system', 'manual']):
    R = run(k, ' AND ')
    if R: full.append((k, R)); continue
    n = a.n; a.n = 60; R = run(k, ' OR '); a.n = n; c = [sum(has(r, w) for w in W) for r in R]; m = max(c, default=0)
    if m and m >= len(W)/2: close.append((m, k, [r for r, q in zip(R, c) if q == m][:n]))
if not full and not close: print('Nothing found. Try fewer words, a part name, a code or a pin such as E5-21.')
for k, R, m in [(k, R, 0) for k, R in full]+[(k, R, m) for m, k, R in sorted(close, key=lambda x: -x[0])]:
    print(f'\n######## {k}'+(f' (close: {m} of {len(W)} words)' if m else ''))
    for _, g, t, b, p, _r in R:
        print(f'\n[{g}] {t}   <{p}>')
        if a.f: print(b); continue
        L = [l for l in b.split('\n') if any(re.search(re.escape(q.lower()[:-1] if len(q) > 4 else q.lower()), l.lower()) for w in W for q in (w, SAME.get(w.lower(), w)))]; print('\n'.join('  '+l[:260] for l in (L or [l for l in b.split('\n') if l.strip()])[:7]))
