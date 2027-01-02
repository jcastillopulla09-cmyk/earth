"""Compositor v2 en luz lineal: placas EXR + humo 3D + llamas + Tierra + revelado AgX. Uso: comp.py cuadro t... | tramo a b"""
import sys,os,json,math,glob; sys.path.insert(0,'scripts'); from fx2 import *; import plan as P; from plan import *; import sims; from collections import OrderedDict; from scipy.ndimage import gaussian_filter as GF_
from functools import lru_cache
D=f'{R0}/cache/e2/'; ENG=json.load(open(f'{R0}/cache/eng.json')); EB=np.array([ENG[f'B_motor_{i:02d}'] for i in range(1,34)]); ES=np.array([ENG[f'S_motor_{i}'] for i in(1,2,3)]+[ENG[f'S_motor_vac_{i}'] for i in(4,5,6)])
QK=float(os.environ.get('QK','1')); QD=os.environ.get('QD')
if QD: D=QD
_c=OrderedDict()
SZ=dict(orb=(864,1536),pf=(916,1628),pc=(916,1628),vol=(864,1536),cai=(864,1536),asc=(918,1632),sepb=(810,1440),seps=(810,1440),capb=(1650,2933),caps=(1650,2933),a=(1240,2204),m=(1240,2204),t=(2200,3911),g=(2200,3911),f=(1100,1956),sk=(1440,2560),hangar=(1240,2204))
def _prev(n):
    """Solo para pruebas: usa el render rapido mas cercano en cache/e2q."""
    if os.environ.get('PREV')!='1': raise FileNotFoundError(n)
    q=f'{R0}/cache/e2q/'; p=n.split('_')[0]
    if n.split('_')[-1].isdigit() and len(n.split('_')[-1])==4: f=int(n[-4:]); c=[int(x[-8:-4]) for x in glob.glob(f'{q}{n[:-4]}????.exr')]; n2=n[:-4]+f'{min(c,key=lambda x:abs(x-f)):04d}' if c else None
    else:
        n2=n
        if not os.path.exists(q+n+'.exr'): pre=n.rsplit('_',1)[0]; c=[os.path.basename(x)[:-4] for x in glob.glob(f'{q}{pre}_*.exr')]; n2=c[0] if c else None
    s_=SZ[p]; 
    if p[:3]=='sep' and 420<=int(n[-4:])<=463: s_=(972,1728)
    if n.startswith('g_coh_f'): s_=(1100,1956)
    if n.startswith('a_f_'): s_=(620,1102)
    return np.zeros((s_[1],s_[0],4),np.float32) if n2 is None else cv2.resize(rexr(q+n2+'.exr'),s_)
def E(n,keep=8):
    if n in _c: _c.move_to_end(n); return _c[n]
    a=rexr(D+n+'.exr') if os.path.exists(D+n+'.exr') else _prev(n); _c[n]=a
    while len(_c)>keep+10: _c.popitem(last=False)
    return a
def _sim(a,b,c,d):
    """Semejanza 2D que lleva a->c, b->d."""
    z=complex(*(np.subtract(d,c)))/complex(*(np.subtract(b,a))); R=np.array([[z.real,-z.imag],[z.imag,z.real]]); return np.column_stack([R,np.asarray(c)-R@np.asarray(a)])
def cat(A,B): return (np.vstack([A,[0,0,1]])@np.vstack([B,[0,0,1]]))[:2]
def elem(pre,t,lo,hi,step,Cf,Mf,Hl,sc,S=None):
    """Sprite de la pose mas cercana llevado con exactitud a la pose del instante t (eje proyectado base-punta)."""
    n=(hi-lo)//step; f=lo+step*int(np.clip(round((t*30-lo)/step),0,n)); tf=f/30; q=lambda T:Cf(T).pr(xf(Mf(T),[[0,0,0],[0,0,Hl]]))[:,:2]; a=q(tf)*sc; b=q(t); A=_sim(a[0],a[1],b[0],b[1]); A=A if S is None else cat(S,A); el=E(f'{pre}_{f:04d}',4)
    return cv2.warpAffine(el,np.float32(A),(W,H),flags=cv2.INTER_CUBIC if np.hypot(A[0,0],A[1,0])>1.05 else cv2.INTER_LINEAR)
def full(el,sc,S=None): A=np.float64([[1/sc,0,0],[0,1/sc,0]]); A=A if S is None else cat(S,A); return cv2.warpAffine(el,np.float32(A),(W,H),flags=cv2.INTER_CUBIC)
def T4(x,y,z): m=np.eye(4); m[:3,3]=(x,y,z); return m
def R4(d,ax): a=np.radians(d); c,s_=np.cos(a),np.sin(a); m=np.eye(4); i,j=dict(X=(1,2),Y=(2,0),Z=(0,1))[ax]; m[i,i]=c; m[j,j]=c; m[i,j]=-s_; m[j,i]=s_; return m
def pose(p,tilt=0,roll=0,yaw=0,zc=0.): return T4(p[0],p[1],p[2]+zc)@R4(yaw,'X')@R4(tilt,'Y')@R4(roll,'Z')@T4(0,0,-zc)
def xf(M,p): p=np.atleast_2d(p); return p@M[:3,:3].T+M[:3,3]
# ------------------------------------------------ utilidades de imagen
def warp(a,M,W_=W,H_=H,border=cv2.BORDER_CONSTANT): 
    k=abs(M[0,0]); 
    if k<.62: a=half(a); M=M.copy(); M[:,:2]*=2; M[:,2]+=(M[:,0]+M[:,1])*0
    return cv2.warpAffine(a,np.float32(M),(W_,H_),flags=cv2.INTER_LINEAR if k<1.15 else cv2.INTER_CUBIC,borderMode=border)
_h={}
def half(a):
    k=id(a)
    if k not in _h:
        if len(_h)>12: _h.clear()
        _h[k]=(cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA),a)
    return _h[k][0]
def shake(t,amp=3.,seed=0.): 
    g=lambda s:sum(a*math.sin(t*w+s*p) for a,w,p in((1,1.13,1.7),(.6,2.31,3.1),(.34,4.7,5.3),(.16,9.1,7.7),(.09,17.3,2.2))); return np.array([g(1+seed),.8*g(2.3+seed)])*amp
