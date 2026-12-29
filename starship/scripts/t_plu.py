import sys; sys.path.insert(0,'scripts'); from fx2 import *; import plan as P, time
out=[]
def bgsky(H,W,a=(.12,.24,.52),b=(.45,.55,.70)): y=np.linspace(0,1,H)[:,None,None]; return f32(np.broadcast_to(np.float32(a)*(1-y)+np.float32(b)*y,(H,W,3)))
rng=np.random.default_rng(3)
# propulsor 33 motores en ascenso
def ring(n,r,ph=0): a=np.arange(n)/n*2*np.pi+ph; return np.stack([r*np.cos(a),r*np.sin(a),0*a],1)
E33=np.concatenate([ring(3,.95,1.57),ring(10,2.55),ring(20,4.05)])
c=P.cam_b3(12.).scaled(.4); z=P.asc(12.)['z']; ax=(-.07,0,-1)
pl=[[*(e+[0,0,z]),*ax,.62,95,2.2,0,rng.random()*9,1.4,1,1,1,1] for e in E33]+[[0,0,z-2,*ax,4.6,250,.9,2,3,1.1,0,1.1,.95,.8]]
t=time.time(); im=plumes(pl,c,1.,out=bgsky(c.H,c.W)); print('33',time.time()-t); im=over(im,cv2.resize(rexr('cache/e2q/asc_0384.exr'),(c.W,c.H))); out.append(grade(glare(im,k=.05),grain=.01))
# nave 3 motores
c=P.cam_g1(40.).scaled(.4); p=P.belly(40.); a=np.radians(p['ang']); ax=np.array([-np.sin(a),0,-np.cos(a)]); q0=ax*24
pl=[[*(q0+e),*ax,.62,46,3.0,0,k*3.1,1.7,1,1,1,1] for k,e in enumerate(ring(3,.98,1.57))]
t=time.time(); im=plumes(pl,c,1.,out=bgsky(c.H,c.W)); print('3',time.time()-t); im=over(im,cv2.resize(rexr('cache/e2q/vol_1209.exr'),(c.W,c.H))); out.append(grade(glare(im,k=.05),grain=.01))
# vacio
c=P.cam_c(14.6).scaled(.4); 
pl=[[*(e+[0,0,73]),0,0,-1,(.62 if k<3 else 1.16),60,1.2,1,k*2.,6.,0,1,1,1] for k,e in enumerate(np.concatenate([ring(3,.98,1.57),ring(3,2.85,2.6)]))]
im=plumes(pl,c,1.,out=np.zeros((c.H,c.W,3),np.float32)); out.append(grade(glare(im,k=.05),grain=.01))
cv2.imwrite('out/v.jpg',np.hstack(out))
