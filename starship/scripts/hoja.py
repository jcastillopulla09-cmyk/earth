import sys,cv2,numpy as np
o=[]
for f in sys.argv[2:]:
    a=cv2.imread(f,-1)
    if a.ndim==3 and a.shape[2]==4: k=a[...,3:]/255.; a=(a[...,:3]*k+np.array([90,60,60])*(1-k)).astype(np.uint8)
    h=960; o.append(cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(o))
