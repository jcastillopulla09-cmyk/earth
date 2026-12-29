import sys; sys.path.insert(0,'scripts'); from fx2 import *; import plan as P,time
out=[]; sun=P.sv(33,-112)
def bg(c): 
    y=np.linspace(0,1,c.H)[:,None,None]; return f32(np.broadcast_to(np.float32([.10,.22,.50])*(1-y)+np.float32([.22,.36,.62])*y,(c.H,c.W,3)))
for t,k in((11.6,.35),(12.3,.35),(12.8,.35)):
    c=P.cam_b3(t).scaled(k); q=time.time(); v=clouds(c,1130,1330,.44,.030,1/55.,(40,20),7,sun,(1.5,1.42,1.3),(.55,.66,.85),(.4,.42,.42),reach=6000); print(t,round(time.time()-q,1),v[...,3].mean()); out.append(grade(over(bg(c),v),grain=.004))
c=P.cam_g1(38.).scaled(.35); q=time.time(); c.c=np.array([0,0,0.]); v=clouds(c,1800,2200,.47,.010,1/170.,(400,20),22,sun,(1.5,1.42,1.3),(.55,.66,.85),(.3,.36,.42),reach=9000); print('g1',round(time.time()-q,1),v[...,3].mean()); out.append(grade(over(bg(c),v),grain=.004))
cv2.imwrite('out/v.jpg',np.hstack(out))
