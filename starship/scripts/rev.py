import sys,os; sys.path.insert(0,'scripts'); from fx2 import *
# rev.py salida alto exr... : revela EXR con AgX sobre gris azulado
o=sys.argv[1]; h=int(sys.argv[2]); r=[]
for f in sys.argv[3:]:
    a=rexr(f); al=a[...,3:4]; b=a[...,:3]; b=b+(1-al)*np.float32([.12,.20,.34]); l=b.mean(2,keepdims=True); b=np.maximum(l+(b-l)*1.18,0); b=cv2.resize(b,(int(b.shape[1]*h/b.shape[0]),h),interpolation=cv2.INTER_AREA); r.append(grade(b,grain=0) if b.shape[1]<1500 else b); print(f,a.shape,np.percentile(a[...,1],[5,50,95,99.9]).round(3))
cv2.imwrite(o,np.hstack(r),[1,92])
