"""Plan de camaras, tiempos y trayectorias v2. Lo usan Blender (r3d.py) y el compositor (comp.py)."""
import numpy as np, math
from fx2 import Cam, ss, nrm
FPS=30; W,H=1080,1920; ZP=14.; SB=ZP+61.8; BB=ZP+38; CZ=BB+60.81
CUT=dict(A=0,B0=4.0,B1=6.6,B2=9.2,B3=11.35,C=13.0,D1=17.0,D2=20.7,E=27.0,F=32.0,G1=36.0,G2=40.5,H=46.0,FIN=50.)
SUN_D=(33.,-112.); SUN_T=(2.5,14.)               # elevacion, azimut (grados)
sv=lambda e,a:np.array([math.cos(math.radians(e))*math.cos(math.radians(a)),math.cos(math.radians(e))*math.sin(math.radians(a)),math.sin(math.radians(e))])
lerp=lambda a,b,t:a+(b-a)*t
AZT=math.radians(-54.5); DCT=460.; CT=(DCT*math.cos(AZT),DCT*math.sin(AZT),72.); SUN_G=(11.,12.)
def cam_t(k=1.): return Cam(CT,(0,0,90),102.2,round(2200*k),round(3911*k))
def ease(a,b,x): return float(ss(a,b,x))
def damp(a,A,f,k): return A*math.exp(-k*a)*math.sin(2*math.pi*f*a) if a>0 else 0.
# ---------------------------------------------------------------- hangar
HC=np.array([430.,-322.,2.6]); _a=math.atan2(322,-430)+math.radians(18.5); HF=np.array([math.cos(_a),math.sin(_a),0]); HR=np.array([HF[1],-HF[0],0]); SUN_H=(40.,8.)
def hpos(fw,lat,z=0): p=HC+HF*fw+HR*lat; return np.array([p[0],p[1],z])
def cam_h(k=1.): return Cam(HC,HC+HF*100+np.array([0,0,27.]),32,round(1240*k),round(2204*k))
# ---------------------------------------------------------------- capturas: posicion de la base y ladeo (grados) segun tiempo
def booster_d2(t):
    tc=25.35; q=max(0,tc-t); D=tc-20.7; u=min(1.2,q/D); hz=66*u**1.75+2.6*float(ss(0,.9,q)); x=17*float(ss(.12,.98,u)); y=-9*float(ss(.25,1.,u)); tilt=-3.4*math.sin(min(1,u*1.1)*math.pi)*(u>0); a=t-tc
    sag=.45*(1-math.exp(-7*a))+damp(a,-.24,1.7,2.6) if a>0 else 0; sw=damp(a,.75,.62,.9)
    return dict(tc=tc,q=q,a=a,p=(x,y,BB+hz-sag),tilt=tilt,sag=sag,sway=sw,roll=6*u)
def ship_g2(t):
    tc=43.1; q=max(0,tc-t); D=tc-40.5; u=min(1.2,q/D); hz=52*u**1.75+2.6*float(ss(0,.8,q)); x=15*float(ss(.12,.98,u)); y=-7*float(ss(.25,1.,u)); tilt=3.2*math.sin(min(1,u*1.1)*math.pi)*(u>0); a=t-tc
    sag=.42*(1-math.exp(-7*a))+damp(a,-.22,1.7,2.6) if a>0 else 0; sw=damp(a,1.05,.55,.8)
    return dict(tc=tc,q=q,a=a,p=(x,y,SB+hz-sag),tilt=tilt,sag=sag,sway=sw,roll=-5*u)
ANG=[0,.5,1,1.5,2,2.5,3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26]
def arm_deg(q): return float(np.interp(q,[0,.10,.30,.85,2.2,3.4],[0,.5,2.6,8.5,22,26]))
def car_dz(q): return 5.5*float(ss(.7,3.2,q))-.9*float(ss(.0,.5,q))*float(ss(1.1,.5,q))        # el carro baja a buscar la altura
# ---------------------------------------------------------------- gancho
CA=((48,-88,4),(-1.2,0,ZP+89),104)
def cam_a(k=1.): return Cam(*CA,round(1240*k),round(2204*k))
def ship_a(t): u=min(1,t/4.05); return SB+4.2+30*(1-u)**1.45, 2.2*math.sin((1-u)*2.2)*(1-u*.7), 6*(1-u)
def deg_a(t): return 9.5-3.2*float(ss(2.2,4.1,t))
# ---------------------------------------------------------------- ascenso, separacion, descenso, volteo
def asc(t): u=(t-10.9)/2.1; return dict(z=900+260*u,tilt=2.5+3.5*u,roll=20+10*u)
C_ASC=(620,-870,4.5)
def cam_b3(t): p=asc(t); return Cam(C_ASC,(6,0,p['z']+44),500,W,H)
C_A,C_B=14.0,15.45     # primer plano del anillo entre estas dos marcas
def sep(t):
    """Separacion en caliente: la nave enciende pegada (hs<0), se adelanta y el propulsor frena y empieza a voltear."""
    s=t-14.42; v=max(0,s); d=.55*v+4.6*v*v; r=max(0,s-.75); flip=15*r**1.6; return dict(d=d,flip=flip,hs=s)
