"""Capa Python del motor de efectos (src/vfx.cpp): camara, humo 3D, llamas, Tierra, nubes y revelado."""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np, ctypes as C, cv2, subprocess
R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
so=f'{R0}/cache/vfx.so'; src=f'{R0}/src/vfx.cpp'
if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src): subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',src,'-o',so])
L=C.CDLL(so); F,I,VP=C.c_float,C.c_int,C.c_void_p
f32=lambda a:np.ascontiguousarray(a,np.float32)
def P(a): return None if a is None else a.ctypes.data_as(VP)
L.sim_new.restype=VP; L.sim_new.argtypes=[I,I,I]+[F]*4
L.sim_free.argtypes=[VP]; L.sim_step.argtypes=[VP]+[F]*8+[I,VP,F,I]; L.sim_dump.argtypes=[VP,VP,VP]
L.vol_render.argtypes=[VP,VP,I,I,I,F,VP,VP,I,I,VP,I,VP,VP,VP,C.c_uint32]
L.plume_render.argtypes=[I,VP,VP,I,I,F,F,VP,VP,I,F]
L.earth_render.argtypes=[VP,I,VP,VP,VP,I,I,VP]+[F]*5+[VP]
L.clouds_render.argtypes=[VP,I,I,VP,VP,C.c_uint32]
L.grade.argtypes=[VP,I,I,VP,I,F,F,F,VP,F,VP]
L.set_turb.argtypes=[F,F]
_n=np.random.default_rng(11); NOISE=f32(np.clip(_n.normal(0,.52,(128,)*3),-1,1)); L.set_noise(P(NOISE),128)
nrm=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
class Cam:
    """Camara tipo Blender (sensor 36 mm horizontal). shift en pixeles."""
    def __init__(s,c,t,lens,W,H,sx=0,sy=0,roll=0,up=(0,0,1)):
        s.c=np.asarray(c,float); s.f=nrm(np.asarray(t,float)-s.c); r=nrm(np.cross(s.f,up)); u=np.cross(r,s.f)
        a=np.radians(roll); s.r=r*np.cos(a)+u*np.sin(a); s.u=u*np.cos(a)-r*np.sin(a); s.F=lens/36*W; s.W,s.H=W,H; s.cx,s.cy=W/2+sx,H/2+sy
    def scaled(s,k,W=None,H=None):
        o=object.__new__(Cam); o.__dict__.update(s.__dict__); o.F=s.F*k; o.cx=s.cx*k; o.cy=s.cy*k; o.W=W or round(s.W*k); o.H=H or round(s.H*k); return o
    def crop(s,x0,y0,W,H,k=1.):
        """Ventana del plano (x0,y0 en pixeles de la placa) escalada k."""
        o=object.__new__(Cam); o.__dict__.update(s.__dict__); o.F=s.F*k; o.cx=(s.cx-x0)*k; o.cy=(s.cy-y0)*k; o.W,o.H=W,H; return o
    def a(s): return f32(np.concatenate([s.c,s.r,s.u,s.f,[s.F,s.cx,s.cy]]))
    def pr(s,p):
        v=np.asarray(p,float)-s.c; z=v@s.f; return np.stack([s.cx+s.F*(v@s.r)/z,s.cy-s.F*(v@s.u)/z,z],-1)