def vib(t,a): r=np.random.default_rng(int(round(t*30))+77); return r.normal(0,1,2)*a
_sn=None
def shimmer(img,t,amp,mask=None,sc=1.):
    """Ondulacion por aire caliente."""
    global _sn
    if amp<=0: return img
    if _sn is None: r=np.random.default_rng(8); _sn=[cv2.GaussianBlur(r.normal(0,1,(900,700)).astype(np.float32),(0,0),2.2) for _ in range(4)]; _sn=[a/a.std() for a in _sn]
    H_,W_=img.shape[:2]; f=lambda n,s_,v:cv2.resize(n[int((v*t)%300):int((v*t)%300)+int(H_/s_)+2,20:20+int(W_/s_)+2],(W_,H_),interpolation=cv2.INTER_CUBIC)
    dx=f(_sn[0],6*sc,38)+.6*f(_sn[1],3.2*sc,61); dy=.6*(f(_sn[2],6*sc,41)+.6*f(_sn[3],3.2*sc,66)); k=amp if mask is None else amp*mask
    y,x=np.mgrid[0:H_,0:W_].astype(np.float32); return cv2.remap(img,x+dx*k,y+dy*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def mblur(img,v):
    """Desenfoque lineal por movimiento de camara (v px por cuadro, obturador 180)."""
    v=np.asarray(v,float)*.5; L_=np.hypot(*v)
    if L_<1.2: return img
    n=int(math.ceil(L_))|1; k=np.zeros((n+2,n+2),np.float32); c=(n+1)/2
    for q in np.linspace(-.5,.5,4*n): x,y=c+v[0]*q,c+v[1]*q; i,j=int(x),int(y); fx,fy=x-i,y-j; k[j,i]+=(1-fx)*(1-fy); k[j,min(i+1,n+1)]+=fx*(1-fy); k[min(j+1,n+1),i]+=(1-fx)*fy; k[min(j+1,n+1),min(i+1,n+1)]+=fx*fy
    return cv2.filter2D(img,-1,k/k.sum(),borderType=cv2.BORDER_REPLICATE)
def blur(img,s): return img if s<.35 else cv2.GaussianBlur(img,(0,0),s)
def sat(img,k): l=img@np.float32([.25,.6,.15]); return np.maximum(l[...,None]+(img-l[...,None])*k,0)
_vn=None
def veil(t,k,seed=0,v=(0,900),soft=.5,scale=1.):
    """Velo de nube/humo delante de la camara: cobertura 0..1 -> alfa y sombreado."""
    global _vn
    if _vn is None:
        r=np.random.default_rng(21); n=1024; f=np.fft.rfft2(r.normal(0,1,(n,n))); y=np.fft.fftfreq(n)[:,None]; x=np.fft.rfftfreq(n)[None]; q=np.hypot(x,y); q[0,0]=1; _vn=[]
        for lo,p in((.004,1.75),(.010,1.45)): a=np.fft.irfft2(f*np.exp(-(lo/q)**2)/q**p,s=(n,n)); _vn.append(((a-a.mean())/a.std()).astype(np.float32)); f=np.roll(f,13,0)
    o=0
    for i,(a,s_,w,vk) in enumerate(((0,2.3,.75,1.),(1,1.25,.42,1.45))):
        s_=s_*scale; ox=(seed*331+v[0]*vk*t)/s_; oy=(seed*173+v[1]*vk*t)/s_; M=np.float32([[1/s_,0,0],[0,1/s_,0]]); x=(np.arange(270)*4/s_-ox)%1023; y=(np.arange(480)*4/s_-oy)%1023
        X_,Y_=np.meshgrid(x.astype(np.float32),y.astype(np.float32)); o=o+w*cv2.remap(_vn[a],X_,Y_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    al=ss(-soft,soft,o*.5+(k*2-1)*(1.15+soft)); al=al*al*(3-2*al); sh=.82+.10*o; sm=max(abs(v[0]),abs(v[1]))/30/4*.5; ang=(0,sm) if abs(v[1])>abs(v[0]) else (sm,0)
    al,sh=(mblur(a.astype(np.float32),(ang[0]*2,ang[1]*2)) for a in(al,sh)); up_=lambda a:cv2.resize(np.float32(a),(W,H),interpolation=cv2.INTER_CUBIC); return np.clip(up_(al),0,1)[...,None],up_(sh)[...,None]
# ------------------------------------------------ llamas
rj=np.random.default_rng(5).random(64)*9
def jets(M,eng,L_,I,r=.62,ty=0,ap=1.5,dia=1.,col=(1,.93,.86),far=0.,fr=4.,fl=0.,t=0.):
    ax=-M[:3,2]; q=xf(M,eng); fk=lambda i:1+fl*math.sin(t*61+i*7.1)*.5+fl*math.sin(t*37+i*3.3)*.5
    o=[[*p,*ax,r,L_*(1+.10*math.sin(t*23+i*2.2)),I*fk(i),ty,rj[i%64],ap,dia,*col] for i,p in enumerate(q)]
    if far>0: c=q.mean(0); o.append([*(c+ax*1.5),*ax,fr,L_*2.1,far,2,3.3,1.25,0,1.25,.74,.44])
    return o
def plh(pl,C,t,f=.5,**k): return cv2.resize(plumes(pl,C.scaled(f),t,**k),(C.W,C.H),interpolation=cv2.INTER_CUBIC).clip(0)
def firepos(M,n=4,L_=34,I=1.,col=(1.,.62,.34),off=2.): return [(*(M[:3,3]-M[:3,2]*(off+(k+.4)*L_/n)),2.5,*(np.float32(col)*I*(1.25-.5*k/n)/n)) for k in range(n)]
# ------------------------------------------------ plano de torre (placa comun de 2200 x 3911)
CTP=cam_t(); DT=float(np.linalg.norm(CTP.c-np.array([0,0,80.])))
SUNV=sv(*SUN_D); SC,SKY,GRD=(2.35,2.20,1.98),(.40,.49,.66),(.18,.18,.14)
def view(cx,cy,k,t,amp=2.6,v=0.):
    """Matriz placa->cuadro: (cx,cy) punto de la placa que cae en el centro; k escala."""
    s_=shake(t,amp)+vib(t,v); return np.float32([[k,0,W/2-cx*k+s_[0]],[0,k,H/2-cy*k+s_[1]]])
def vcam(M,f=1.): return CTP.crop(-M[0,2]/M[0,0],-M[1,2]/M[0,0],round(W*f),round(H*f),M[0,0]*f)
def firemap(M,z,keep=[12,40,65,95,135]):
    z=float(np.clip(z,12,135)); i=max(0,min(3,int(np.searchsorted(keep,z,side='right'))-1)); a=(z-keep[i])/(keep[i+1]-keep[i]); M2=M.copy(); M2[:,:2]*=2
    return warp(E(f'f_{keep[i]}'),M2)[...,:3]*(1-a)+warp(E(f'f_{keep[i+1]}'),M2)[...,:3]*a
def firelit(M,z,Mc=None):
    """Luz del fuego: (suelo y torre fijos, brazos y carro que se mueven con su sombreado suavizado)."""
    fm=firemap(M,z); tw=warp(E('t_tor'),M)[...,3]; y=M[1,1]*CTP.pr((0,0,64.))[1]+M[1,2]; g=np.clip((np.arange(H,dtype=np.float32)[:,None]-y)/14,0,1); m=np.maximum(tw,g)[...,None]
    if Mc is None: return fm*m,None
    s_=lambda a:cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),7); a=(warp(E('t_af_8'),M)[...,3]+warp(E('t_an_8'),M)[...,3]+warp(E('t_car'),M)[...,3]).clip(0,1); q=s_(fm*(1-m)*a[...,None])/(s_(a*(1-m[...,0]))[...,None]+.02); dy=Mc[1,2]-M[1,2]; q=cv2.warpAffine(cv2.resize(q,(W,H)),np.float32([[1,0,0],[0,1,dy]]),(W,H)); return fm*m,q
def smoke(sim,fr,M,q,lights=(),fire=0.,sigma=.4,ero=.5,ns=.35,split=None,f=.5,sun=SUNV,sc=SC,sky=SKY,gr=GRD,alb=(.97,.975,.98),cam=None,step=None,warp=None,fina=0.,sem=None,per=1.2,suave=0.):
    """Humo volumetrico: devuelve (detras, delante) respecto al plano del cohete."""
    nn,dx,o=sims.META[sim]; N=len(glob.glob(f'{R0}/cache/sim/{sim}/*.z')); i=int(np.clip(fr,0,max(N-1,0)));
    if N==0 or fr<0: z_=np.zeros((H,W,4),np.float32); return z_ if split is None else (z_,z_)
    d,v=sims.load(sim,i); w_=float(np.clip(fr,0,max(N-1,0)))-i; cam=cam or vcam(M,f)
    if w_>.02 and i+1<N: d1,v1=sims.load(sim,i+1); d=np.clip(np.rint(d*np.float32(1-w_)+d1*np.float32(w_)),0,255).astype(np.uint8); v=np.rint(v*np.float32(1-w_)+v1*np.float32(w_)).astype(np.int8)      # mezcla entre pasos de la simulacion: el humo avanza en cada cuadro
    if suave>0: v=np.rint(GF_(v.astype(np.float32),(suave,suave,suave,0))*1.).clip(-127,127).astype(np.int8)                       # velocidad sin quiebres de malla
    if sim=='motor':   # despeja el aire pegado al lente
        z_,y_,x_=(np.arange(n)*dx for n in d.shape); q=np.sqrt((x_[None,None]+o[0]-cam.c[0])**2+(y_[None,:,None]+o[1]-cam.c[1])**2+(z_[:,None,None]+o[2]-cam.c[2])**2); d=(d*np.clip((q-4.)/7.,0,1)**1.5).astype(d.dtype)
    k_=0; kw=dict(sun=sun,sun_c=sc,sky=sky,ground=gr,sigma=sigma,ero=ero,ns=ns,phase=(fr/30/per)%1,period=per,lights=lights,fire=fire,albedo=alb,seed=int(fr)%97 if sem is None else sem,step=step,warp=warp,fina=fina)
    if split is None: return cv2.resize(volume(d,v,dx,o,cam,**kw),(W,H),interpolation=cv2.INTER_CUBIC)
    fr_=volume(d,v,dx,o,cam,depth=np.full((cam.H,cam.W),split,np.float32),**kw); al=volume(d,v,dx,o,cam,**kw)
    bk=np.empty_like(al); T=1-fr_[...,3:4]; bk[...,:3]=np.where(T>.004,(al[...,:3]-fr_[...,:3])/np.maximum(T,.004),0); bk[...,3:4]=np.where(T>.004,1-(1-al[...,3:4])/np.maximum(T,.004),0); bk=np.clip(bk,0,8); bk[...,3]=np.clip(bk[...,3],0,1)
    r=lambda a:np.maximum(cv2.resize(cv2.GaussianBlur(a,(0,0),.7),(W,H),interpolation=cv2.INTER_CUBIC),0); return r(bk),r(fr_)
