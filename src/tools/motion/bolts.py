# Which way does each bolt come out? Compare the free space on both sides of it. Also: how far is each estimated mark from its part?
from common import *
import time; t0=time.time()
Z,V,T,vo,to,meta,pid=load(); n=len(pid); ix={p:i for i,p in enumerate(pid)}; byn=collections.defaultdict(list)
for i,m in enumerate(meta): byn[m['part']].append(i); byn[pid[i]].append(i)
F=json.load(open(R+'fast.json',encoding='utf-8')); A=json.load(open(R+'fast_add.json',encoding='utf-8')); MO=json.load(open(R+'motion.json'))
P=[];I=[]
for i in range(n):
    p,_=sample(V[vo[i]:vo[i+1]],T[to[i]:to[i+1]],11.,14000); P.append(p); I.append(np.full(len(p),i,np.int32))
tree=cKDTree(np.concatenate(P)); I=np.concatenate(I); print('points',len(I),round(time.time()-t0),'s',flush=True)
out=np.array([MO.get(pid[i],{}).get('d') or json.loads(m['out']) if m.get('out') else [0,0,1] for i,m in enumerate(meta)],float); ctr=np.array([(V[vo[i]:vo[i+1]].max(0)+V[vo[i]:vo[i+1]].min(0))/2 for i in range(n)])
def skip(i):
    s={i}; q=[i]
    while q:
        for k in (meta[q.pop()].get('first') or '').split(';'):
            for j in byn.get(k.strip(),[]):
                if j not in s: s.add(j); q.append(j)
    return s
steps=np.arange(12,110,8.); cache={}
def free(i,c,a,size):
    s=cache.setdefault(i,np.array(sorted(skip(i)))); q=np.array(c)+steps[:,None]*np.array(a); d,j=tree.query(q,k=40,distance_upper_bound=max(5,size*.55),workers=1)
    for t in range(len(steps)):
        m=np.isfinite(d[t])
        if m.any() and (~np.isin(I[j[t][m]],s)).any(): return steps[t]
    return 118.
def sign(i,r):
    c,a,size=np.array(r[1:4],float),np.array(r[4:7],float),r[7]
    if np.linalg.norm(a)<.1: return 0
    f,b=free(i,c,a,size),free(i,c,-a,size); d=a@out[i]
    if max(f,b)>=60 and max(f,b)>=2.5*min(f,b): return int(b>f)
    l=MO.get(pid[i],{}).get('l')
    if l and l[0]<50: d=a@np.array(l[1:])                                     # a short lift only frees the part, so the second direction counts
    if abs(d)>.3: return int(d<0)
    return int((c-ctr[i])@a<0)
D={}; flips=0
for k,l in F.items():
    if k not in ix: print('no part',k); continue
    s=''.join(str(sign(ix[k],r)) for r in l); flips+=s.count('1')
    if '1' in s: D[k]=s
far=[]; ap=0
for k,a in A.items():
    if 'p' not in a: continue
    i=ix.get(k,ix.get(k+' L'))
    if i is None: print('no part add',k); continue
    ap+=1; s=''.join(str(sign(i,r)) for r in a['p']); t=cKDTree(sample(V[vo[i]:vo[i+1]],T[to[i]:to[i+1]],4.,200000)[0]); d=t.query(np.array([r[1:4] for r in a['p']],float))[0]
    if '1' in s: D['+'+k]=s
    if 'r' in a:
        j=ix.get(k+' R',i); s=''.join(str(sign(j,r)) for r in a['r'])
        if '1' in s: D['*'+k]=s
    if d.max()>25: far.append((round(d.max()),k,'measured' if a.get('m') else 'estimated',[round(x) for x in d]))
open(R+'fast_dir.json','w',newline='\n').write(json.dumps(D,separators=(',',':')))
print(round(time.time()-t0),'s; rows',sum(map(len,F.values())),'flipped',flips,'; add with p',ap,'; size',len(json.dumps(D)))
for f in sorted(far,reverse=True): print(f)
