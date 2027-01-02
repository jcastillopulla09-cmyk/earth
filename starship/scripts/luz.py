"""Luz volumetrica en bruma y polvo, y etalonaje por escena (en lineal)."""
import cv2,numpy as np
f32=np.float32
def rayos(img,src,k,col=(1.,.80,.58),th=1.1,mx=5.,paso=.011,alc=900.,techo=None):
    """Haces de sol en la bruma: dispersion radial desde src (px); lo que tapa la fuente proyecta su sombra en el aire."""
    H,W=img.shape[:2]; s=cv2.resize(img[...,:3],(W//4,H//4),interpolation=cv2.INTER_AREA).mean(2); Y,X=np.mgrid[0:H//4,0:W//4].astype(f32); r=np.hypot(X*4-src[0],Y*4-src[1]); o=np.clip(s-th,0,mx)*np.exp(-r/alc)
    if techo is not None: o*=np.clip((techo-Y*4)/12,0,1)
    for i in range(6): f=(1-paso)**(2**i); M=f32([[f,0,src[0]/4*(1-f)],[0,f,src[1]/4*(1-f)]]); o=.5*o+.5*cv2.warpAffine(o,M,(W//4,H//4),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT)*.93**i
    return img+cv2.resize(cv2.GaussianBlur(o,(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,None)[...,None]*f32(col)*k
TONO=dict(florida=((.93,1.,1.09),(1.,1.,1.),(1.045,1.,.94),.24),luna=((.92,.985,1.11),(1.,1.,1.01),(1.035,1.005,.96),.16),orbita=((.90,1.,1.12),(.99,1.,1.02),(1.025,1.,.975),.18))      # sombras, medios, luces, pivote
def etalona(img,nm):
    """Virado dividido suave: sombras frias, luces calidas, sin tocar la luminancia."""
    if nm not in TONO: return img
    a,m,b,p=TONO[nm]; l=img@f32([.25,.6,.15]); e=np.log2(np.maximum(l,1e-5)/p); s=np.clip(-e/3.5,0,1); h=np.clip(e/3.0,0,1); s=s*s*(3-2*s); h=h*h*(3-2*h); g=f32(a)*s[...,None]+f32(b)*h[...,None]+f32(m)*(1-s-h)[...,None]; o=img*g; return o*(l/np.maximum(o@f32([.25,.6,.15]),1e-6))[...,None]