def ground_shadow(img,s_,M,k=.35):
    y0=int(np.clip(M[1,0]*0+M[1,1]*CTP.pr((0,0,26))[1]+M[1,2],0,H-1)); a=cv2.GaussianBlur(s_[...,3],(0,0),26); a=np.roll(a,34,0); m=np.clip((np.arange(H,dtype=np.float32)[:,None]-y0)/60,0,1); return img*(1-k*(a*m))[...,None]
def d2(t):  return booster_d2(t)
def tower_scene(t,B):
    p=(booster_d2 if B else ship_g2)(t); q,a=p['q'],p['a']; tc=p['tc']; ki=lambda x0,x1:ease(x0,x1,t)
    L_='t_' if B else 'h_'
    if B: k=lerp(.56,.67,ki(20.7,tc-.1)); z=lerp(102,75,ki(20.7,tc)); lat=lerp(4,1.,ki(20.7,tc)); amp=3.2
    else:
        k=lerp(.58,.72,ki(40.5,tc)); z=lerp(106,88,ki(40.5,tc)); lat=lerp(4,0.,ki(40.5,tc)); u=ki(45.4,50.3); k=lerp(k,.545,u); z=lerp(z,72.,u); lat=lerp(lat,5,u); amp=lerp(3.,1.2,ki(44,46.5))
    c=CTP.pr((0,0,z)); v=(1.5 if a<0 else 5.*math.exp(-a*5))*(1 if t<45.5 else 0); M=view(c[0]+lat*13.6,c[1],k,t,amp,v); C=vcam(M)
    on=1. if q>0 else math.exp(-a*26); I=on*(1.15 if B and q>1.75 else .62); base=p['p']; Mv=pose(base,p['tilt'],p['roll'],zc=30)
    dz=np.float32([[1,0,0],[0,1,-car_dz(q)*13.6*k+p['sag']*13.6*k]]); Mc=M.copy(); Mc[1,2]+=dz[1,2]
    img=warp(E(L_+'env'),M,border=cv2.BORDER_REFLECT_101)[...,:3]
    sm=smoke('capb' if B else 'caps',(t-(tc-(2.55 if B else 1.75)))*30,M,q,firepos(Mv,I=3200*I),1.,sigma=.55*(lerp(1,.45,ease(25.7,27.6,t)) if B else lerp(1,.16,ease(43.5,46.6,t))),ero=lerp(.72,.30,ease(25.7,27.2,t)) if B else lerp(.72,.22,ease(43.5,45.6,t)),ns=.15,warp=4.5,split=DT-6,**({} if B else dict(sun=sv(*SUN_G),sc=(2.9,1.72,1.02),sky=(.44,.42,.50),gr=(.22,.15,.10))))
    img=ground_shadow(img,np.maximum(sm[0],sm[1]),M,.3); img=over(img,sm[0]); img=over(img,warp(E(L_+'tor'),M)); img=over(img,warp(E(L_+'car'),Mc))
    d_=arm_deg(q) if a<0 else 0; an=min(ANG,key=lambda x:abs(x-d_)); af=warp(E(f'{L_}af_{an}'),Mc); fm=None
    if on>.01: fs,fm=firelit(M,base[2],Mc); fm=fm*(I*.085); fm=fm/(1+fm.max(2,keepdims=True)/.34); af=af.copy(); af[...,:3]+=fm*af[...,3:4]; ca=warp(E(L_+'car'),Mc)[...,3:4]; img=img+fs*(I*.13)+fm*ca
    img=over(img,af)
    # llama y vehiculo
    n=13 if B and q>1.75 else 3 if B and q>.8 else 2 if B else 3; eng=(EB if B else ES)[:n]; hz=blur(np.zeros((H//4,W//4),np.float32),0)
    if on>.01:
        fl=plumes(jets(Mv,eng,min(46 if n>3 else 38,base[2]-6),3.3*on*(1 if n<4 else .62),r=.86 if n<4 else .68,fl=.16,t=t,ap=1.5,far=.75*on,fr=2.3 if n<4 else 3.4),C,t,zg=.5); img=img+fl
        g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),16); hz=np.clip(g*2.2,0,1); img=shimmer(img,t,.75*on,cv2.resize(hz,(W,H)))
    mf=lambda T:(lambda q_:pose(q_['p'],q_['tilt'],q_['roll'],zc=30))((booster_d2 if B else ship_g2)(T)); lh=(621,761) if B else (1215,1295)
    if a<=0: el=elem('capb' if B else 'caps',t,*lh,2,lambda T:CTP,mf,72.3 if B else 52.1,.75,M)
    else:
        fl_=lh[1]; el0=E(f"{'capb' if B else 'caps'}_{fl_:04d}",4); pv=CTP.pr((0,0,CZ)); th=math.radians(p['sway']); R=np.float32([[math.cos(th),-math.sin(th),0],[math.sin(th),math.cos(th),0]]); s0=(booster_d2 if B else ship_g2)(fl_/30)['p'][2]-base[2]; R[:,2]=pv[:2]-R[:,:2]@pv[:2]+np.array([0,s0*13.6]); A=cat(cat(M,R),[[1/.75,0,0],[0,1/.75,0]]); el=cv2.warpAffine(el0,np.float32(A),(W,H),flags=cv2.INTER_CUBIC)
    if not B: el=el.copy(); c_=el[...,:3]; sa=np.clip((c_[...,:1]-c_[...,2:3])/np.maximum(c_.max(2,keepdims=True),1e-3)*2.2,0,1); el[...,:3]=c_*(1-sa*(1-np.float32([.60,.67,.88])))
    img=over(img,el); near=warp(E(f'{L_}an_{an}'),Mc); near=near.copy()
    if on>.01: near[...,:3]+=fm*near[...,3:4]
    img=over(img,near); img=over(img,sm[1])
    img=shimmer(img,t,.45,sc=1.6)
    return img,M,p
# ------------------------------------------------ escenas
def sA(t):
    z,ti,ro=ship_a(t); C0=cam_a(); k=lerp(.90,1.0,ease(0,4,t)); s_=shake(t,4.2)+vib(t,2.2); yb=C0.pr((0,0,z))[1]; c=np.array([612.,42*np.logaddexp(1072/42,(yb-365/k)/42)]); M=np.float32([[k,0,W/2-c[0]*k+s_[0]],[0,k,H/2-c[1]*k+s_[1]]]); C=C0.crop(-M[0,2]/k,-M[1,2]/k,W,H,k)
    img=warp(E('a_fon'),M,border=cv2.BORDER_REFLECT_101)[...,:3]; d_=min((6,7,8,9,10),key=lambda x:abs(x-deg_a(t))); I=1+.10*math.sin(t*41)*math.sin(t*17)
    zz=[80,95,112]; i=0 if z<95 else 1; a=np.clip((z-zz[i])/(zz[i+1]-zz[i]),0,1); M2=M.copy(); M2[:,:2]*=2; fm=(warp(E(f'a_f_{zz[i]}'),M2)[...,:3]*(1-a)+warp(E(f'a_f_{zz[i+1]}'),M2)[...,:3]*a)*.12*I
    img=over(img,warp(E(f'a_af_{d_}'),M))+fm; Mv=pose((0,0,z),ti,ro,zc=25); fl=plumes(jets(Mv,ES[:3],44,2.3*I,r=.74,fl=.16,t=t,far=.30,fr=1.9),C,t)
    img=img+fl; g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),22); img=shimmer(img,t,1.7,cv2.resize(np.clip(g*2.0,0,1),(W,H))); el=elem('a_nav',t,0,120,2,lambda T:C0,lambda T:(lambda z_,ti_,ro_:pose((0,0,z_),ti_,ro_,zc=25))(*ship_a(T)),52.1,.85,M); c_=el[...,:3]; sa=np.clip((c_[...,:1]-c_[...,2:3])/np.maximum(c_.max(2,keepdims=True),1e-3)*2.2,0,1)*np.clip(1.4-c_.mean(2,keepdims=True)/np.maximum(el[...,3:4],.05)*2.2,0,1); el=np.concatenate([c_*(1-sa*(1-np.float32([.62,.69,.90]))),el[...,3:4]],2); img=over(img,el)
    nr=warp(E(f'a_an_{d_}'),M).copy(); nr[...,:3]+=fm*nr[...,3:4]; img=over(img,nr)
    img=blur(img,2.6*(1-ease(0,.45,t))); k=ease(3.66,4.0,t); o=C.pr((0,0,z-3)); Y,X=np.mgrid[0:H,0:W].astype(np.float32); q=np.sqrt((X-o[0])**2+(.8*(Y-o[1]))**2); img=img*(1+.6*k)+np.float32([1.0,.84,.66])*((9*k*np.exp(-q/(60+900*k*k))+4.5*np.clip(k*1.25-.25,0,1)**2)[...,None]); return img,dict(expo=1-.10*ease(0,.5,t))
