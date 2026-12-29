import sys; sys.path.insert(0,'scripts'); from fx2 import *; import plan as P, sims, time
C0=P.cam_t(); k=.58*.4; c=C0.pr((0,0,60)); out=[]
y=np.linspace(0,1,768)[:,None,None]; 
for fr in(55,85,118):
    C=C0.crop(c[0]+40-216/k,c[1]-384/k,432,768,k); bg=np.broadcast_to(np.float32([.30,.46,.76])*(1-y)+np.float32([.85,.95,1.05])*y,(768,432,3)).astype(np.float32).copy(); hy=int(C.pr((0,3000,0))[1]); bg[hy:]=np.float32([.16,.19,.06])
    d,v=sims.load('lanz',fr); t=fr/30; h=4.6*max(0,t-2.35)**2; zb=14+h; L=[(0,0,zb-3-(j+.4)*8,2.5,*(np.float32([1,.62,.34])*52000/4)) for j in range(4) if zb-3-(j+.4)*8>-10]
    q=time.time(); nn,dx,o=sims.META['lanz']; s=volume(d,v,dx,o,C,sun=P.sv(33,-112),sun_c=(2.55,2.38,2.12),sky=(.46,.56,.76),ground=(.20,.21,.15),sigma=.42,ero=.55,ns=.30,phase=(t/1.2)%1,period=1.2,lights=L); print(fr,round(time.time()-q,2),d.max(),np.percentile(s[...,1][s[...,3]>.9],[5,50,95]) if (s[...,3]>.9).any() else 0)
    im=over(bg,s); e=[(0,0,zb)]; out.append(grade(sat(im,1.13) if 0 else glare(im,k=.045,th=1.9),.9,grain=.006))
cv2.imwrite('out/v.jpg',np.hstack(out))
