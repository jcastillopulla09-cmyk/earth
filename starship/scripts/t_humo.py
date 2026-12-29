import sys; sys.path.insert(0,'scripts'); from fx2 import *; import time
S=Sim((192,320,112),1.4,(-134,-224,0)); t=time.time()
rng=np.random.default_rng(1)
for i in range(110):
    e=min(1,i/14); src=[]
    for s in(-1,1): src.append([0,s*19,3.5,8,6,4,0,s*(48+22*np.sin(i*.9+s)),12+6*np.sin(i*.37+s*2),7.*e,1.*e,9,.55,s*3+5])
    S.step(1/30,src,buoy=15,conf=.35,wind=(2,1))
    if i in(35,70,109): np.savez(f'cache/t_{i}.npz',*S.dump()); print(i,round(time.time()-t,1),S.dump()[0].max(),flush=True)
