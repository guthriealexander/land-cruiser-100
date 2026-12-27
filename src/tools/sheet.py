import cv2,sys,numpy as np
a=[cv2.imread(p) for p in sys.argv[2:]]; a=[x if x.shape==a[0].shape else cv2.resize(x,a[0].shape[1::-1]) for x in a]; a+=[np.zeros_like(a[0])]*(len(a)%2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(a[i:i+2]) for i in range(0,len(a),2)]))
