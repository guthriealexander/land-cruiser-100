"""real pieces of each part: shells of one material that run into each other are one casting. Then take them apart one by one, each in a direction that is free."""
import sys, time; from common import *; from multiprocessing import Pool
Z,V,T,vo,to,meta,pid=load(); P=Z['P']; M=Z['M']; mats=json.loads(str(Z['mats'])); n=len(pid); F=json.load(open(R+'fast.json',encoding='utf-8'))
AX=[np.array(v,float) for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
SKIP=re.compile(r'\b(wire|cable|tube|hose|pipe|weatherstrip|carpet|glass|Fuse )\b')
def work(i):
    v=V[vo[i]:vo[i+1]]; t=T[to[i]:to[i+1]]; pc=P[to[i]:to[i+1]]; mt=M[to[i]:to[i+1]]; k=pc.max()+1
    if k<2 or k>700: return i,None
    lo=np.full((k,3),np.inf); hi=np.full((k,3),-np.inf); f=v[t]
    np.minimum.at(lo,pc,f.min(1)); np.maximum.at(hi,pc,f.max(1)); sz=hi-lo; ext=np.linalg.norm(v.max(0)-v.min(0)); mat=np.zeros(k,int); mat[pc]=mt
    h=max(.6,ext/170); s,ti=sample(v,t,h,250000); s=s[:len(ti)]; ps=pc[ti]
    # contact: shells of one material whose surfaces cross or touch are one solid piece
    tol=max(.35,h*.55); lab=np.arange(k)
    def root(a):
        while lab[a]!=a: a=lab[a]
        return a
    bolt=np.zeros(k,bool); axis={}
    for r in F.get(pid[i]) or []:
        c=np.array(r[1:4]); d=np.array(r[4:7]); g=np.where(((lo-3<=c)&(c<=hi+3)).all(1)&(sz.max(1)<max(r[7]*9,40)))[0]
        if len(g): j=g[np.argmin(np.prod(sz[g]+.1,1))]; bolt[j]=True; axis[int(j)]=d
    tr=cKDTree(s); pr=tr.query_pairs(tol,output_type='ndarray') if len(s)<90000 else cKDTree(s[::3]).query_pairs(tol*1.4,output_type='ndarray')*3
    a,b=ps[pr[:,0]],ps[pr[:,1]]; q=a!=b; a,b=np.minimum(a[q],b[q]),np.maximum(a[q],b[q])
    if len(a):
        u,c=np.unique(a*k+b,return_counts=True)
        for x,m in zip(u,c):
            x,y=divmod(int(x),k)
            small=min(sz[x].max(),sz[y].max())<max(7,ext*.03)
            if (bolt[x] or bolt[y]) and not(bolt[x] and bolt[y]) : continue
            if (mat[x]==mat[y] and m>=3) or small: 
                rx,ry=root(x),root(y); 
                if rx!=ry: lab[rx]=ry
    g=np.array([root(x) for x in range(k)]); u,g=np.unique(g,return_inverse=True); K=len(u)
    # loose crumbs join the nearest larger piece
    L2=np.array([lo[g==x].min(0) for x in range(K)]); H2=np.array([hi[g==x].max(0) for x in range(K)]); S2=H2-L2; big=S2.max(1)>=max(7,ext*.035); isb=np.array([bolt[g==x].any() for x in range(K)]); big|=isb
    if K>45:
        order=np.argsort(-S2.max(1)-1e4*isb); big[:]=False; big[order[:45]]=True
    if big.sum()<2: return i,None
    gp=g[ps]; tb=[(x,cKDTree(s[gp==x][::2])) for x in np.where(big)[0]]
    for x in np.where(~big)[0]:
        w=s[gp==x]; w=w[::max(1,len(w)//30)] if len(w) else ((L2[x]+H2[x])/2)[None]
        g[g==x]=min(tb,key=lambda e:np.median(e[1].query(w)[0]))[0]
    u,g=np.unique(g,return_inverse=True); K=len(u)
    if K<2: return i,None
    gp=g[ps]; pts=[s[gp==x] for x in range(K)]; pts=[p if len(p) else ((lo[g==x].min(0)+hi[g==x].max(0))/2)[None] for x,p in enumerate(pts)]
    ax={}; 
    for x in range(K):
        js=[j for j in np.where(g==x)[0] if int(j) in axis]
        if js: ax[x]=axis[int(js[0])]
    C=list(AX)
    for d in ax.values():
        for e in (d,-d):
            if all(e@c<.995 for c in C) and len(C)<18: C.append(np.array(e,float)/np.linalg.norm(e))
    big0=int(np.argmax([np.prod(p.max(0)-p.min(0)+1) for p in pts])); cells=[]
    for d in C:
        d,a1,a2=frame(d); c0=np.array([(s@a1).min(),(s@a2).min()])-h; hc=h*1.5; W=int(max(np.ptp(s@a1),np.ptp(s@a2))/hc)+3; mn=np.full((K,W*W),np.inf,np.float32); mx=np.full((K,W*W),-np.inf,np.float32) if K*W*W<4e7 else None
        if mx is None: return i,None
        for x in range(K):
            p=pts[x]; ci=(((p@a1)-c0[0])/hc).astype(int)*W+(((p@a2)-c0[1])/hc).astype(int); z=(p@d).astype(np.float32); np.minimum.at(mn[x],ci,z); np.maximum.at(mx[x],ci,z)
        B=np.zeros((K,K),np.float32)
        for x in range(K):
            o=np.isfinite(mn[x]); no=o.sum(); B[x]=((mx[:,o]-mn[x][o])>max(1.2,h*1.3)).sum(1)/no
        np.fill_diagonal(B,0); cells.append(B)
    left=set(range(K)); out=[]; stage=0; D={}
    while len(left)>1 and stage<14:
        l=sorted(left); free=[]
        for x in l:
            if x==big0: continue
            cs=[]
            for c,B in enumerate(cells):
                cost=float(B[x,l].sum()); 
                if x in ax: cost-= .5*max(0,float(C[c]@ax[x])**3)
                o=pts[x].mean(0)-pts[big0].mean(0); cost-=.12*float(C[c]@o)/(np.linalg.norm(o)+1)
                cs.append((cost,c))
            c=min(cs); real=float(cells[c[1]][x,l].sum())
            if real<.12: free.append((x,c[1]))
        if not free: break
        for x,c in free: left.discard(x); D[x]=(c,stage)
        stage+=1
    st=[x for x in left if x!=big0]                          # still caught: leave these with the main piece
    for x in st: g[g==x]=big0
    if not D: return i,None
    ctr=(lo+hi)/2; pl=[]
    for x,(c,sg) in sorted(D.items(),key=lambda e:e[1][1]):
        pl.append([C[c].round(3).tolist(),int(sg),float(np.ptp(pts[x]@C[c])),[ctr[j].round().astype(int).tolist()+[int(round(float(np.linalg.norm(sz[j]))))] for j in np.where(g==x)[0]],bool(x in ax)])
    return i,dict(k=int(k),n=len(D)+1,stuck=len(st),p=pl)
def compact(out):
    # The page reads this short form: direction, stage, travel, axis flag,
    # then x, y, z and size of each piece in one flat list.
    num=lambda v:int(round(v)) if abs(v-round(v))<1e-9 else round(v,2)
    return {k:[[[num(round(c,2)) for c in d],st,int(round(run)),int(ax),[v for box in boxes for v in box]]
               for d,st,run,boxes,ax in r['p']] for k,r in out.items()}
if __name__=='__main__':
    t0=time.time(); only=[i for i in range(n) if not SKIP.search(meta[i]['part'])]
    with Pool(motion_jobs(8)) as po: res=dict(po.imap_unordered(work,sorted(only,key=lambda i:-(to[i+1]-to[i])),chunksize=2))
    out={pid[i]:r for i,r in res.items() if r}; short=compact(out); json.dump(short,open('pieces.json','w'),separators=(',',':')); s=len(json.dumps(short))
    print(round(time.time()-t0),'s; parts that come apart',len(out),'of',len(only),'; pieces',sum(r['n'] for r in out.values()),'; stuck',sum(r['stuck'] for r in out.values()),'; size',s)
    for k in('Battery L','Battery','Alternator','A/C compressor','Water pump','Front brake caliper L','Starter motor','Throttle body','Front door trim board L','Front seat cushion L','Brake master cylinder and booster','Front wheel and tire L','Radiator'):
        r=out.get(k); print(k,r and (r['k'],r['n'],r['stuck'],[(p[0],p[1],round(p[2]),len(p[3]),p[4]) for p in r['p'][:6]]))
