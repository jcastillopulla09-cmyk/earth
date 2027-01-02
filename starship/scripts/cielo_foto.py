"""Cielo fotografiado (Poly Haven kloppenheim_06_puresky, CC0): recorte en alta para el fondo y mapa de 4K para iluminar."""
import numpy as np,math,cv2,os
R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=R0+'/cache/cielo/'; SOL=40.7; _c={}
def preparar(n='kloppenheim_06_puresky',a0=-95.,a1=75.,e0=-4.,e1=34.):
    """Guarda el recorte (azimut de la foto a0..a1, elevacion e0..e1) y el mapa de luz con el sol limitado."""
    import OpenEXR
    a=list(OpenEXR.File(D+n+'.exr').parts[0].channels.values())[0].pixels[...,:3].astype(np.float32); H,W=a.shape[:2]; k=W/360; x0,x1=int((a0+180)*k),int((a1+180)*k); y0,y1=int((90-e1)*k),int((90-e0)*k); np.save(D+'recorte.npy',a[y0:y1,x0:x1].astype(np.float16)); np.save(D+'recorte_meta.npy',np.array([a0,e1,k])); b=cv2.resize(a,(4096,2048),interpolation=cv2.INTER_AREA); b=np.minimum(b,14.); h=1024; b[h:]=b[h-60:h].mean((0,1))*.16; cv2.imwrite(D+'luz.hdr',b[...,::-1].copy()); print(a[y0:y1,x0:x1].shape)
def _l():
    if 'f' not in _c: _c['f']=np.load(D+'recorte.npy').astype(np.float32); _c['m']=np.load(D+'recorte_meta.npy')
    return _c['f'],_c['m']
def horizonte(az_sol,frente=0.,ancho=14.):
    """Color medio del cielo junto al horizonte en la direccion de la vista (para la bruma)."""
    f,(a0,e1,k)=_l(); x=(SOL-az_sol+frente-a0)*k; y=e1*k; return f[int(y-2.5*k):int(y-.6*k),int(x-ancho*k):int(x+ancho*k)].mean((0,1))
def fondo(C,frente,az_sol,zoom=1.,e_ref=0.,x_ref=None):
    """Cielo visto por la camara C. frente: direccion horizontal unitaria que mide los azimuts; az_sol: grados del sol a la derecha.
    zoom<1 muestra mas cielo que el angulo real de la lente (para teleobjetivos), anclado en el horizonte."""
    f,(a0,e1,k)=_l(); Y,X=np.mgrid[0:C.H,0:C.W].astype(np.float32); d=((X-C.cx)/C.F)[...,None]*np.float32(C.r)-((Y-C.cy)/C.F)[...,None]*np.float32(C.u)+np.float32(C.f); a=math.atan2(frente[1],frente[0]); az=np.degrees(a-np.arctan2(d[...,1],d[...,0])); az=(az+180)%360-180; el=np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])))
    c=0. if x_ref is None else x_ref; az,el=(az-c)/zoom+c,(el-e_ref)/zoom+e_ref; mx=np.float32((SOL-az_sol+az-a0)*k); my=np.float32((e1-el)*k); return cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__': preparar()
