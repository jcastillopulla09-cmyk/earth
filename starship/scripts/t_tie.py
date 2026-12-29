import sys; sys.path.insert(0,'scripts'); from fx2 import *; import plan as P,time
out=[]
for nm,cf,ts,U,sn,alt,px,py,hd in(('C',P.cam_c,(13.5,16.5),-P.DN_C,P.SUN_C,72,.60,.33,100),('E',P.cam_e,(27.3,29.,31.6),-P.DN_E,P.SUN_E,215,.62,.30,200)):
    print(nm,'elev sol',np.degrees(np.arcsin(np.dot(nrm(U),nrm(sn)))))
    f0=cf(sum(ts)/len(ts)).f
    for t in ts:
        c=earth_cam(cf(t).scaled(.4),U,alt); a=earth_axes(U,f0,px,py,hd,adv=20*(t-27)); q=time.time(); im=earth(c,sn,*a); q=time.time()-q; im=im*np.float32([1,1,1])
        try: el=cv2.resize(rexr(f"cache/e2q/orb_{round(t*30):04d}.exr"),(c.W,c.H))
        except Exception: el=None
        out.append(grade(glare(im,k=.04),grain=.004)); print(t,round(q,2),np.percentile(im[...,1],[5,50,95,99.9]).round(3))
cv2.imwrite('out/v.jpg',np.hstack(out))
