"""Mapa de entorno (equirectangular, lineal) con la foto ISS040-E-088891 vista desde la orbita, para los reflejos del acero. env_tierra.py -> cache/tierra/entorno.hdr"""
import sys,os; sys.path.insert(0,'scripts'); os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,cv2,p2_plan as Q
f32=np.float32; D=np.asarray(Q.DN_S,float); D/=np.linalg.norm(D); HZ=.24
a=cv2.cvtColor(cv2.imread('cache/tierra/iss040e088891.jpg')[:,::-1],cv2.COLOR_BGR2RGB).astype(f32)/255; l=np.clip(a-.006,0,1)**2.25; l=l*1.30/(1.10-l*.62); pl=np.polyfit(np.arange(0,4256,8),np.argmax(cv2.GaussianBlur(l.mean(2),(0,0),3)>.030,axis=0)[::8],4)
W,H=4096,2048; u=(np.arange(W)+.5)/W; v=1-(np.arange(H)+.5)/H; U,V=np.meshgrid(u,v); az=(U-.5)*2*np.pi; el=(V-.5)*np.pi; d=np.stack([-np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],-1)    # convencion de Blender
e1=np.cross(D,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(D,e1); h=d@D; x,y=d@e1,d@e2; fi=np.arctan2(y,x)/(2*np.pi)+.5
b=np.degrees(np.arccos(HZ)-np.arccos(np.clip(h,-1,1)))            # grados por debajo del limbo
tri=lambda q:1-np.abs((q%2)-1); cu=150+3950*tri(fi*6); ro=np.polyval(pl,cu)+b*52.; m=lambda X,Y:cv2.remap(l,X.astype(f32),Y.astype(f32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
lim=m(cu,np.clip(ro,0,2810)); hh=np.maximum(h,.2); cen=m(300+3650*tri(x/hh*.55+.3),1250+1500*tri(y/hh*.8+.2)); w=np.clip((b-24)/16,0,1)[...,None]; w=w*w*(3-2*w)
o=(lim*(1-w)+cen*w)*(np.clip((b+1.2)/1.5,0,1))[...,None]+f32((.0006,.0007,.001)); o=cv2.GaussianBlur(o.astype(f32),(0,0),1.); cv2.imwrite('cache/tierra/entorno.hdr',o[...,::-1]); print(o.mean((0,1)),o.max()); cv2.imwrite('out/v_.jpg',cv2.resize((np.clip(o,0,1)**.45*255)[...,::-1],(1600,800),interpolation=cv2.INTER_AREA))
