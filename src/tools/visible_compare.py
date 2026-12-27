"""visible pixels per part, before and after"""
import json,glob,sys,collections
def T(t):
    d=collections.Counter()
    for f in glob.glob(f'{sys.argv[1]}/pk/{t}?.json'):
        for k,v in json.load(open(f)).items(): d[k.split('|')[0]]+=sum(x[2] for x in v)
    return d
a,b=T(sys.argv[2]),T(sys.argv[3]); print('parts seen',len(a),'->',len(b))
for k in sorted(set(a)|set(b),key=lambda k:-abs(a[k]-b[k])):
    if abs(a[k]-b[k])>max(150,.04*a[k]): print(f'  {k:46s} {a[k]:8d} -> {b[k]:8d}')