def sB0(t):
    u=(t-4)/2.6; C0=cam_h(); k=lerp(.90,.955,ease(3.8,6.9,t)); s_=shake(t,2.6)+0; c=lerp(np.array([600,1150.]),np.array([652,1118.]),ease(3.6,7.,t)); M=np.float32([[k,0,W/2-c[0]*k+s_[0]],[0,k,H/2-c[1]*k+s_[1]]]); pl=E('hangar')[...,:3]
    if 'agua' not in _h:
        hh,ww=pl.shape[:2]; pt=np.array([C0.pr(hpos(14.5+2.2*np.sin(l*.21+.6)+1.1*np.sin(l*.55)+.9*np.sin(l*1.3)+.2,l,.06))[:2] for l in np.linspace(-40,40,240)]); m=np.zeros((hh,ww),np.float32); x=np.arange(ww); y=np.interp(x,pt[:,0],pt[:,1]); m[np.arange(hh)[:,None]>y[None]+6]=1; _h['agua']=(cv2.GaussianBlur(m,(0,0),4),y)
    m,yb=_h['agua']; hh,ww=m.shape; r=_h.setdefault('olas',[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(700,700)).astype(np.float32),(0,0),3)*10 for i in(1,2)]); Y,X=np.mgrid[0:hh,0:ww].astype(np.float32)
    dep=np.clip((Y-yb[None])/500,.02,2); q=lambda n,sx,sy,vx,vy:cv2.remap(n,np.float32((X-620)/(sx*(dep+.15)*8)%698),np.float32((np.log(dep+.05)*sy+vy*t)%698),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); w1=q(r[0],1.2,95,0,9.); w2=q(r[1],.7,150,0,-13.); amp=(1.2+7*dep)*m; pl2=cv2.remap(pl,np.float32(X+(w1*.5+w2*.25)*amp*.5),np.float32(Y+(w1*.8+w2*.5)*amp),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # pasto mecido por el viento
    gb=np.clip((yb[None]-Y)/40,0,1)*np.clip((Y-(yb[None]-150))/60,0,1)*(1-m); pl2=cv2.remap(pl2,np.float32(X+gb*(1.6*np.sin(X*.021-t*3.1)+1.1*np.sin(X*.057+Y*.03-t*5.2))),Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    sk=E('hangar_auto'); x0=6; x1=lerp(-9,17,(t-3.8)/3.) ; p0=C0.pr(hpos(49.5,x0,.12)); p1=C0.pr(hpos(49.5,x1,.12)); el=cv2.warpAffine(sk,np.float32([[1,0,p1[0]-p0[0]],[0,1,p1[1]-p0[1]+.7*math.sin(t*9)]]),(ww,hh)); el=mblur(el,(6,0)); pl2=over(pl2,el)
    img=warp(pl2,M,border=cv2.BORDER_REFLECT_101); img=shimmer(img,t,.35,sc=2.); k=1-ease(4.0,4.42,t); img=img*(1+2.4*k)+np.float32([3.2,2.8,2.4])*k**1.6; return img,dict(expo=.86)
T_IG=7.1
def ring_on(t): return [ease(T_IG,T_IG+.16,t),ease(T_IG+.38,T_IG+.55,t),ease(T_IG+.74,T_IG+.95,t)]
def sB1(t):
    q=((4.2,-7.4,ZP-10.2),(-.05,.1,ZP+.55)); C0=Cam(*q,34,1240,2204); r=ring_on(t); I=sum(r)/3; k=lerp(.885,.93,(t-6.6)/2.6); s_=shake(t,3)+vib(t,.6+6.5*I); M=np.float32([[k,0,W/2-620*k+s_[0]],[0,k,H/2-1085*k+s_[1]]]); C=C0.crop(-M[0,2]/k,-M[1,2]/k,W,H,k)
    img=warp(E('m_fondo'),M,border=cv2.BORDER_REFLECT_101)[...,:3]; fk=1+.06*math.sin(t*67)+.05*math.sin(t*43); el=warp(E('m_frio'),M).copy(); el[...,:3]*=(1-.25*I)
    for j in range(3):
        if r[j]>0: h_=warp(E(f'm_cal{j}'),M); el[...,:3]+=h_[...,:3]*(r[j]*.34*fk)
    img=over(img,el); pl=[]; Mv=pose((0,0,ZP))
    for (a,b_),x,Ip in(((0,3),r[0],.9),((3,13),r[1],.8),((13,33),r[2],.72)):
        if x>0: pl+=jets(Mv,EB[a:b_],lerp(5,30,x),Ip*x,fl=.22,t=t,ap=1.0,dia=1.2)
    if pl:
        # destello rosado-verdoso del encendido
        fl=plh(pl,C,t,n=22); img=img+fl; g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),26); img=shimmer(img,t,1.6*I,cv2.resize(np.clip(g*1.5,0,1),(W,H)))
    if t>T_IG+.05:
        sm=smoke('motor',(t-T_IG)*30,None,0,[(0,0,ZP-6-4*j,3,*(np.float32([1.,.66,.42])*26*I)) for j in range(3)],1.,sigma=.34,ero=.8,ns=.55,warp=1.5,cam=Cam((q[0][0],q[0][1],q[0][2]),q[1],34,1240,2204).crop(-M[0,2]/k,-M[1,2]/k,W//2,H//2,k*.5) if False else _cam_f(C,.28),sun=sv(24,-70),sc=(1.7,1.55,1.32),sky=(.34,.42,.6),step=.24,alb=(.96,.96,.97)); img=over(img,sm)
    z=ease(8.85,9.2,t); img=img*(1+.5*z); return img,dict(expo=lerp(1.25,.72,ease(T_IG,T_IG+1.0,t)))
def _cam_f(C,f): c=C.scaled(f); c.c=c.c-np.array([0,0,ZP-10.+.0])+np.array([0,0,6.]) ; return c
T_LO=9.70
def h_lo(t): u=max(0,t-T_LO); return 4.6*u**2.05
def sB2(t):
    h=h_lo(t); u=(t-9.2)/2.15; k=lerp(.565,.60,ease(9.2,11.3,t)); z=lerp(80,90,ease(9.6,11.4,t)); c=CTP.pr((0,0,z)); M=view(c[0]+40,c[1],k,t,3.2,2.6); C=vcam(M); Mv=pose((0,0,ZP+h)); fr=(t-(T_LO-2.35))*30
    img=warp(E('t_env'),M,border=cv2.BORDER_REFLECT_101)[...,:3]; L=firepos(Mv,L_=max(10,min(60,ZP+h)),I=11000); sm=smoke('lanz',fr,M,0,L,1.,sigma=1.15,ero=.70,ns=.115,warp=7.,split=DT-4)
    img=ground_shadow(img,np.maximum(sm[0],sm[1]),M,.45); img=over(img,sm[0]); img=over(img,warp(E('t_tor'),M)); img=over(img,warp(E('g_car'),M)); img=img+firelit(M,ZP+h*.6)[0]*1.5
    pl=jets(Mv,EB,min(70,30+ZP+h),1.1,fl=.12,t=t,ap=1.2,far=.55,fr=4.4); fl=plumes(pl,C,t,zg=.5); img=img+fl
    Mr=M.copy(); Mr[1,2]-=h*13.58*k; el=warp(E('g_coh'),Mr).copy(); a=min(1,h/30); Mf=Mr.copy(); M2=Mr.copy(); M2[:,:2]*=2; f0=warp(E('g_coh_f0'),M2); el[...,:3]+=f0[...,:3]*.50*el[...,3:4]; img=over(img,el)
    # hielo que se desprende
    img=ice(img,t,Mv,C,110,T_LO-.9,.42); img=over(img,sm[1]); g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),18); img=shimmer(img,t,2.4,cv2.resize(np.clip(g*2,0,1),(W,H))); img=shimmer(img,t,.55,sc=1.6)
    return img,dict(expo=.80,con=.30,sat=1.2)
