"""Revela un EXR de prueba: ver1.py salida.jpg expo escala archivo..."""
import sys; sys.path.insert(0,'scripts'); import numpy as np,cv2; from fx2 import *; from comp import rexr,grade
o,e,k=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); T=[]
for f in sys.argv[4:]:
    f,*r=f.split('@'); a=rexr(f)[...,:3]
    if r: x0,y0,x1,y1=(float(v) for v in r[0].split(',')); h,w=a.shape[:2]; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    im=grade(np.ascontiguousarray(np.float32(a))*e,1.,grain=0,seed=1); T.append(cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC))
h=min(t.shape[0] for t in T); cv2.imwrite(o,np.hstack([cv2.resize(t,(round(t.shape[1]*h/t.shape[0]),h)) for t in T]),[1,93])