class Sim:
    def __init__(s,n,dx,o): s.n,s.dx,s.o=n,dx,o; s.p=L.sim_new(*n,dx,*o); s.t=0.
    def step(s,dt,src,buoy=10,damp=.05,diss=.02,cool=.35,conf=.25,wind=(0,0),cycles=2):
        a=f32(src) if len(src) else f32(np.zeros((0,14))); L.sim_step(s.p,dt,buoy,damp,diss,cool,conf,*wind,len(a),P(a),s.t,cycles); s.t+=dt
    def dump(s):
        nx,ny,nz=s.n; d=np.empty((nz,ny,nx),np.uint8); v=np.empty((nz//2,ny//2,nx//2,3),np.int8); L.sim_dump(s.p,P(d),P(v)); return d,v
    def free(s): L.sim_free(s.p)
def volume(d,v,dx,org,cam,sun,sun_c=(5,4.7,4.2),sky=(.5,.62,.85),ground=(.25,.23,.2),sigma=.12,step=None,ero=.5,ns=.5,phase=0,period=1.,zg=0,lights=(),fire=1.,albedo=(.97,.97,.97),depth=None,seed=1,warp=None,fina=0.):
    nz,ny,nx=d.shape; par=f32([sigma,step or dx*.8,*nrm(sun),*sun_c,*sky,*ground,ero,ns,phase,period,zg,fire,*albedo,(1.1/ns if warp is None else warp),fina]); l=f32(lights) if len(lights) else f32(np.zeros((1,7)))
    o=np.empty((cam.H,cam.W,4),np.float32); dd=None if depth is None else f32(depth)
    L.vol_render(P(d),P(v),nx,ny,nz,dx,P(f32(org)),P(cam.a()),cam.W,cam.H,P(par),len(lights),P(l),P(dd),P(o),seed); return o
def plumes(pl,cam,t,zg=-1e9,depth=None,n=26,shutter=1/60,out=None):
    o=np.zeros((cam.H,cam.W,3),np.float32) if out is None else f32(out).copy(); pl=f32(pl); dd=None if depth is None else f32(depth)
    L.plume_render(len(pl),P(pl),P(cam.a()),cam.W,cam.H,t,zg,P(dd),P(o),n,shutter); return o
def clouds(cam,z0,z1,cover,sigma,scale,off,step,sun,sun_c,sky,ground,reach=6e4,detail=1.,seed=1):
    q=f32([z0,z1,cover,sigma,scale,*off,step,*nrm(sun),*sun_c,*sky,*ground,reach,detail]); o=np.empty((cam.H,cam.W,4),np.float32); L.clouds_render(P(cam.a()),cam.W,cam.H,P(q),P(o),seed); return o
_E={}
def earth(cam,sun,center,right,sunI=22.,clouds_=.35,detail=1.,expo=1.,t=0):
    """cam.c en km (centro de la Tierra = 0). center/right: ejes del disco de la foto en el mundo."""
    if 'i' not in _E:
        g=cv2.imread(f'{R0}/cache/earth.jpg')[:,:,::-1].astype(np.float32)/255; m=g.sum(2)>.12; xs=np.where(m.mean(0)>.002)[0]; ys=np.where(m.mean(1)>.002)[0]
        _E['b']=f32([(xs[0]+xs[-1])/2,(ys[0]+ys[-1])/2,(xs[-1]-xs[0]+ys[-1]-ys[0])/4*.999]); g=g**2.2
        # quita la bruma propia de la foto: oceano profundo y nubes con mas contraste
        l0=g.mean(2,keepdims=True); k_=np.clip(1-l0/.42,0,1)**.8; nub=np.clip((g[...,:1]-.045)/.33,0,1); nub=nub*nub*(3-2*nub); mar=np.float32([.0032,.0145,.038])*(.55+l0*4.5); det=l0-cv2.GaussianBlur(l0,(0,0),6)[...,None]
        g=mar*(1-nub)+np.float32([.60,.62,.65])*(.35+1.15*l0)*nub; g=np.clip(g+det*(.35+.9*nub),.001,None); _E['i']=f32(g)
    c=nrm(center); r=nrm(np.asarray(right,float)-np.dot(right,c)*c); u=np.cross(c,r); o=np.empty((cam.H,cam.W,3),np.float32)
    L.earth_render(P(_E['i']),_E['i'].shape[0],P(_E['b']),P(f32([*c,*r,*u])),P(cam.a()),cam.W,cam.H,P(f32(nrm(sun))),sunI,clouds_,detail,t,expo,P(o)); return o
def earth_axes(U,fwd,px,py,head=0.,adv=0.):
    """Ejes del disco (centro, derecha) para que el punto de la foto (px,py en 0..1 del disco, y hacia abajo) quede bajo la camara, con rumbo head (grados desde el norte). adv: avance en km."""
    x,y=(px-.5)*2,(.5-py)*2; rho=np.hypot(x,y)*.35355; ph=np.arctan2(y,x)     # invierte rho=sin/(3-cos)
    th=np.linspace(0,1.23,4000); th=th[np.argmin(abs(np.sin(th)/(3-np.cos(th))-rho))]; s=np.array([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)])
    U=nrm(U); T=nrm(np.asarray(fwd,float)-np.dot(fwd,U)*U); Rt=np.cross(T,U); h=np.radians(head); n_w=T*np.cos(h)-Rt*np.sin(h); e_w=np.cross(n_w,U)
    n_d=nrm(np.array([0,1.,0])-s[1]*s); e_d=np.cross(n_d,s); M=np.outer(e_w,e_d)+np.outer(n_w,n_d)+np.outer(U,s)
    if adv: a=-adv/6371.; k=np.cross(U,T); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); M=(np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K)@M
    return M[:,2],M[:,0]