def ice(img,t,Mv,C,n=150,t0=T_LO-.9,sc=1.):
    r=np.random.default_rng(6); o=np.zeros((H,W,3),np.float32)
    for i in range(n):
        a0=t0+r.random()*2.2; d=t-a0; th=r.uniform(-3.0,.6); z=r.uniform(20,112); s_=r.uniform(.15,.75); v=r.uniform(.5,3); b=r.uniform(.35,.9)
        if d<0 or d>2.6: continue
        p=xf(Mv,[[4.7*math.cos(th),4.7*math.sin(th),z]])[0]*1.; p=p+np.array([math.cos(th),math.sin(th),0])*v*d; p0=p-np.array([0,0,4.9*d*d]); p1=p-np.array([0,0,4.9*(d+1/60)**2])
        if p0[2]<3: continue
        a,b_=C.pr(p0),C.pr(p1); w_=max(1,int(round(s_*sc*C.F/a[2]*.8))); cv2.line(o,(int(a[0]*8),int(a[1]*8)),(int(b_[0]*8),int(b_[1]*8)),(b,b,b*1.03),w_,cv2.LINE_AA,3)
    al=np.clip(o.max(2,keepdims=True),0,1)*.75; return img*(1-al)+o*.75
def skyp(nm,t,x,y,k=1.): a=E('sk_'+nm); M=np.float32([[k,0,W/2-(720+x)*k],[0,k,H/2-(1280+y)*k]]); return warp(a,M,border=cv2.BORDER_REFLECT_101)[...,:3]
CLK=dict(sun_c=(3.3,3.1,2.75),sky=(.75,.86,1.08),ground=(.42,.44,.46))
def cloudlayer(C,*a,f=.5,bl=.9,**k):
    c=C.scaled(f,round(C.W*f),round(C.H*f)); v=clouds(c,*a,**{**CLK,**k}); return np.maximum(cv2.resize(cv2.GaussianBlur(v,(0,0),bl),(C.W,C.H),interpolation=cv2.INTER_CUBIC),0)
def sB3(t):
    C=cam_b3(t); s_=shake(t,5.5)+vib(t,1.6); p=asc(t); u=(t-11.35)/1.65; img=skyp('b3',t,-60+40*u+s_[0]*.5,60-130*u); C2=object.__new__(Cam); C2.__dict__.update(C.__dict__); C2.cx+=s_[0]; C2.cy+=s_[1]
    img=over(img,cloudlayer(C2,2600,2900,.47,.02,1/150.,(40,20),7,SUNV,reach=9000)); Mv=pose((0,0,p['z']),p['tilt'],p['roll'],zc=40); fl=plumes(jets(Mv,EB,120,1.15,fl=.14,t=t,ap=1.6,far=.5,fr=4.6),C2,t); img=img+fl; g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),20); img=shimmer(img,t,2.6,cv2.resize(np.clip(g*2,0,1),(W,H))); S=np.float32([[1,0,s_[0]],[0,1,s_[1]]]); img=over(img,elem('asc',t,324,390,2,cam_b3,lambda T:(lambda q_:pose((0,0,q_['z']),q_['tilt'],q_['roll'],zc=40))(asc(T)),124.4,.85,S))
    img=ice(img,t,Mv,C2,70,11.0,.40); img=shimmer(img,t,.6,sc=1.8)
    # estela que queda debajo y techo de nubes
    al,sh=veil(t,1.0*ease(12.35,13.02,t)**1.3,3,(60,1500),.9,2.6); img=img*(1-al)+np.float32([1.75,1.72,1.68])*sh*al; img=blur(img,1.8*(1-ease(11.35,11.7,t))); return mblur(img,(shake(t+1/30,5.5)-shake(t,5.5))),dict(expo=.90)
