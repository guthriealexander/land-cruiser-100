import sys,json; sys.path.insert(0,sys.argv[sys.argv.index('--')+1]); P=sys.argv[sys.argv.index('--')+2]+'/'
import lc_wiring as W, lc_cooling as C
json.dump(W.installed.viewer_places(W),open(P+'places.json','w'))
json.dump(C.installed_ends(),open(P+'coo_ends.json','w')); print('ENDS ok')
