import sys, time; from common import *; from asm import members; from scipy.ndimage import uniform_filter; from multiprocessing import Pool
Z,V,T,vo,to,meta,pid=load(); n=len(pid); F=json.load(open(R+'fast.json',encoding='utf-8')); A=json.load(open(R+'fast_add.json',encoding='utf-8'))
H=5.
S=[];lo=[];hi=[]
for i in range(n):
    p,_=sample(V[vo[i]:vo[i+1]],T[to[i]:to[i+1]],H,120000); q=np.unique(np.round(p/2.5).astype(np.int32),axis=0)*2.5; S.append(q.astype(np.float32)); lo.append(q.min(0)); hi.append(q.max(0))
lo=np.array(lo);hi=np.array(hi);sz=np.maximum(hi-lo,1.)
by=collections.defaultdict(list)
for i in range(n): by[meta[i]['part']].append(i); by[pid[i]].append(i) if pid[i]!=meta[i]['part'] else None
def same(i,j): a,b=meta[i].get('side'),meta[j].get('side'); return not a or not b or a==b
def firsts(i):
    out=set(); st=[i]
    while st:
        k=st.pop()
        for nm in (meta[k].get('first') or '').split(';'):
            nm=nm.strip()
            for j in by.get(nm,()):
                if (pid[j]==nm or same(k,j)) and j not in out and j!=i: out.add(j); st.append(j)
    return out
