import sys,os; sys.path.insert(0,'scripts'); import p2_comp as G; sys.modules['p2_comp']=G; from p2_comp import *; import p2_esc as S
t=20.9; im=S.fondo(Q.cam_s7(t),t,'s7',1.,13.); im=over(im,X('s7_0627',(W,H))); I=revela(t,im,dict(expo=1.06,con=.12,streak=.3)); cv2.imwrite('out/v_.jpg',grade(I,1.,grain=.008,seed=1),[1,93])
