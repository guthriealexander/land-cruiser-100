import sys,re
a=sys.argv[sys.argv.index('--')+1:]; n,e=a[2].split(':',1); ct,f=e.rsplit(':',1); c,t=[tuple(float(q) for q in p.split(',')) for p in ct.split('>')]
SRC=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/') + '/src/shot.py'); sys.argv=sys.argv[:sys.argv.index('--')+1]+[a[0]+'_',n,'1000','760','20','^(?!.*\\|(a$|a\\.|'+a[1]+'))' if a[1] else '']
s=open(SRC,encoding='utf-8').read(); s=s.replace("\nimport re\n","\nV.update({k: tuple((q[1]/1000, q[0]/1000, q[2]/1000) for q in (a, b))+(f,) for k, (a, b, f) in C.items()})\nimport re\n",1); C={n:(c,t,float(f))}
exec(compile(s,SRC,'exec'),dict(globals(),__file__=SRC))
