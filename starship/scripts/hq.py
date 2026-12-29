import sys; sys.path.insert(0,'scripts'); from fx2 import *
# hq.py salida "a+b+c" ... : apila elementos (premultiplicados) y revela
r=[]; h=int(sys.argv[2])
for g in sys.argv[3:]:
    im=None
    for f in g.split('+'):
        a=rexr(f'cache/e2q/{f}.exr'); k=1
        if im is None: im=np.zeros(a.shape[:2]+(3,),np.float32)+np.float32([.12,.20,.34])
        if a.shape[:2]!=im.shape[:2]: a=cv2.resize(a,im.shape[1::-1])
        im=over(im,a) if not f.startswith(('f_','a_f_','g_coh_f','m_cal')) else im*.55+a[...,:3]
    l=im.mean(2,keepdims=True); im=np.maximum(l+(im-l)*1.18,0); im=cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA); r.append(grade(im,grain=0))
cv2.imwrite(sys.argv[1],np.hstack(r),[1,92])