def earth_cam(cam,U,alt):
    o=object.__new__(Cam); o.__dict__.update(cam.__dict__); o.c=nrm(U)*(6371+alt); return o
LUT={}
def lut(n):
    if n not in LUT: LUT[n]=f32(np.load(f'{R0}/cache/lut_{n}.npy'))
    return LUT[n]
_G=None
def grade(img,expo=1.,look='mhc',grain=.035,seed=0):
    global _G
    H,W=img.shape[:2]
    if _G is None:
        r=np.random.default_rng(5); g=r.normal(0,1,(2300,1500,3)).astype(np.float32); g=.75*g.mean(2,keepdims=True)*1.7+.30*g; _G=cv2.GaussianBlur(g,(0,0),.75); _G/=_G.std()
    r=np.random.default_rng(seed); y,x=r.integers(0,2300-H),r.integers(0,1500-W); g=f32(_G[y:y+H,x:x+W]); o=np.empty((H,W,3),np.uint8); l=lut(look)
    L.grade(P(f32(img)),W,H,P(l),l.shape[0],-10.,6.5,expo,P(g),grain,P(o)); return o     # BGR
def glare(img,k=.06,th=1.6,sig=(6,18,60,170),w=(.42,.28,.19,.11),streak=0.,tint=(1.,.95,.98)):
    """Halo optico por piramide sobre luces altas (lineal)."""
    H,W=img.shape[:2]; h=np.minimum(np.maximum(img-th,0),60); s=cv2.resize(h,(W//4,H//4),interpolation=cv2.INTER_AREA); o=np.zeros_like(s)
    for a,b in zip(sig,w): o+=b*cv2.GaussianBlur(s,(0,0),a/4)
    if streak: q=cv2.GaussianBlur(s,(0,0),60,sigmaY=.6); o+=streak*q
    return img+cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)*f32(tint)*k*8
def lens(img,ca=.0009,vig=.22):
    """Aberracion cromatica lateral y vineteo."""
    H,W=img.shape[:2]; o=img.copy()
    for c,s in ((0,1+ca),(2,1-ca)): M=np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]); o[...,c]=cv2.warpAffine(img[...,c],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    y,x=np.mgrid[0:H,0:W].astype(np.float32); r=((x-W/2)**2+(y-H/2)**2)/((W/2)**2+(H/2)**2); return o*(1-vig*r**1.3)[...,None]
def over(bg,el): return bg*(1-el[...,3:4])+el[...,:3]
def up(a,W,H): return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC if a.shape[0]*1.01<H else cv2.INTER_AREA)
def rexr(f):
    """EXR (RGBA half) -> float32 RGBA premultiplicado."""
    import OpenEXR
    with OpenEXR.File(f) as x:
        ch=x.channels(); k=next(iter(ch)); 
        if k in('RGBA','RGB'): a=ch[k].pixels.astype(np.float32)
        else: a=np.stack([ch[c].pixels for c in('R','G','B','A') if c in ch],-1).astype(np.float32)
    if a.shape[2]==3: a=np.dstack([a,np.ones(a.shape[:2],np.float32)])
    return a
