"""cmpc.py : new overlaps of the fitted model against the list of the live version"""
import json,csv,re,sys
R=json.load(open('../out/clash_fit.json')); L=list(csv.reader(open('../model/clashes.csv',encoding='utf-8-sig'))); h=L[0]; print('live columns',h)
nm=[i for i,c in enumerate(h) if 'part' in c.lower()][:2]; live={frozenset((r[nm[0]],r[nm[1]])) for r in L[1:]}
new=[r for r in R if frozenset(r[1:3]) not in live]; print('pairs',len(R),'live',len(live),'new',len(new),'of 12 mm or more',sum(r[0]>=12 for r in R))
print('ALL >=5 mm'); [print(' ','NEW ' if r in new else '    ',r[0],r[1],'|',r[2],r[5]) for r in R if r[0]>=5]
print('NEW 1.5 to 5 mm'); [print('  ',r[0],r[1],'|',r[2],r[5]) for r in new if 1.5<=r[0]<5]