def stars(C,seed=2,n=260): return np.zeros((H,W,3),np.float32)
def bmat(t): p=sep(t); return T4(0,0,-p['d']*.55+36)@R4(p['flip'],'Y')@R4(p['flip']*.16,'X')@T4(0,0,-36)
def cascara(t,hs,C2,near=True):
    """Nube de gas y escarcha que se expande en anillo desde la union; iluminada por el sol."""
    u=hs+.16
    if u<=0: return None
    n=64; R=5.+30*u; dx=4.6*R/n; g=(np.arange(n)+.5-n/2)*dx; X_,Y_=g[None,None,:],g[None,:,None]; Z_=g[:,None,None]; rho=np.sqrt(X_**2+Y_**2); a=np.exp(-((rho-R)/(.34*R))**2-((Z_+.12*R)/(.42*R))**2)+.35*np.exp(-(rho/(.8*R))**2-(Z_/(.5*R))**2)
    d=(np.clip(a,0,1)*235).astype(np.uint8); v=np.zeros((n//2,n//2,n//2,3),np.int8); c=C2.scaled(.2); k=(.05*math.exp(-u*2.6) if near else .10*math.exp(-u*1.2))*min(1,u*5)
    s=volume(d,v,dx,(-n/2*dx,-n/2*dx,71.-n/2*dx),c,sun=SUN_C,sun_c=(2.3,2.2,2.05),sky=(.10,.14,.24),ground=(.10,.14,.20),sigma=k*3.2/R,ero=.95,ns=2.6/R,warp=.42*R,lights=[(0,0,71.,2.5,*(np.float32([1.,.86,.80])*900*math.exp(-u*2)))],fire=1.,seed=5,step=dx*.7,zg=-1e9); return np.maximum(cv2.resize(cv2.GaussianBlur(s,(0,0),1.),(W,H),interpolation=cv2.INTER_CUBIC),0)
def esquirlas(img,t,C,t0,z,n=150,vmax=30.,warm=.25,seed=9,size=.10):
    """Hielo y laminas que saltan de la union: giran y destellan al sol."""
    r=np.random.default_rng(seed); o=np.zeros((H,W,3),np.float32); a=np.zeros((H,W),np.float32)
    for i in range(n):
        ta=t0+r.random()**2*.8; d=t-ta; th=r.uniform(0,6.283); v=vmax*r.uniform(.12,1.)**1.6; vz=r.uniform(-9,6); sz=size*r.uniform(.4,2.6)**1.5; w_=r.uniform(4,30); ph=r.uniform(0,6.28); hot=r.random()<warm; el=r.uniform(.25,1.)
        if d<0 or d>2.8: continue
        f=lambda q:np.array([(4.6+v*q)*math.cos(th),(4.6+v*q)*math.sin(th),z+vz*q]); p,q=C.pr(f(d)),C.pr(f(d+1/60))
        if p[2]<1 or not(-60<p[0]<W+60 and -60<p[1]<H+60): continue
        s=max(.55,sz*C.F/p[2]); fl=abs(math.sin(ph+w_*d)); b=(.25+2.6*fl**6+.5*fl)*(1 if s>1 else s)
        if hot: e=3.2*math.exp(-d*3.2); col=(e*1.3,e*.70,e*.32)
        else: col=(b,b*.98,b*.96)
        P0,P1=(p[:2]*8).astype(int),(q[:2]*8).astype(int)
        if s<2.2 or hot: cv2.line(o,tuple(map(int,P0)),tuple(map(int,P1)),col,max(1,int(round(min(s,3)))),cv2.LINE_AA,3)
        else:
            an=ph+w_*.4*d; u=np.array([math.cos(an),math.sin(an)])*s; w=np.array([-u[1],u[0]])*el*max(.12,fl); c=(p[:2]+q[:2])/2; poly=(np.array([c-u-w,c+u*.8-w*.6,c+u+w,c-u*.5+w*1.1])*8).astype(np.int32); cv2.fillConvexPoly(o,poly,col,cv2.LINE_AA,3); cv2.fillConvexPoly(a,poly,1.,cv2.LINE_AA,3)
    a=np.clip(a,0,1)[...,None]*.9; return img*(1-a)+o
def sC(t):
    C=cam_c(t); near=C_A-1e-6<=t<C_B; p=sep(t); hs,d=p['hs'],p['d']; fk=1+.03*math.sin(t*71)+.03*math.sin(t*43+1); I=float(ss(-.32,-.10,hs))*fk
    s_=shake(t,3.2 if near else 4.)+vib(t,(.6+7*I*math.exp(-max(0,hs)*1.5)) if near else 1.+2.4*(t<13.6)); S=np.float32([[1,0,s_[0]],[0,1,s_[1]]]); C2=object.__new__(Cam); C2.__dict__.update(C.__dict__); C2.cx+=s_[0]; C2.cy+=s_[1]
    U=-DN_C; c=earth_cam(C2,U,74); ax=earth_axes(U,cam_cw(15.).f,.34,.34,30,adv=9*(t-13)); img=up(earth(c.scaled(.6),SUN_C,*ax,expo=.25,clouds_=.42),W,H); bM=bmat(t); zz=72.3+d*.45; nv=T4(0,0,zz); lo,hi,st,sc=(420,463,1,.9) if near else (390,418,2,.75) if t<C_A else (464,512,2,.75)
    sb=elem('sepb',t,lo,hi,st,cam_cc if near else cam_cw,bmat,72.3,sc,S); sn=elem('seps',t,lo,hi,st,cam_cc if near else cam_cw,lambda T:T4(0,0,72.3+sep(T)['d']*.45),52.1,sc,S); f_=.34 if near else .45
    tr=[];de=[]                                      # llamas detras / delante de los cascos
    k33=1-ease(13.42,13.72,t)
    if not near:
        tr+=jets(bM,EB[:3],150,.20,r=1.1,ty=1,ap=22,dia=0,col=(.95,.95,1.05),fl=.12,t=t)
        if k33>0: tr+=jets(bM,EB[3:33:2],150,.13*k33,r=1.3,ty=1,ap=16,dia=0,col=(1.05,.95,.98),fl=.12,t=t)
    if I>0:
        La=min(95,3.6+d*1.5+max(0,d-8)*5); ap_=lerp(1.5,26,ss(4,95,La)); ja=jets(nv,ES[:3],La,(.46 if near else .30)*I,r=.75,ty=1,ap=ap_,dia=0,col=(1.08,.98,.94),fl=.14,t=t)+jets(nv,ES[3:],La,(.40 if near else .24)*I,r=1.15,ty=1,ap=ap_*.62,dia=0,col=(.96,.96,1.04),fl=.14,t=t); tr+=ja
        if d>9: tr.append([0,0,zz-1.5,0,0,-1,3.2,150,.10*I*float(ss(9,24,d)),1,3.3,15,0,.75,.85,1.15])
        fw=nrm((C.c-np.array([0,0,71.]))*[1,1,0]); q0=xf(bM,[[0,0,70.75]])[0]; R3=bM[:3,:3]
        V=I*math.exp(-d/2.6)
        if V>.02:
            for i in range(26): th=i/26*6.2832+.11; dr=np.array([math.cos(th),math.sin(th),-.10+.10*math.sin(i*2.4)]); g=dot3(dr,fw); j_=[*(q0+R3@(dr*[4.5,4.5,0])),*nrm(R3@dr),.34,(3.5+9*V)*(1+.30*math.sin(t*37+i*1.9)),.34*V*(1+.40*math.sin(t*53+i*2.7)),1,rj[i],6.5,0,1.35,.98,.66]; (de if g>.05 else tr).append(j_)
        Q=I*float(ss(.25,1.6,d))*math.exp(-d/11)
        if Q>.02:
            for i in range(20): th=i/20*6.2832+.31; dr=np.array([math.cos(th),math.sin(th),.34+.12*math.sin(i*3.1)]); g=dot3(dr,fw); j_=[*(q0+R3@(np.array([dr[0]*3.6,dr[1]*3.6,.6]))),*nrm(R3@dr),1.0,(8+16*Q)*(1+.2*math.sin(t*29+i*1.3)),.085*Q*(1+.3*math.sin(t*41+i*2.1)),1,rj[i+20],9,0,1.10,.96,.92]; (de if g>.05 else tr).append(j_)
        if d>5: de+=[[*x[:8],x[8]*.22,*x[9:]] for x in ja]
    if tr: img=img+plh(tr,C2,t,f_,n=14)
    img=over(img,sb); img=over(img,sn)
    if de: img=img+plh(de,C2,t,f_,n=12)
    if hs>-.16:
        s=cascara(t,hs,C2,near)
        if s is not None: img=over(img,s)
    if I>0:
        z0=(zz+xf(bM,[[0,0,71.]])[0][2])/2; o=C2.pr((0,0,z0)); m=C2.F/o[2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); r_=np.hypot(X-o[0],Y-o[1])/m; g=I*(.35+.65*math.exp(-max(0,d)/7)); img=img+(np.float32([1.05,.95,.98])*g)*(.30*np.exp(-(r_/(2.6+.25*d))**2)+.045*np.exp(-r_/(8+.8*d)))[...,None]
        img=esquirlas(img,t,C2,14.18,71.2,260 if near else 170,34.,size=.055 if near else .09)
    k=1-ease(13.0,13.5,t)
    if k>0: al,sh=veil(t,1.0*k,5,(80,1700),.9,2.6); img=img*(1-al)+np.float32([1.7,1.72,1.78])*sh*al
    k=ease(16.62,17.02,t)
    if k>0: al,sh=veil(t,1.0*k,9,(-60,-1500),.9,2.6); img=img*(1-al)+np.float32([1.5,1.6,1.8])*sh*al
    return img,dict(expo=lerp(1.05,.74,I*math.exp(-max(0,hs)*1.1)) if near else 1.,streak=.30 if near else .22)
dot3=lambda a,b:float(np.dot(a,b))
def sparks(img,t,C,t0,z,I,n=170):
    r=np.random.default_rng(9); o=np.zeros((H,W,3),np.float32)
    for i in range(n):
        a=t0+r.random()*1.1; d=t-a; th=r.uniform(0,6.28); v=r.uniform(6,34); vz=r.uniform(-16,9); br=r.uniform(.4,2.2); w_=r.choice([1,1,2])
        if d<0 or d>1.6: continue
        f=lambda q:np.array([4.5*math.cos(th)+v*q*math.cos(th),4.5*math.sin(th)+v*q*math.sin(th),z+vz*q]); a_,b_=C.pr(f(d)),C.pr(f(d+1/60)); e=br*math.exp(-d*1.6); cv2.line(o,(int(a_[0]*8),int(a_[1]*8)),(int(b_[0]*8),int(b_[1]*8)),(e*1.05,e*.95,e*.85),int(w_),cv2.LINE_AA,3)
    return img+o*I
def sD1(t):
    C=cam_d1(t); p=fall(t); s_=shake(t,6.)+vib(t,1.5+2.5*(t>19.75))+np.array([0.,-168.]); S=np.float32([[1,0,s_[0]],[0,1,s_[1]]]); C2=object.__new__(Cam); C2.__dict__.update(C.__dict__); C2.cx+=s_[0]; C2.cy+=s_[1]; u=(t-17)/3.7; img=skyp('d1',t,40-90*u,-120+250*u); img=over(img,cloudlayer(C2,1750,2100,.50,.014,1/130.,(700,140),6.5,SUNV,reach=9000)); el=elem('cai',t,510,622,2,cam_d1,lambda T:(lambda q_:pose((0,0,q_['z']),q_['tilt'],q_['yaw'],q_['tilt']*.6,zc=36))(fall(T)),72.3,.8,S); I=float(ss(19.75,19.98,t)); Mv=pose((0,0,p['z']),p['tilt'],p['yaw'],p['tilt']*.6,zc=36)
    # condensacion en las rejillas
    if I>0: fl=plumes(jets(Mv,EB[:13],62,1.25*I,fl=.18,t=t,ap=1.5,far=.35*I,fr=3.2),C2,t); img=img+fl; g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),20); hz=cv2.resize(np.clip(g*2,0,1),(W,H))
    if I>0: img=shimmer(img,t,2.6,hz)
    img=over(img,el)
    img=shimmer(img,t,.5,sc=1.8); k=1-ease(17.0,17.5,t); al,sh=veil(t,1.0*k,9,(-60,-1500),.9,2.6); img=img*(1-al)+np.float32([1.6,1.68,1.8])*sh*al; img=blur(img,2.2*float(ss(17.55,17.7,t)*(1-ss(17.75,18.1,t)))); return mblur(img,shake(t+1/30,6.)-shake(t,6.)),dict(expo=.92+.0*I)
