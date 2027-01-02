"""Profundidad de campo en lineal: desenfoque de disco (bokeh) por mapa de circulo de confusion."""
import cv2,numpy as np
_K={}
def nucleo(r):
    k=round(r*4)
    if k not in _K:
        n=int(np.ceil(r))+1; y,x=np.mgrid[-n:n+1,-n:n+1].astype(np.float32); d=np.hypot(x,y); a=np.arctan2(y,x); s=np.pi/9*2; poly=np.cos(s/2)/np.cos((a+.35)%s-s/2); q=np.clip(r*(.55+.45*poly)-d+.5,0,1)*(1+.18*np.clip(d/max(r,1),0,1)**3); _K[k]=(q/q.sum()).astype(np.float32)
    return _K[k]
def disco(im,r):
    """Disco de radio r px (diafragma de 9 palas, borde apenas mas brillante)."""
    if r<.45: return im
    if r<7: return cv2.filter2D(im,-1,nucleo(r),borderType=cv2.BORDER_REFLECT_101)
    h,w=im.shape[:2]; s=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.filter2D(s,-1,nucleo(r/2),borderType=cv2.BORDER_REFLECT_101),(w,h),interpolation=cv2.INTER_LINEAR)
def coc(z,foco,K,mx=18.):
    """Radio en px con signo: + detras del foco, - delante. K: px*m (focal en px por diafragma)."""
    return np.clip(K*(1/foco-1/np.maximum(z,.05)),-mx,mx).astype(np.float32)
def _niveles(im,m,r,R):
    """Mezcla de versiones desenfocadas de im*m (premultiplicado, con alfa) segun el radio r por pixel."""
    p=np.dstack([im*m[...,None],m]); L=[p]+[disco(p,x) for x in R[1:]]; o=np.zeros_like(p); i=np.clip(np.searchsorted(R,r,side='right')-1,0,len(R)-2); f=np.clip((r-np.float32(R)[i])/(np.float32(R)[i+1]-np.float32(R)[i]),0,1)
    for k in range(len(R)-1): w=(i==k); o+=L[k]*(w*(1-f))[...,None]+L[k+1]*(w*f)[...,None]
    return o
def aplica(im,c):
    """im: imagen lineal; c: radio con signo por pixel. El fondo no se contamina con lo enfocado y el primer plano desborda sobre el resto."""
    im=np.ascontiguousarray(im[...,:3],np.float32); mxf,mxn=float(c.max()),float(-c.min()); esc=lambda m:[0.]+[v for v in(1.2,2.5,4.5,8.,13.,19.) if v<m]+[max(m,1.2)+.01]; out=im
    if mxf>.5:
        m=np.clip(c/.8+.25,0,1).astype(np.float32); m=np.where(c>.9,1,m).astype(np.float32); q=_niveles(im,np.maximum(m,1e-3),np.maximum(c,0),esc(mxf)); b=q[...,:3]/np.maximum(q[...,3:],1e-3); w=np.clip((c-.35)/.6,0,1)[...,None]; out=im*(1-w)+b*w
    if mxn>.5:
        n=np.clip((-c-.4)/.8,0,1).astype(np.float32); rn=cv2.dilate(np.maximum(-c,0),np.ones((3,3),np.uint8),iterations=int(min(mxn,10))); rn=cv2.GaussianBlur(rn,(0,0),max(1.5,mxn*.5)); q=_niveles(im,n,rn,esc(mxn)); a=np.clip(q[...,3:],0,1); out=out*(1-a)+q[...,:3]
    return out
