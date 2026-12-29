import sys; sys.path.insert(0,'scripts'); from fx2 import *; import plan as P, sims, time
C0=P.cam_t(); k=.58*.5; c=C0.pr((0,0,28)); out=[]; W_,H_=540,330; fr=118; d,v=sims.load('lanz',fr); t=fr/30; h=4.6*max(0,t-2.35)**2; zb=14+h; nn,dx,o=sims.META['lanz']
for ns,ero,wp,sg,sc,sk in((.11,1.0,7.,.42,2.1,.62),(.075,1.05,9.,.42,2.1,.62),(.11,.9,9.,.8,2.4,.55)):
    C=C0.crop(c[0]+40-W_/2/k,c[1]-H_/2/k,W_,H_,k); y=np.linspace(0,1,H_)[:,None,None]; bg=np.broadcast_to(np.float32([.55,.7,.95])*(1-y)+np.float32([.85,.95,1.05])*y,(H_,W_,3)).astype(np.float32).copy(); hy=int(C.pr((0,3000,0))[1]); bg[hy:]=np.float32([.16,.19,.06])
    L=[(0,0,zb-3-(j+.4)*8,2.5,*(np.float32([1,.62,.34])*9000/4)) for j in range(4) if zb-3-(j+.4)*8>-10]
    s=volume(d,v,dx,o,C,sun=P.sv(33,-112),sun_c=tuple(np.float32([1.,.93,.82])*sc),sky=tuple(np.float32([.42,.54,.78])*sk),ground=(.14,.15,.11),sigma=sg,ero=ero,ns=ns,warp=wp,phase=(t/1.2)%1,period=1.2,lights=L); im=over(bg,s); im=cv2.resize(im,(1080,660),interpolation=cv2.INTER_CUBIC); out.append(grade(glare(im,k=.045,th=1.9),.9,grain=.008))
cv2.imwrite('out/v.jpg',np.vstack(out))
