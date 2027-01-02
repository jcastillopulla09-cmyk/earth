import sys,os; sys.path.insert(0,'scripts'); import p2_comp as G; sys.modules['p2_comp']=G; from p2_comp import *
nit=lambda a:float(cv2.Laplacian((np.clip(a[...,:3].mean(2),0,1)**.45).astype(np.float32),cv2.CV_32F).std())*1000
for f in range(477,486): print(f,'real' if (f-477)%2==0 else 'interp',round(nit(entre('s6',f/30,477,2,(W,H))),2),flush=True)
