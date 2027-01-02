"""Compara elementos de orbita sobre el fondo: ver_el.py escena t ruta.exr... -> out/v_.jpg"""
import sys,os; sys.path.insert(0,'scripts'); import p2_comp as G; sys.modules['p2_comp']=G; from p2_comp import *; import p2_esc as S; from fx2 import rexr
e,t=sys.argv[1],float(sys.argv[2]); C={'s6':Q.cam_s6,'s7':Q.cam_s7,'s8':Q.cam_s8}[e](t); bg=S.fondo(C,t,e,1.,13. if e=='s7' else 2.2); T=[]
for f in sys.argv[3:]: el=cv2.resize(rexr(f),(W,H),interpolation=cv2.INTER_CUBIC); el[...,:3]*=1. if e=='s7' else 1.35; T.append(cv2.resize(grade(revela(t,over(bg,np.clip(el,0,None)),dict(tono='orbita',expo=1.06,con=.12,streak=.08)),1.,grain=.008,seed=1),(844,1500),interpolation=cv2.INTER_AREA))
cv2.imwrite('out/v_.jpg',np.hstack(T),[1,93])
