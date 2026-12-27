import sys,json; sys.path.insert(0,sys.argv[sys.argv.index('--')+1]); P=sys.argv[sys.argv.index('--')+2]+'/'
import lc_wiring as W, lc_cooling as C
json.dump({k:[float(x) for x in v] for k,v in W.N.items()},open(P+'places.json','w'))
f=lambda v:[float(x) for x in v]
json.dump({'OUT':f(C.OUT),'INL':f(C.INL),'JF':float(C.JF),'JR':float(C.JR),'JZ':float(C.JZ),'PZ':float(C.PZ),'EX':[float(C.EX(330)),float(C.EX(345))]},open(P+'coo_ends.json','w')); print('ENDS ok')
