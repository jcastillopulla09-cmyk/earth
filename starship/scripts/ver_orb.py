"""Prueba de orbita: elementos vo6/vo7/vo8 sobre el fondo de la Tierra."""
import sys,os; sys.path.insert(0,'scripts'); os.environ['PQ']='1'
import p2_comp as G; sys.modules['p2_comp']=G; from p2_comp import *; import p2_esc as S; T=[]
for n,C,t,ex,k in(('vo6',Q.cam_s6(18.4),18.4,.36,1.35),('vo7',Q.cam_s7(20.9),20.96,.34,1.),('vo8',Q.cam_s8(25.),25.,.36,1.35)):
    im=S.fondo(C,t,'s'+n[2],1.,13. if n=='vo7' else 4.); el=X(n,(W,H)).copy(); el[...,:3]*=k; im=over(im,el); im=S.tanque(im,C,t) if n=='vo8' and len(sys.argv)>1 else im; I=revela(t,im,dict(expo=1.04,con=.10,streak=.2)); T.append(cv2.resize(grade(I,1.,grain=.0,seed=1),(620,1102),interpolation=cv2.INTER_AREA))
cv2.imwrite('out/v_.jpg',np.hstack(T),[1,93])
