"""Fluidez de un tramo ya compuesto: desplazamiento cuadro a cuadro por franjas, cuadros repetidos y grano. Uso: p2_fluidez.py archivo.mp4..."""
import sys,cv2,numpy as np
for fn in sys.argv[1:]:
    c=cv2.VideoCapture(fn); F=[]
    while True:
        ok,f=c.read()
        if not ok: break
        F.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32))
    d=np.array([np.abs(F[i+1]-F[i]).mean() for i in range(len(F)-1)]); print(fn[-8:-4],len(F),'cambio min/med/max',d.min().round(2),np.median(d).round(2),d.max().round(2),end=' | ')
    for nm,a,b in(('cielo',60,200),('medio',900,1200),('suelo',1560,1900)):
        w=cv2.createHanningWindow((1080,b-a),cv2.CV_32F); p=np.array([cv2.phaseCorrelate(F[i][a:b],F[i+1][a:b],w)[0] for i in range(len(F)-1)]); acc=np.abs(np.diff(p,axis=0)); print(nm,'mov',np.abs(p).max().round(2),'tiron p90',np.percentile(acc,90).round(2),end=' | ')
    g=[float(np.median(np.abs((f:=F[k][40:200,60:1020])-cv2.GaussianBlur(f,(0,0),1.5)))) for k in(5,20)]; print('grano',np.round(g,2))
