# Pull-off directions that differ from the build script. Hand-set from workshop practice, then checked for clearance.
# x to the rear, y to the left, z up. S = outward (left on a left part, right on a right part)
import time; t0=time.time()
import move as M; from move import *
S_='S'; RAD='radial'
T_=[ # name pattern, direction, then (distance mm, second direction)
(r'Front ash receptacle box$',(1,0,.151),None),
(r'Rear door ash receptacle$',(0,0,1),None),
(r'(Glove compartment lock (cover|handle|cylinder)|Front power outlet|Cigarette lighter socket|Lighter knob and element)$',(1,0,0),None),
(r'(Quarter trim lower board, left|Woofer with box|Rear power outlet|Quarter ash receptacle)$',(0,-1,0),None),
(r'(Quarter trim panel(, upper)?|Rear cup holder)$',(0,(S_,-1),0),None),
(r'Alternator$',(-1,0,0),(140,(0,0,1))),(r'Starter motor$',(-1,0,0),(110,'auto')),
(r'A/C compressor$',(0,.7,-.7),None),(r'Automatic transmission',(1,0,0),(120,(0,0,-1))),(r'Transfer case \(HF2A\)$',(1,0,0),(110,(0,0,-1))),
(r'Torque converter$',(-1,0,0),None),
(r'(Front|Rear) shock absorber$',(0,0,-1),(45,'auto')),
(r'Front brake caliper$',(.7,0,-.7),None),(r'Rear brake caliper$',RAD,None),(r'Rear caliper torque plate$',RAD,None),
(r'Front lower suspension arm$',(0,(S_,.35),-.94),None),(r'Rear (lower|upper) control arm$',(0,0,-1),None),(r'Rear lateral control rod$',(0,0,-1),None),
(r'(Rear|Front) stabilizer bar$',(0,0,-1),None),(r'(Front|Rear) propeller shaft$',(0,0,-1),None),(r'Front differential$',(0,0,-1),None),
(r'(Front|Rear) door glass$',(0,0,1),None),(r'(Front brake dust cover|Rear brake backing plate)$',(0,S_,0),None),
(r'No\.[14] register$',(1,0,0),None),(r'Room temperature sensor, front$',(.94,0,-.34),None),(r'Integration control housing$',(1,0,0),None),
(r'Center cluster integration switch No\.1$',(1,0,0),None),(r'(Lumbar support|Power seat) switch$',(0,S_,0),None),
(r'Intake manifold$',(0,0,1),None),(r'Fuel tank$',(0,0,-1),None),(r'Fuel pump plate and sender gauge$',(0,0,1),None),
(r'(Fan|Fluid coupling|Fan pulley)$',(-1,0,0),(60,(0,0,1))),(r'Steering gear$',(-.23,.79,-.57),None),(r'(Front|Rear) door trim board$',(0,0,1),(30,(0,(S_,-1),0))),
(r'(Center differential (case|lock sleeve)|High and low clutch sleeve|Transfer idler (clutch sleeve|gear)|Transfer (high|low) gear|Transfer shift fork No\.[12])$',(1,0,0),None),(r'Transmission oil pan magnets$',(0,0,-1),None)]
cen=lambda i:(lo[i]+hi[i])/2
def vec(d,i):
    s=1 if meta[i].get('side','')[:1] in('l','L') else -1
    if d==RAD:
        disc=[j for j in by[('Front' if 'Front' in pid[i] else 'Rear')+' brake disc'] if same(i,j)][0]; q=S[i].mean(0)-cen(disc); q[1]=0; return q/np.linalg.norm(q)
    v=np.array([s if c==S_ else s*c[1] if isinstance(c,tuple) else c for c in d],float); return v/np.linalg.norm(v)
W={}
for i in range(n):
    for rx,d,leg in T_:
        if re.match(rx,meta[i]['part']): W[i]=(vec(d,i),leg and (leg[0],None if leg[1]=='auto' else vec(leg[1],i)))
def chk(i):
    d,leg=W[i]; mv=[k for k in M.desc(i) if k not in FI[i]]; P=np.concatenate([S[k] for k in [i]+mv]); P=P[::len(P)//40000+1]; skip=set([i]+mv)|FI[i]|{j for j in range(n) if gr[j]!=gr[i] and (gr[j] or gr[i])}
    L=leg[0] if leg else 420.; ids0=[j for j in range(n) if j not in skip and (lo[j]<P.max(0)+600).all() and (hi[j]>P.min(0)-600).all()]
    if leg and leg[1] is None:
        Q=P+(d*L).astype(np.float32); C=[np.array(v,float)/np.linalg.norm(v) for v in __import__('itertools').product((-1,0,1),repeat=3) if any(v)]; C=[v for v in C if v@d>-.75]
        leg=(leg[0],min(C,key=lambda v:blockers(Q[::3],ids0,v,420.,skip)[1]+.25*(1-abs(v).max())))
    ids=ids0; a=blockers(P,ids,d,L,skip); b=blockers(P+(d*L).astype(np.float32),ids,leg[1],420.,skip) if leg else None
    o=np.array(json.loads(meta[i]['out']),float); h=blockers(P,ids,o/np.linalg.norm(o),420.,skip); return i,a,b,h,o,leg
if __name__=='__main__':
    with Pool(motion_jobs(12)) as po: R_=sorted(po.map(chk,W,chunksize=1),key=lambda r:r[0])
    nm=lambda d:'+'.join(f"{'rear front left right up down'.split()[2*k+(v<0)]}{abs(v):.1f}" for k,v in enumerate(d) if abs(v)>.2)
    for i,a,b,h,o,leg in R_: W[i]=(W[i][0],leg)
    for i,a,b,h,o,leg in R_:
        if pid[i].endswith(' R'): continue
        d=W[i][0]; print(f"{pid[i]:38s} was {nm(o/np.linalg.norm(o)):20s} {h[1]:5.2f} | now {nm(d):18s} {a[1]:5.2f}", (f"then {nm(leg[1])} {b[1]:.2f}" if leg else ''), [w[1] for w in (a[2]+(b[2] if b else []))[:4]])
    J=json.load(open('move.json')); out={}
    for i in range(n):
        r=J['res'][i]; e={}; o=np.array(json.loads(meta[i]['out']),float); o/=max(1e-9,np.linalg.norm(o))
        if i in W:
            d,leg=W[i]
            if o@d<.98: e['d']=[round(float(v),3)+0 for v in d]
            if leg: e['l']=[leg[0]]+[round(float(v),3)+0 for v in leg[1]]
        elif r['leg'] and r['near']<.3 and r['leg'][2]<.5 and o@np.array(r['d'])>.98 and min(np.ptp(S[i],0).max(),9e9)>60 and meta[i]['asm']!='Wiring': e['l']=[r['leg'][0]]+r['leg'][1]
        if r['mv']: e['m']=[pid[k] for k in r['mv']]
        if e: out[pid[i]]=e
    json.dump(out,open('motion.json','w'),separators=(',',':')); print('entries',len(out),'directions',sum('d' in e for e in out.values()),'second legs',sum('l' in e for e in out.values()),'sets',sum('m' in e for e in out.values()),'bytes',len(json.dumps(out)),round(time.time()-t0),'s')
    print('legs:',[k for k,e in out.items() if 'l' in e and not k.endswith(' R')][:70])
    print('dup ids',[p for p,c in collections.Counter(pid).items() if c>1][:5])
