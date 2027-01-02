"""Cuadros compuestos tolerando elementos en curso: usa el cuadro mas cercano ya renderizado. ver_c.py alto t1 t2... -> out/v_.jpg"""
import sys,os,re,glob; sys.path.insert(0,'scripts'); import p2_comp as G; sys.modules['p2_comp']=G; X0=G.X
def X(n,sz,*a):
    m=re.fullmatch(r'(.+_)(\d{4})',n)
    if m and not os.path.exists(f'cache/p2/{n}.exr'):
        L=[int(f[-8:-4]) for f in glob.glob(f'cache/p2/{m[1]}[0-9][0-9][0-9][0-9].exr')]
        if L: k=min(L,key=lambda v:abs(v-int(m[2]))); print('falta',n,'->',k); n=f'{m[1]}{k:04d}'
    pv=os.environ.get('PREVIA')                                            # PREVIA=dir: usa placas de prueba reescaladas
    if pv and os.path.exists(f'{pv}/{n}.exr'): a_=G.rexr(f'{pv}/{n}.exr'); return __import__('cv2').resize(a_,sz,interpolation=__import__('cv2').INTER_CUBIC) if a_.shape[1]!=sz[0] else a_
    if pv and not os.path.exists(f'cache/p2/{n}.exr'): return __import__('numpy').zeros((sz[1],sz[0],4),'float32')
    return X0(n,sz,*a)
G.X=X; import p2_esc,p2_fin; p2_esc.X=X; p2_fin.X=X
import cv2,numpy as np; h=int(sys.argv[1]); T=[]
for t in sys.argv[2:]: im=G.cuadro(float(t)); cv2.imwrite(f'out/p_{float(t):05.2f}.jpg',im,[1,93]); T.append(cv2.resize(im,(round(1080*h/1920),h),interpolation=cv2.INTER_AREA))
cv2.imwrite('out/v_.jpg',np.hstack(T),[1,93])