FI=[firsts(i) for i in range(n)]
SOFT=re.compile(r'\b(wire|hose|cable|cord|weatherstrip|seal|boot|harness|leads?|strap|belt)\b',re.I)
soft=np.array([.15 if (m['asm']=='Wiring' or SOFT.search(m['part'])) else 1. for m in meta])
HINGE={'Hood','Hatch','Tail gate','Front door L','Front door R','Rear door L','Rear door R','Console lid','Tray cups','Lower box','Glove box','Rear cups','Roof shade','Third-row cup','Third-row ring','Ashtray'}
gr=[m.get('grp') if m.get('grp') in HINGE else (m.get('on') if m.get('on') in HINGE else '') for m in meta]      # doors, hood and hatch stand open while you work
# --- what moves with a part
BADC=re.compile(r'\b(tubes?|hoses?|pipes?|wire|cables?|clamps?|bolts?|fasteners|gasket|O-ring|washers?|dipstick|guide|covers?|belt|supports?|brackets?|carpet|headlining|seals?|insulator|caps|frame|panel|house|rail|crossmember|set|weatherstrip|duct|opening|locks?|jets?|trim|mount.*|garnish|protector|tray)\b',re.I)
BADA={'Body shell','Frame','Floor','Roof trim','Wiring','Trim','Glass','Underbody','Front body','Rear body','Cargo'}
def hull(i):
    p=S[i]
    try: return ConvexHull(p[::max(1,len(p)//4000)]).equations
    except QhullError: return None
par={}; hc={}
vol=np.prod(sz,1)
for i in range(n):
    g=12.; a=np.maximum(lo[i],lo-g); b=np.minimum(hi[i],hi+g); f=np.prod(np.maximum(b-a,0)/sz[i],1); best=None
    for j in np.where((f>.85)&(vol[i]/vol<.8))[0][:]:
        if j==i or i in ([] if j is None else []) or not same(i,j) or meta[j]['asm']in BADA or meta[j].get('grp')!=meta[i].get('grp'): continue
        pre=meta[i]['part'].startswith(meta[j]['part']+' ')
        if not pre and (meta[j]['asm']!=meta[i]['asm'] or BADC.search(meta[j]['part'])): continue
        if j not in hc: hc[j]=hull(j)
        if hc[j] is None: continue
        q=S[i][::max(1,len(S[i])//500)]; ins=((q@hc[j][:,:3].T+hc[j][:,3]).max(1)<8).mean()
        if ins>.85 and (best is None or vol[j]<vol[best]): best=j
    if best is not None: par[i]=int(best)
HM=members(meta,pid,lo,hi)
for i,(nm,l) in HM.items():
    for j in l:
        if j not in HM or True: par[j]=i
for i in list(par):                                      # no loops
    s={i};j=par.get(i)
    while j is not None:
        if j in s: par.pop(i); break
        s.add(j); j=par.get(j)
kid=collections.defaultdict(list)
for i,j in par.items(): kid[j].append(i)
def desc(i):
    o=[];st=[i]
    while st:
        for k in kid[st.pop()]: o.append(k); st.append(k)
    return o
AX=[np.array(v,float) for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
DG=[np.array(v,float)/2**.5 for v in((1,0,1),(-1,0,1),(1,0,-1),(-1,0,-1),(0,1,1),(0,-1,1),(0,1,-1),(0,-1,-1))]
def cand(i):
    m=meta[i]; c=[(d,0.,'axis') for d in AX]+[(d,-.12,'diagonal') for d in DG]
    rows=F.get(pid[i]) or []; ax=collections.Counter()
    for r in rows: ax[tuple(np.round(r[4:7],2)+0.)]+=1
    a=A.get(pid[i]) or A.get(m['part']) or {}
    for r in a.get('p') or []: ax[tuple(np.round(np.array(r[4:7])*([1,-1,1] if m.get('side')=='right' else 1),2)+0.)]+=1
    tot=sum(ax.values()) or 1
    for d,k in ax.items():
        d=np.array(d,float); l=np.linalg.norm(d)
        if l>.5: c.append((d/l,.3*k/tot,'bolt')); c.append((-d/l,.1*k/tot,'bolt'))
    o=np.array(json.loads(m['out']),float) if m.get('out') else np.zeros(3)
    if np.linalg.norm(o)>.5: c.append((o/np.linalg.norm(o),.12,'hand'))
    q=S[i][::max(1,len(S[i])//3000)]; e,w=np.linalg.eigh(np.cov((q-q.mean(0)).T))
    if e[0]<.08*e[1]: c+=[(w[:,0],.2,'flat'),(-w[:,0],.2,'flat')]
    elif e[2]>6*e[1] : c+=[(w[:,2],.1,'long'),(-w[:,2],.1,'long')]
    out=[]                                              # join equal directions and add their bonuses
    for d,b,k in c:
        for x in out:
            if x[0]@d>.995: x[1]=max(x[1],b) if k!='hand' else x[1]+b; x[2]+='+'+k; break
        else: out.append([d,b,k])
    return out
def core(m):                                               # a real obstacle covers an area. A bolt or shaft that slides in its bore gives only a thin ring
    a=m.astype(np.float32); f=np.zeros_like(a)
    q=(a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])==4
    f[:-1,:-1][q]=1; f[1:,:-1][q]=1; f[:-1,1:][q]=1; f[1:,1:][q]=1
    return f.sum()*.92+.08*a.sum()
def blockers(P,ids,d,L,skip):
    d,u,w=frame(d); A2=P@np.c_[u,w,d]; h=float(np.clip(min(np.ptp(P@u),np.ptp(P@w))/9,4.,8.)); c0=A2[:,:2].min(0)-h; g=np.floor((A2[:,:2]-c0)/h).astype(int); W=g.max(0)+2; ci=g[:,0]*W[1]+g[:,1]
    mn=np.full(W[0]*W[1],np.inf); np.minimum.at(mn,ci,A2[:,2]); occ=np.isfinite(mn); no=occ.sum(); amax=A2[:,2].max(); amin=A2[:,2].min()
    near=0.;far=0.;who=[]
    pmin=P.min(0);pmax=P.max(0); s0=np.minimum(pmin,pmin+d*L)-6; s1=np.maximum(pmax,pmax+d*L)+6
    for j in ids:
        if j in skip or (lo[j]>s1).any() or (hi[j]<s0).any(): continue
        B=S[j]; B=B[((B>s0)&(B<s1)).all(1)]
        if not len(B): continue
        B=B@np.c_[u,w,d]; g=np.floor((B[:,:2]-c0)/h).astype(int); k=((g>=0)&(g<W)).all(1)&(B[:,2]>amin)&(B[:,2]<amax+L)
        if not k.any(): continue
        ci=g[k,0]*W[1]+g[k,1]; gap=B[k,2]-mn[ci]; ok=(gap>5)&np.isfinite(gap)
        if not ok.any(): continue
        ci=ci[ok];gap=gap[ok]
        ex=amax-amin; k1=np.zeros(W[0]*W[1],bool); k1[ci[gap<L]]=True; fa=core(k1.reshape(W))/no
        k1[:]=False; k1[ci[gap<ex+60]]=True; ne=core(k1.reshape(W))/no
        if fa>.03: far+=soft[j]*min(1,fa/.2); 
        if ne>.03: near+=soft[j]*min(1,ne/.2); who.append((round(ne*soft[j],2),pid[j]))
    return near,far,sorted(who,reverse=True)[:4]
def work(i):
    mv=desc(i); mv=[k for k in mv if k not in FI[i]]; P=S[i]; mvs=[i]+mv
    if mv: P=np.concatenate([S[k] for k in mvs]); 
    if len(P)>40000: P=P[::len(P)//40000+1]
    ext=np.linalg.norm(P.max(0)-P.min(0)); L=max(200.,min(900.,.45*ext+260)); skip=set(mvs)|FI[i]|{j for j in range(n) if gr[j]!=gr[i] and (gr[j] or gr[i])}
    reach=(P.min(0)-L-10,P.max(0)+L+10); ids=[j for j in range(n) if (lo[j]<reach[1]).all() and (hi[j]>reach[0]).all()]
    C=cand(i); res=[]; hand=None
    for d,b,k in C:
        ne,fa,who=blockers(P,ids,d,L,skip); c=ne+.45*fa-b*1.0; res.append((c,ne,fa,d,k,who))
        if 'hand' in k: hand=(ne,fa,who)
    res.sort(key=lambda r:r[0]); b=res[0]; path=[b[3].round(3).tolist()]
    leg=None
    if b[2]>.5 and b[1]<b[2]-.3:                         # free at first, then something is in the way: look for a turn
        s=min(140.,max(40.,1.05*np.ptp(P@b[3]))); Q=P+(b[3]*s).astype(np.float32); r2=[]
        for d,bb,k in C:
            if d@b[3]<-.3: continue
            ne,fa,who=blockers(Q,ids,d,L,skip); r2.append((ne*.4+fa-.3*bb,fa,d))
        r2.sort(key=lambda r:r[0])
        if r2 and r2[0][1]<b[2]-.4 and r2[0][2]@b[3]<.95: leg=(round(float(s)),r2[0][2].round(3).tolist(),round(float(r2[0][1]),2))
    return i,dict(d=path[0],leg=leg,near=round(float(b[1]),2),far=round(float(b[2]),2),k=b[4],who=b[5],hand=hand and [round(float(hand[0]),2),round(float(hand[1]),2)],mv=mv)
if __name__=='__main__':
    t0=time.time()
    with Pool(motion_jobs(12)) as po: res=dict(po.imap_unordered(work,sorted(range(n),key=lambda i:-len(S[i])),chunksize=4))
    json.dump(dict(pid=pid,res=[res[i] for i in range(n)],par={pid[i]:pid[j] for i,j in par.items()}),open('move.json','w'))
    h=[r for r in res.values() if r['hand']]; ang=[np.degrees(np.arccos(np.clip(np.dot(r['d'],np.array(json.loads(meta[i]['out']))/max(1e-9,np.linalg.norm(json.loads(meta[i]['out'])))),-1,1))) for i,r in res.items()]
    print(round(time.time()-t0),'s; free now (near<.3): hand',sum(r['hand'][0]<.3 for r in h),'of',len(h),' calculated',sum(r['near']<.3 for r in res.values()),'of',n,' far free: hand',sum(r['hand'][1]<.5 for r in h),'calculated',sum(r['far']<.5 or (r['leg'] and r['leg'][2]<.5) or False for r in res.values()),' two legs',sum(bool(r['leg']) for r in res.values()))
    print('direction changes over 30 deg:',sum(a>30 for a in ang)); print('parents',len(par),'moving sets',sum(bool(r['mv']) for r in res.values()))
