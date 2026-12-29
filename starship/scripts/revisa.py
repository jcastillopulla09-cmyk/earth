"""Control de tramos: brillo por cuadro, saltos y hoja de contacto. Uso: revisa.py a b salida.jpg [paso]"""
import sys,glob,cv2,numpy as np
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; st=int(sys.argv[4]) if len(sys.argv)>4 else 10; F=[];m=[];hf=[];n=0;prev=None
for f in sorted(glob.glob('cache/v2_[0-9][0-9][0-9][0-9].mp4')):
    i=int(f[-8:-4])
    if i<a-29 or i>=b: continue
    c=cv2.VideoCapture(f)
    while 1:
        k,x=c.read()
        if not k: break
        if a<=i<b:
            y=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA); m.append((i,y.mean())); d=0 if prev is None else np.abs(y.astype(float)-prev).mean(); hf.append(d); prev=y.astype(float)
            if (i-a)%st==0: F.append(cv2.putText(y.copy(),f'{i/30:.2f}',(6,16),0,.45,(0,255,255),1,cv2.LINE_AA))
        i+=1
v=np.array([q[1] for q in m]); d=np.abs(np.diff(v)); hf=np.array(hf[1:]); print('cuadros',len(m),'| saltos de brillo >6:',[(round(m[i+1][0]/30,2),round(float(d[i]),1)) for i in np.where(d>6)[0]][:14]); dd=np.abs(np.diff(v,2)); print('parpadeo (2a dif) mediana',np.median(dd).round(2),'p99',np.percentile(dd,99).round(2),'| cambio medio',np.median(hf).round(2),'picos',[(round(m[i+1][0]/30,2),round(float(hf[i]),1)) for i in np.where(hf>np.median(hf)*5+4)[0]][:12])
k=10; F+= [np.zeros_like(F[0])]*((-len(F))%k); cv2.imwrite(o,np.vstack([np.hstack(F[i:i+k]) for i in range(0,len(F),k)]),[1,88])
