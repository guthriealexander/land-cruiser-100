import sys,json; sys.path.insert(0,(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/') + '/src'))
import lc_drive as D, numpy as np
r=lambda v:[round(float(x),3) for x in v]; o={}
o['O']=r(D.T0.o); o['D']=r(D.T0.d/np.linalg.norm(D.T0.d))
for k in D.PG:
    pl=D.planets(k); o[k]=[[n,T,r(D.T0.p(D.PG[k][4],d,w))] for n,T,d,w,ph in pl[0]]
for n in ('TI','TO','CI'): a=getattr(D,n); o[n]=[r(a.o),r(a.d)]
for n in ('FD','NA','NB','RD','RA_','RB_'):
    if hasattr(D,n): o[n]=r(getattr(D,n))
import lc_rig as R; o['H']={k:r(R.HP[k]) for k in ('pt','pd','cvi','cvo')}
print('GG',json.dumps(o))
