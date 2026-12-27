import json,csv
L=json.load(open('out/clash_fit.json')); old={}
for r in csv.DictReader(open('model/clashes.csv',encoding='utf-8-sig')): old[frozenset((r['part_a'],r['part_b']))]=r['status']
f=lambda d:'touching or pressed together, under 4 mm' if d<4 else 'overlap of 4 mm or more: seam still to be refined'
with open('model/clashes.csv','w',encoding='utf-8-sig',newline='') as h:
    w=csv.writer(h); w.writerow('overlap_mm_estimate,part_a,part_b,crossing_triangle_pairs,size_of_area_mm,x_back_mm,y_left_mm,z_up_mm,status'.split(','))
    for d,a,b,n,s,p in L: o=old.get(frozenset((a,b)),''); w.writerow([d,a,b,n,s,*p,o if o.startswith('position') else f(d)])
print(len(L), sorted(set(old.values())))