def sD2(t):
    img,M,p=tower_scene(t,True); k=ease(26.5,27.0,t)
    if k>0: al,sh=veil(t,1.02*k,13,(420,-420),1.15,3.4); img=img*(1-al)+np.float32([1.6,1.6,1.62])*sh*al
    return img,dict(expo=.75,con=.34,sat=1.22)
def sE(t):
    C=cam_e(t); s_=shake(t,2.2); S=np.float32([[1,0,s_[0]],[0,1,s_[1]]]); C2=object.__new__(Cam); C2.__dict__.update(C.__dict__); C2.cx+=s_[0]; C2.cy+=s_[1]; U=-DN_E; ax=earth_axes(U,cam_e(30.).f,.34,.40,60,adv=16*(t-27)); img=up(earth(earth_cam(C2,U,215).scaled(.6),SUN_E,*ax,expo=.36,clouds_=.42),W,H); el=full(E(f'orb_{int(np.clip(round(t*30),804,963)):04d}',4),.8,S); img=over(img,el)
    k=1-ease(27.0,27.45,t)
    if k>0: al,sh=veil(t,1.02*k,13,(420,-420),1.15,3.4); img=img*(1-al)+np.float32([1.45,1.5,1.6])*sh*al
    img=sunflare(img,C2,U,ease(31.0,31.9,t),t); cnt=sum(1 for i in range(NSAT) if t>=sat_t0(i)+.12); return img,dict(expo=1.,cnt=cnt,streak=.25)
def sunflare(img,C,U,k,t,col=(1.2,1.0,.85)):
    if k<=0: return img
    c=earth_cam(C,U,215); d=nrm(c.f-np.dot(c.f,U)*U+.0*U); ang=math.acos(6371/6586); v=nrm(d*math.cos(ang-.006)-U*math.sin(ang-.006)); v=v+c.r*-.13; p=c.pr(c.c+v*1000); Y,X=np.mgrid[0:H,0:W].astype(np.float32); X=X-p[0]; Y=Y-p[1]; r=np.hypot(X,Y)+1
    g=22*np.exp(-(r/(12+40*k))**2)+1.9*np.exp(-r/(40+120*k))+.16*np.exp(-r/(260+500*k))+1.5*max(0,k-.86)/.14*k; a=np.arctan2(Y,X); g=g*(1+.35*np.cos(a*6+.4)**8*np.exp(-r/420)); g=g+3.*np.exp(-np.abs(Y)/(2+5*k))*np.exp(-np.abs(X)/(160+520*k)); return img+np.float32(col)*(g*k**1.6)[...,None]
# ------------------------------------------------ reentrada: capa de plasma que envuelve el borde de barlovento
def fbm3(x,y,z,o=4):
    r=0; a=.55
    for i in range(o): r=r+a*n3(x,y,z); x,y,z=x*2.03+7.1,y*2.03+3.7,z*1.6+1.3; a*=.52
    return r
def n3(x,y,z):
    n=NOISE; f=lambda v:np.floor(v); X,Y=f(x),f(y); Z=math.floor(z); a,b,c=x-X,y-Y,z-Z; a=a*a*(3-2*a); b=b*b*(3-2*b); c=c*c*(3-2*c); X=X.astype(np.int32)&127; Y=Y.astype(np.int32)&127; X1=(X+1)&127; Y1=(Y+1)&127
    g=lambda k:(n[k&127][Y,X]*(1-a)+n[k&127][Y,X1]*a)*(1-b)+(n[k&127][Y1,X]*(1-a)+n[k&127][Y1,X1]*a)*b; return g(Z)*(1-c)+g(Z+1)*c
