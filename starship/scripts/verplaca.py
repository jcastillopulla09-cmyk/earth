"""verplaca.py salida exp capa.exr ... : apila placas y las pasa a pantalla con una curva simple."""
import sys,numpy as np,cv2,OpenEXR
def L(p): 
    a=OpenEXR.File(p).channels(); a=a.get('RGBA') or a.get('RGB') or list(a.values())[0]; return np.asarray(a.pixels,np.float32)
D={'q':'cache/e2q/','e':'cache/e2/','p':'cache/p2/','t':'cache/p2q/'}[sys.argv[1][0]]; out,ex=sys.argv[2],float(sys.argv[3]); B=None
for n in sys.argv[4:]:
    a=L(D+n+'.exr'); 
    if B is None: B=a[...,:3].copy(); H,W=B.shape[:2]; continue
    if a.shape[:2]!=(H,W): print(n,a.shape); continue
    B=a[...,:3]+B*(1-a[...,3:4])
x=np.clip(B*ex,0,None); x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2); cv2.imwrite(out,(x[...,::-1]*255).astype(np.uint8)); print(B.shape,B.mean((0,1)))
