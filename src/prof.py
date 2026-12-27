"""top outline: model minus Toyota side drawing, in mm on the centre plane. python prof.py outdir refdir"""
import cv2, numpy as np, sys
o, r = sys.argv[1:3]; im = cv2.imread(f'{o}/id_side.png').astype(int).sum(2) > 40; ref = cv2.imread(f'{r}/side.png', 0); H, W = ref.shape
a = [np.nonzero(im[:, x*2])[0].min()/2 if im[:, x*2].any() else np.nan for x in range(W)]; b = [np.nonzero(ref[:, x] > 127)[0].min()+1 if (ref[:, x] > 127).any() else np.nan for x in range(W)]; S = 2850/896*1.0617
print('px  x_mm  drawing_z  model_z  model-drawing');
for x in list(range(45, 640, 25))+list(range(1300, 1462, 10)):
    if a[x] == a[x] and b[x] == b[x]: print(x, round(1150.5+(x-612.7)*S), round(995.5+(257-b[x])*S), round(995.5+(257-a[x])*S), round((b[x]-a[x])*S))
