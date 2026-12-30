import numpy as np, json, re, collections, os

def motion_jobs(default):
    return max(1,min(default,int(os.environ.get('LC_MOTION_JOBS',default))))

from scipy.spatial import ConvexHull, QhullError, cKDTree
from pathlib import Path
R=Path(__file__).resolve().parents[2].joinpath('page').as_posix()+'/'
def load():
    Z=np.load('parts.npz'); V=Z['V'][:,[1,0,2]].astype(np.float32); T=Z['T']; vo=Z['vo']; to=Z['to']; meta=json.loads(str(Z['meta']))
    pid=[m['part']+({'left':' L','right':' R'}.get(m.get('side',''),'')) for m in meta]
    return Z,V,T,vo,to,meta,pid
def sample(v,t,h,cap=400000):
    """points on the triangles, about one per h x h"""
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; ar=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1); k=np.ceil(ar/(h*h)*1.6).astype(int); s=k.sum()
    if s>cap: k=np.ceil(k*(cap/s)).astype(int)
    i=np.repeat(np.arange(len(t)),k); r=np.random.default_rng(1).random((len(i),2)); m=r.sum(1)>1; r[m]=1-r[m]
    p=a[i]+(b-a)[i]*r[:,:1]+(c-a)[i]*r[:,1:]; w=v[np.unique(t)]
    return np.concatenate([p,w]).astype(np.float32), i
def frame(d):
    d=np.asarray(d,float); d=d/np.linalg.norm(d); u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); return d,u,np.cross(d,u)
