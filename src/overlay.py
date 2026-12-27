"""compare model edges with Toyota's side drawing. python overlay.py outdir refdir"""
import cv2, numpy as np, sys
o, r = sys.argv[1:3]; im = cv2.imread(f'{o}/id_side.png').astype(int); ref = cv2.imread(f'{r}/side.png', 0); H, W = ref.shape
def edges(im): e = np.zeros(im.shape[:2], bool); e[:, 1:] |= np.abs(im[:, 1:]-im[:, :-1]).sum(2) > 6; e[1:] |= np.abs(im[1:]-im[:-1]).sum(2) > 6; return e
E = edges(im); R = cv2.resize(ref, (W*2, H*2), interpolation=cv2.INTER_NEAREST) > 127
thick = cv2.erode(R.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; thick = thick if thick.sum() > 2000 else R
sil = (im.sum(2) > 40).astype(np.uint8); flood = np.zeros((H*2+2, W*2+2), np.uint8); bg = (R*255).astype(np.uint8); cv2.floodFill(bg, flood, (2, 2), 128); refsil = (bg != 128).astype(np.uint8)
ct = lambda m: [c[:, 0] for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if len(c) > 400]
mm = 2850/(1147-251)/2; D = cv2.distanceTransform((~E).astype(np.uint8), cv2.DIST_L2, 5)*mm; y, x = np.nonzero(thick); d = D[y, x]
print('all drawing lines -> nearest model edge, mm: median %.1f  p75 %.1f  p90 %.1f' % tuple(np.percentile(d, [50, 75, 90])))
cm = np.zeros((H*2, W*2), np.uint8); [cv2.polylines(cm, [c.astype(np.int32)], True, 1) for c in ct(sil)]; Dc = cv2.distanceTransform(1-cm, cv2.DIST_L2, 5)*mm
q = np.vstack(ct(refsil)); q = q[(q[:, 0] > 2) & (q[:, 0] < W*2-3) & (q[:, 1] > 2) & (q[:, 1] < H*2-3)]; dc = Dc[q[:, 1], q[:, 0]]; top = lambda m: np.array([np.nonzero(m[:, x])[0].min() if m[:, x].any() else -1 for x in range(0, W*2, 2)]); a, b = top(sil), top(refsil); k = np.r_[45:625, 1300:1425]; e = np.abs(a[k]-b[k])*mm*1.0617; print('top outline (hood, windshield, tail), mm: median %.1f  p90 %.1f  max %.1f' % (*np.percentile(e, [50, 90]), e.max()))
for n, a, b, c_, d_ in (('nose',0,110,150,330),('hood',110,430,150,230),('windshield',430,630,20,190),('roof',630,1330,0,40),('tail',1330,1463,20,330),('rear bumper',1290,1463,330,445),('front bumper',0,130,300,445),('mirror',495,555,118,190),('front arch',98,415,285,445),('rear arch',990,1300,295,445),('front door',450,805,30,415),('quarter window',1060,1335,30,190),('tail lamp',1385,1440,220,325),('headlamp',35,110,230,305),('front wheel',130,375,325,574)):
    k = (x >= a*2) & (x < b*2) & (y >= c_*2) & (y < d_*2); print(f'  {n:15s} median {np.median(d[k]):5.1f}  p90 {np.percentile(d[k], 90):5.1f}')
v = np.zeros((H*2, W*2, 3), np.uint8)+18; v[R] = (255, 200, 60); v[E] = (60, 90, 255); v[E & (cv2.dilate(R.astype(np.uint8), np.ones((3, 3))) > 0)] = (255, 255, 255); cv2.imwrite(f'{o}/ov_side.png', v); 
f = cv2.imread(f'{o}/id_front.png').astype(int); a = cv2.imread(f'{r}/front.png', 0)[:, :870]; v = np.zeros(f.shape, np.uint8)+18; v[cv2.resize(a, (f.shape[1], f.shape[0])) > 127] = (255, 200, 60); v[edges(f)] = (60, 90, 255); cv2.imwrite(f'{o}/ov_front.png', v)
f = cv2.imread(f'{o}/id_rear.png').astype(int); a = cv2.imread(f'{r}/rear.png', 0)[:, :877]; v = np.zeros(f.shape, np.uint8)+18; v[cv2.resize(a, (f.shape[1], f.shape[0])) > 127] = (255, 200, 60); v[edges(f)] = (60, 90, 255); cv2.imwrite(f'{o}/ov_rear.png', v)
