import sys,cv2,numpy as np
# v.py salida alto img...  -> tira horizontal
h=int(sys.argv[2]); r=[]
for f in sys.argv[3:]:
    a=cv2.imread(f); r.append(cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(r),[1,92])