def sF(t):
    C=cam_f(); f3=(t*30-954)/3; i=int(np.clip(math.floor(f3),0,43)); w_=float(np.clip(f3-i,0,1)); f0,f1=954+3*i,954+3*min(i+1,43); cold=E(f'pf_{f0:04d}',6)*(1-w_)+E(f'pf_{f1:04d}',6)*w_; hot=E(f'pc_{f0:04d}',6)*(1-w_)+E(f'pc_{f1:04d}',6)*w_; cold,hot=(cv2.resize(a,(C.W,C.H),interpolation=cv2.INTER_CUBIC) for a in(cold,hot))
    k=ease(32.0,34.0,t); g=.12+.88*k; fade=ease(35.5,36.1,t); fl=1+.040*math.sin(t*7.3)+.028*math.sin(t*13.1+1)+.014*math.sin(t*31); vb=vib(t,.5+3.2*k)+shake(t,3); S=np.float32([[1,0,-32+vb[0]],[0,1,-57+vb[1]]])
    q=.25; hh,ww=int(C.H*q),int(C.W*q); al=cv2.resize(cold[...,3],(ww,hh),interpolation=cv2.INTER_AREA); Y,X=np.mgrid[0:hh,0:ww].astype(np.float32); u,v=X/ww,Y/ww
    # direccion del aire en imagen: de barlovento (+X) a sotavento (-X)
    a_,b_=C.pr((0,6,4.)),C.pr((-1.,6,4.)); d=nrm((b_-a_)[:2]); n_=np.array([-d[1],d[0]]); s_=(u*d[0]+v*d[1]); m=(u*n_[0]+v*n_[1])
    # distancia al casco medida a favor del viento: estela pegada al borde + onda delante
    dist=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5)/ww; lee=cv2.GaussianBlur(al,(0,0),14); 
    wind=np.zeros_like(al); acc=al.copy()
    for j in range(26): M_=np.float32([[1,0,d[0]*5],[0,1,d[1]*5]]); acc=cv2.warpAffine(acc,M_,(ww,hh))*.93; wind=np.maximum(wind,acc)
    wp=fbm3(s_*2.2-t*1.4,m*3.2,t*.55,3); f1_=fbm3(s_*3.0-t*4.2+wp*.8,m*15+wp*2.0,t*.9,4); f2_=fbm3(s_*7.-t*9.+wp*1.2,m*42+wp*3.5,t*1.7+9,3); st=np.clip(.62+.60*f1_+.34*f2_,0,2)
    e=np.exp(-dist/.030); e2=np.exp(-dist/.13); e3=np.exp(-dist/.42); w2=cv2.GaussianBlur(wind,(0,0),6)
    I1=(e*2.6+w2*.9*st)*g; I2=(e2*1.05*(.5+.6*st)+w2*.75*st**1.4)*g; I3=e3*(.30+.42*st)*g
    pl=np.float32([1.35,1.02,1.05])*(I1*e)[...,None]*1.5+np.float32([1.70,.56,.34])*(I1*.55+I2*.60)[...,None]+np.float32([1.10,.26,.66])*(I2*.55)[...,None]+np.float32([.44,.15,.78])*(I3*1.0)[...,None]; pl*=fl; pl=cv2.resize(np.float32(pl),(C.W,C.H),interpolation=cv2.INTER_CUBIC)
    # Tierra al fondo, oscura, con borde azul; luego cielo que aclara
    U=nrm(np.array([-.80,-.12,.62])); c=earth_cam(C.scaled(.3),U,78); sn=nrm(U*.10+np.array([.0,.95,-.2])*.99); bg=up(earth(c,sn,*earth_axes(U,C.f,.45,.45,20,adv=30*(t-32)),expo=.22*(1-.6*k)),C.W,C.H); blue=np.linspace(0,1,C.H)[:,None,None]*np.float32([.16,.14,.08])+np.float32([.13,.27,.56]); bg=bg*(1-fade)+blue*fade; im=bg+pl*(1-fade)
    el=cold.copy(); el[...,:3]=cold[...,:3]*(1.15+3.4*fade)+hot[...,:3]*(3.2*g*fl*(1-fade)); im=over(im,el); im=im+cv2.resize(cv2.GaussianBlur(cv2.resize(pl*(1-el[...,3:4]),(C.W//4,C.H//4),interpolation=cv2.INTER_AREA),(0,0),9),(C.W,C.H))*(.10*(1-fade)); im=embers(im,t,C,d,g*(1-fade)); img=warp(im,S,border=cv2.BORDER_REPLICATE)
    a0=1-ease(32.0,32.45,t); img=img+np.float32([2.6,1.3,.95])*(a0**1.7); 
    if fade>0: ak,sh=veil(t,.80*math.sin(math.pi*min(1,ease(35.45,36.3,t))),17,(300,-900),.5,1.6); img=img*(1-ak)+np.float32([1.2,1.3,1.5])*sh*ak
    return dirt(img,t),dict(expo=lerp(1.1,.85,k),streak=.15)
def embers(img,t,C,d,g,n=70):
    r=np.random.default_rng(12); o=np.zeros_like(img)
    for i in range(n):
        per=r.uniform(.5,1.3); ph=((t+r.random()*9)%per)/per; x0,y0=r.uniform(-.1,.8)*C.W,r.uniform(.0,1.05)*C.H; L_=r.uniform(500,1500); p=np.array([x0,y0])+d*L_*ph+np.array([0,1])*r.normal(0,60)*ph; e=r.uniform(.4,2.4)*g*(1-ph)*min(1,ph*8); q=p+d*L_/per/60; cv2.line(o,(int(p[0]*8),int(p[1]*8)),(int(q[0]*8),int(q[1]*8)),(e*1.4,e*.75,e*.45),1 if r.random()<.75 else 2,cv2.LINE_AA,3)
    return img+cv2.GaussianBlur(o,(0,0),.8)
def dirt(img,t):
    """Lente sucio: motas y vetas que solo se ven con luz alrededor."""
    if 'dirt' not in _h:
        r=np.random.default_rng(31); a=np.zeros((H,W),np.float32)
        for i in range(120): x,y=r.integers(0,W),r.integers(0,H); s_=float(r.uniform(3,20)); b=np.zeros((90,90),np.float32); cv2.circle(b,(45,45),int(s_),1.,-1,cv2.LINE_AA); b=cv2.GaussianBlur(b,(0,0),s_*.28+.8)*r.uniform(.15,.8); y0,x0=max(0,y-45),max(0,x-45); y1,x1=min(H,y+45),min(W,x+45); a[y0:y1,x0:x1]=np.maximum(a[y0:y1,x0:x1],b[:y1-y0,:x1-x0])
        for i in range(9): p=r.uniform(0,1,(2,2))*[W,H]; q=np.zeros((H,W),np.float32); cv2.line(q,tuple(int(v) for v in p[0]),tuple(int(v) for v in p[0]+(p[1]-p[0])*.35),.5,2,cv2.LINE_AA); a=np.maximum(a,cv2.GaussianBlur(q,(0,0),1.6))
        _h['dirt']=a[...,None]
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(img,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),22),(W,H)); return img*(1-.10*_h['dirt'])+g*_h['dirt']*.22
def sG1(t):
    C=cam_g1(t); p=belly(t); s_=shake(t,5.5)+vib(t,1.2+2.2*(t>38.55)); S=np.float32([[1,0,s_[0]],[0,1,s_[1]]]); C2=object.__new__(Cam); C2.__dict__.update(C.__dict__); C2.cx+=s_[0]; C2.cy+=s_[1]; u=(t-36)/4.5; img=skyp('g1',t,-90+170*u,-150+290*u)
    Cc=object.__new__(Cam); Cc.__dict__.update(C2.__dict__); Cc.c=np.array([0,0,0.]); Cc.F=C2.F*.55; Cc.cy=C2.cy+ -520*u+200; Cc.cx=C2.cx+130*u; img=over(img,cloudlayer(Cc,1800,2250,.50,.010,1/210.,(420,60),10,sv(13,-118),reach=9000,sun_c=(3.5,2.35,1.55),sky=(.62,.64,.82),ground=(.36,.33,.34))); M=R4(p['bank'],'X')@R4(p['ang'],'Y')@T4(0,0,-24); I=float(ss(38.55,38.8,t)); el=full(E(f'vol_{int(np.clip(round(t*30),1074,1216)):04d}',4),.8,S); el=el.copy(); c_=el[...,:3]; l_=c_.mean(2,keepdims=True)/np.maximum(el[...,3:4],.02); sa=np.clip((c_[...,:1]-c_[...,2:3])/np.maximum(c_.max(2,keepdims=True),1e-3)*3.,0,1); el[...,:3]=c_*(1-sa*(1-np.float32([.325,.375,.505])*(.55+1.3*np.clip(l_/.55,0,1)))); hz=None
    if I>0: fl=plumes(jets(M,ES[:3],lerp(8,62,I),2.3*I,r=.76,fl=.2,t=t,ap=1.6,far=.30*I,fr=2.0),C2,t); img=img+fl; g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),20); hz=cv2.resize(np.clip(g*2,0,1),(W,H))
    if hz is not None: img=shimmer(img,t,2.6,hz)
    img=over(img,el)
    img=shimmer(img,t,.5,sc=1.8); a0=1-ease(36.0,36.35,t)
    if a0>0: ak,sh=veil(t,.80*a0,17,(300,-900),.5,1.6); img=img*(1-ak)+np.float32([1.5,1.58,1.7])*sh*ak
    return mblur(img,shake(t+1/30,5.5)-shake(t,5.5)),dict(expo=.98,con=.22,sat=1.12)
def sG2(t):
    img,M,p=tower_scene(t,False); k=ease(45.2,48.0,t)
    if k>0: oc=warp(E('t_ocaso'),M,border=cv2.BORDER_REFLECT_101)[...,:3]; img=img*(1-k)+oc*k*1.0; img=shimmer(img,t,.3,sc=1.6)*1. if False else img; img=beacons(img,M,t,k)
    return img,dict(expo=lerp(.86,1.42,k),con=lerp(.24,.10,k),sat=lerp(1.16,1.12,k))
def beacons(img,M,t,k):
    b=max(0,math.sin(t*2*math.pi*.75))**3*k
    for p in((-18.2+5,-5,149),(-18.2-5,-5,149),(-12.7,5,96),(-12.7,-5.5,60)): q=CTP.pr(p); x,y=M[0,0]*q[0]+M[0,2],M[1,1]*q[1]+M[1,2]; X,Y=int(x),int(y); r=60; Y0,Y1,X0,X1=max(0,Y-r),min(H,Y+r),max(0,X-r),min(W,X+r); yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); d=np.hypot(xx-x,yy-y); img[Y0:Y1,X0:X1]+=np.float32([3.2,.10,.05])*(b*(np.exp(-(d/2.4)**2)*3+.10*np.exp(-d/9)))[...,None]
    return img
SC_=[(0,4,sA),(4,CUT['B1'],sB0),(CUT['B1'],CUT['B2'],sB1),(CUT['B2'],CUT['B3'],sB2),(CUT['B3'],13,sB3),(13,17,sC),(17,20.7,sD1),(20.7,27,sD2),(27,32,sE),(32,36,sF),(36,40.5,sG1),(40.5,50.1,sG2)]
def contraste(img,k,p=.42):
    l=np.maximum(img@np.float32([.25,.6,.15]),1e-4); return img*(np.clip(l/p,.05,2.2)**k)[...,None]
def lineal(t):
    for a,b,f in SC_:
        if a-1e-6<=t<b-1e-6: return f(t)
def cuadro(t,txt=True):
    img,o=lineal(t); img=np.nan_to_num(np.maximum(img,0)); img=sat(img,o.get('sat',1.13)); img=contraste(img,o['con']) if o.get('con') else img; img=glare(img,k=.045,th=1.9,streak=o.get('streak',.06)); img=lens(img,.0007,.20); f=float(ss(49.5,49.97,t)); img=img*(1-f)
    im=grade(img,o.get('expo',1.),grain=.008,seed=int(round(t*30)))
    if txt:
        import textos as X; im=X.poner(im,t,o.get('cnt'),1-f)
    return im
if __name__=='__main__':
    m=sys.argv[1]
    if m=='cuadro':
        import time,traceback
        for x in sys.argv[2:]:
            a=time.time()
            try: cv2.imwrite(f'out/n_{float(x):05.2f}.jpg',cuadro(float(x)),[1,93]); print(x,round(time.time()-a,2),flush=True)
            except Exception as e: print('FALLO',x,repr(e)[:200],[ (q.name,q.lineno) for q in traceback.extract_tb(e.__traceback__)[-3:]],flush=True)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); fn=f'cache/v2_{a:04d}.mp4'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','9','-g','1','-pix_fmt','yuv420p','-threads','2',fn+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(cuadro(i/30).tobytes())
        p.stdin.close(); p.wait(); os.rename(fn+'.tmp.mp4',fn); print('tramo',a,b,flush=True)