def cam_cw(t): k=(t-13)/4; d=nrm([330,-820,70]); q=np.array([lerp(3,-1,k),0,lerp(60,66,k)]); return Cam(q+d*lerp(158,176,k),q,lerp(35,33,k),W,H,roll=lerp(-29,-36,k))
def cam_cc(t): k=(t-C_A)/(C_B-C_A); d=nrm([.50,-.86,-.13]); q=np.array([0,0,71.4+sep(t)['d']*.12]); return Cam(q+d*lerp(33,29.5,k),q,35,W,H,roll=lerp(-19,-23,k))
def cam_c(t): return cam_cc(t) if C_A-1e-6<=t<C_B else cam_cw(t)
_c=cam_cw(15.); DN_C=nrm(-.962*_c.u+.10*_c.r-.262*_c.f); SUN_C=nrm(.62*_c.r+.42*_c.u-.62*_c.f)
def fall(t):
    u=(t-17)/3.7; return dict(z=1500-900*u,tilt=5.5*math.sin(t*1.15)+2,yaw=20+24*u,fin=[9*math.sin(t*3.1+k*2.1)+6*math.sin(t*5.3+k)+4 for k in range(3)])
def cam_d1(t): p=fall(t); return Cam((520,-760,5),(0,0,p['z']+31),lerp(560,640,(t-17)/3.7)*math.hypot(912,p['z'])/912*1.08,W,H)
def belly(t):
    """0 = panza, 1 = vertical."""
    u=ease(38.75,40.35,t); a=90*(1-u)+7.*math.sin(math.pi*min(1,max(0,(t-39.3)/1.35)))*-1; k=1-.75*u
    f=dict(TRAS=[34+k*(9*math.sin(t*4.1+s*.9)+5*math.sin(t*6.7+s)) for s in(0,1)],DEL=[27+k*(10*math.sin(t*4.7+1.4+s)+4*math.sin(t*7.3+s*2)) for s in(0,1)])
    return dict(u=u,ang=a,f=f,bank=3.5*math.sin(t*1.3)*(1-u))
def cam_g1(t): return Cam((150,-690,-590),(0,0,0),lerp(585,520,ease(38.4,40.4,t)),W,H)
# ---------------------------------------------------------------- orbita
NSAT=24; ZD=34.6
def sat_t0(i): return 27.42+i*.172
def sat(i,t):
    a=t-sat_t0(i); r=np.random.default_rng(100+i); x=-1.6-25*max(a,0) if a>-.25 else 9.; x=-1.6+min(0,a)*6 if -.25<a<0 else x
    dz=(-1.5+r.normal(0,.75))*max(a-.15,0)**1.2*1.5; dy=r.normal(0,1.0)*max(a-.25,0); return dict(on=a>-.25,p=(x,dy,ZD-.02+dz),rot=(r.normal(0,1.6)*max(a-.2,0),r.normal(1.2,1.4)*max(a-.2,0),r.normal(0,1.2)*max(a-.2,0)),u=min(1,max(0,(a-1.0)/1.5)))
def cam_e(t):
    k=ease(27.25,31.6,t); k=k**.85; p=np.array([lerp(-13.5,-55,k),lerp(-13.5,-40,k),lerp(38.6,53,k)]); q=np.array([lerp(-4.6,-10.5,k),lerp(-.2,0,k),lerp(34.5,29.5,k)]); return Cam(p,q,lerp(33,31,k),W,H,roll=lerp(-20,-30,k))
_c=cam_e(30.); DN_E=nrm(-.950*_c.u+.06*_c.r+.305*_c.f); SUN_E=nrm([-.62,-.50,.60])
# ---------------------------------------------------------------- reentrada
def cam_f(): return Cam((-3.4,8.6,14),(.2,5,5.2),25,round(W*1.06),round(H*1.06))
def flap_f(t): return 3.2*math.sin((t-32)*1.5)+1.3*math.sin((t-32)*4.3+1)-2
