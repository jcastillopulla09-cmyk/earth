"""Parte 2: tiempos, camaras y trayectorias."""
import numpy as np, math
from fx2 import Cam, ss, nrm
W,H=1080,1920; lerp=lambda a,b,t:a+(b-a)*t; ease=lambda a,b,x:float(ss(a,b,x))
CUT=dict(S1=0.,S2=2.35,S3=4.7,S3b=9.75,S4=11.75,S6=16.1,S7=19.5,S8=22.1,S9=28.2,S10=31.5,S11=36.0,S12=43.5,FIN=50.)
VO={'A':.30,'B':4.95,'C':16.95,'D':28.55,'E':35.75,'F':44.5}
# ------------------------------------------------ Luna: nave en el origen, vista hacia +Y
SUN_L=nrm([-.93,-.14,.185]); ZH=2.9
CL1=(0,-63,1.55)
def cam_l1(k=1.): return Cam(CL1,(-.0,0,1.55),26,round(W*k),round(H*k),sy=120*k)
# aterrizaje: camara lejos, teleobjetivo; la nave baja hasta posarse en T_TD
CL0=(-52,-262,9.); T_TD=35.1
def cam_l0(k=1.): return Cam(CL0,(-2,0,23.),86,round(W*k),round(H*k))
def baja(t): u=max(0.,T_TD-t); return 2.1*u+2.9*u**1.9
# paseo junto a la nave
CL2=(-7.5,-41.5,1.62)
def cam_l2(k=1.): return Cam(CL2,(1.6,0,1.62),24,round(W*k),round(H*k),sy=150*k)
# cierre con la Tierra: teleobjetivo largo
CL3=(-70.,-560.,15.)
def cam_l3(k=1.): return Cam(CL3,(-10.5,0,30.),228,round(W*k),round(H*k))
def paso(t,t0,v=1.15,T=1.35): return v*(t-t0),((t-t0)/T)%1.
def saludo(t):
    u=ease(36.15,37.0,t)*(1-ease(40.9,41.9,t)); return u,math.sin((t-36.9)*2*math.pi/1.25)*ease(36.8,37.3,t)
def camina2(t): d=.95*(t-35.9); return -3.4+d*.17,-32.5+d*.985,((t-35.9)/1.35)%1.
# ------------------------------------------------ acople en orbita: nave 1 en el origen (receptora), nave 2 al lado (-X), ambas con sotavento enfrentado
DJ=2*(4.5+.98)+.06; T_CON=20.95
def hueco(t):
    """Separacion extra entre carenados (m)."""
    u=max(0.,T_CON-t); a=t-T_CON; return (.34*u+.55*u**1.9 if u>0 else -.05*(1-math.exp(-6*a))+.018*math.exp(-4*a)*math.sin(a*14))
def nave2(t):
    g=hueco(t); u=max(0.,T_CON-t); return dict(x=-(DJ+g),y=.22*math.sin(t*1.1)*min(1,u/1.5)*1.,z=.10*math.sin(t*.9+1)*min(1,u/1.5)+.5*min(1,(u/5))**2,rx=.5*math.sin(t*.8)*min(1,u/2),ry=-.9*min(1,u/4)**1.5)
def sonda(t): return 1.-.0*t
def cam_s6(t): k=ease(16.,19.8,t); a=lerp(-1.02,-.86,k); d=lerp(92,74,k); q=np.array([lerp(-11,-6.5,k),0,lerp(25,23,k)]); return Cam(q+d*np.array([math.sin(a)*.45,-math.cos(a)*1.,.16]),q,38,W,H,roll=lerp(-31,-25,k))
def cam_s7(t): k=(t-19.5)/2.6; q=np.array([lerp(-5.95,-5.6,k),-.6,lerp(12.0,11.8,k)]); return Cam((lerp(-4.3,-4.9,k),lerp(-8.3,-7.2,k),lerp(13.6,13.2,k)),q,27,W,H,roll=lerp(-6,-2,k))
def cam_s8(t): k=ease(21.6,28.6,t)*.55+.45*(t-22.1)/6.1; a=lerp(-.55,.10,k); d=lerp(66,84,k); q=np.array([-5.6,0,lerp(21.5,24.5,k)]); return Cam(q+d*np.array([math.sin(a),-math.cos(a),lerp(.02,.20,k)]),q,38,W,H,roll=lerp(-17,-26,k))
_c=cam_s7(20.8); DN_S=nrm(-.86*_c.u+.10*_c.r+.50*_c.f); SUN_S=nrm(.50*_c.r+.42*_c.u-.76*_c.f)
def nivel(t): u=ease(22.9,27.6,t); return lerp(.16,.84,u),lerp(.90,.22,u)       # llenado: receptora, cisterna
# ------------------------------------------------ Florida: eje de la vista igual al de la base
import plan as P0
FD=-np.array([math.cos(P0.AZT),math.sin(P0.AZT),0.]); LD=np.array([FD[1],-FD[0],0.]); G3=lambda f,l,z=0.: FD*f+LD*l+np.array([0,0,z])
def cam_fl(u,k=1.): return Cam(G3(lerp(-632,-568,u),lerp(-25,-9,u),lerp(103,97,u)),G3(0,lerp(-2,2,u),lerp(66,70,u)),92,round(W*k),round(H*k))
def cam_fl1(u): c=cam_fl(-.02).c@FD; l=cam_fl(-.02).c@LD; return Cam(G3(lerp(c,-566,u),l,lerp(103.1,101.5,u)),G3(0,lerp(-2,-3.5,u),lerp(66,69.5,u)),92,W,H)
def cam_lg(k=1.): return Cam(G3(-4300,10,8.5),G3(0,13,167),455,round(W*k),round(H*k))
# ------------------------------------------------ llegada a la Luna (S9): nave casi horizontal frenando sobre el horizonte
def hls9(t):
    """Camara alrededor de la nave lunar en el espacio; el fondo es fotografia."""
    k=(t-28.)/3.7; a=lerp(-.62,-.46,k); d=lerp(168,150,k); q=np.array([0,0,24.5]); return Cam(q+d*np.array([math.sin(a),-math.cos(a),lerp(.16,.10,k)]),q,50,W,H,roll=lerp(-63,-57,k))
_c9=hls9(29.8); SUN_9=nrm(.86*_c9.u+.30*_c9.r-.42*_c9.f); DN_9=nrm(-_c9.u+.22*_c9.f)
T_L=11.15
def h_fl(t): a=max(0.,t-T_L); return .5*5.2*a*a
