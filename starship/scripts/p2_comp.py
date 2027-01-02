"""Parte 2: compositor lineal. Uso: p2_comp.py cuadro t... | tramo a b"""
import sys,os; sys.path.insert(0,'scripts'); import comp as A; from comp import *; import p2_plan as Q; from p2_plan import *; from foco import disco,coc,aplica; from luz import rayos,etalona
D2=f"{R0}/cache/{'p2q' if os.environ.get('PQ') else 'p2'}/"; _k=OrderedDict()
def shake(t,amp=3.,seed=0.):
    """Camara en mano suave: solo oscilaciones lentas, nunca saltos entre cuadros."""
    g=lambda s:sum(a*math.sin(t*w+s*p) for a,w,p in((1,1.13,1.7),(.6,2.31,3.1),(.34,4.7,5.3))); return np.array([g(1+seed),.8*g(2.3+seed)])*amp
def vib(t,a):
    """Vibracion continua y limitada en frecuencia (la de la parte 1 era ruido por cuadro y se percibia como lag)."""
    g=lambda s:math.sin(t*9.7+s*1.9)*.5+math.sin(t*14.9+s*4.3)*.32+math.sin(t*19.1+s*2.7)*.16; return np.array([g(1.),g(2.6)])*a
_sw=None
def shimmer(img,t,amp,mask=None,sc=1.):
    """Ondulacion por aire caliente con avance continuo (sin saltos enteros de textura) y solo donde hay mascara."""
    global _sw
    if amp<=0 or mask is None: return img
    if _sw is None:
        r=np.random.default_rng(8); y,x=np.mgrid[0:512,0:512]; q=np.hypot(np.fft.fftfreq(512)[:,None],np.fft.rfftfreq(512)[None]); _sw=[]
        for i in range(2): f=np.fft.irfft2(np.fft.rfft2(r.normal(0,1,(512,512)))*np.exp(-(q*13.)**2)*(q>.006),s=(512,512)); _sw.append((f/f.std()).astype(np.float32))
    H_,W_=img.shape[:2]; f=lambda n,k,v:cv2.warpAffine(n,np.float32([[1/(6*sc*k),0,(37*k)%512],[0,1/(6*sc*k),(v*t)%512]]),(W_,H_),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_WRAP)
    k=amp*mask; y,x=np.mgrid[0:H_,0:W_].astype(np.float32); return cv2.remap(img,x+(f(_sw[0],1.,20.)+.5*f(_sw[1],.6,27.))*k,y+.5*f(_sw[1],1.,22.)*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
A.shake=shake; A.vib=vib; A.shimmer=shimmer
def X(n,sz=None,keep=14):
    if n in _k: _k.move_to_end(n); return _k[n]
    f=D2+n+'.exr'
    if not os.path.exists(f) and os.environ.get('PQ'): p,i=n.rsplit('_',1); c=sorted(glob.glob(D2+p+'_????.exr')); f=min(c,key=lambda x:abs(int(x[-8:-4])-int(i)))
    a=rexr(f) 
    if sz and a.shape[1]!=sz[0]: a=cv2.resize(a,sz,interpolation=cv2.INTER_CUBIC)
    _k[n]=a
    while len(_k)>keep: _k.popitem(last=False)
    return a
# ------------------------------------------------ interpolacion por flujo optico entre cuadros renderizados
_dis=None
def flujo(a,b):
    global _dis
    if _dis is None: _dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _dis.setUseSpatialPropagation(True)
    g=lambda x:(np.clip((x[...,:3].mean(2)*1.3+x[...,3]*.12),0,1)**.45*255).astype(np.uint8); return _dis.calc(g(a),g(b),None)
def iguala(e,A0,B0,w):
    """Devuelve al cuadro interpolado la nitidez de sus vecinos reales: sin esto alterna nitido y borroso, y se percibe como tirones."""
    d=lambda a:a-cv2.GaussianBlur(a,(0,0),1.1); m=lambda a:float(np.sqrt((np.clip(d(a[...,:3]),-.5,.5)**2).mean())); h=d(e); g=np.clip((m(A0)*(1-w)+m(B0)*w)/max(m(e),1e-6)-1,0,.8)*.82; o=e+h*g; o[...,3]=np.clip(e[...,3],0,1); return np.maximum(o,0)
def entre(pre,t,a0,st,sz):
    """Cuadro t del elemento pre renderizado cada st cuadros desde el cuadro a0."""
    f=t*30; i=a0+st*int(math.floor((f-a0)/st+1e-6)); hay=lambda q:os.path.exists(f'{D2}{pre}_{q:04d}.exr'); j=i+st
    while not hay(i) and i>a0: i-=st
    if f-i>.03:
        while not hay(j) and j<i+6*st: j+=st                 # si falta el cuadro intermedio usa el siguiente disponible
    w=(f-i)/(j-i) if hay(j) else 0.                          # pasado el ultimo cuadro se mantiene
    A0=X(f'{pre}_{i:04d}',sz)
    if w<.02 or os.environ.get('PQ'): return A0
    B0=X(f'{pre}_{j:04d}',sz); k=f'fl_{pre}_{i}_{j}'
    if k not in _k: _k[k]=(flujo(A0,B0),flujo(B0,A0))
    F0,F1=_k[k]; h_,w_=A0.shape[:2]; x,y=np.meshgrid(np.arange(w_,dtype=np.float32),np.arange(h_,dtype=np.float32)); rm=lambda im,fl,q:cv2.remap(im,x-fl[...,0]*q,y-fl[...,1]*q,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    va=lambda fl,q:(np.clip(np.minimum(np.minimum(u:=x-fl[...,0]*q,w_-1-u),np.minimum(v:=y-fl[...,1]*q,h_-1-v))+1,0,1)+1e-3)[...,None]      # lo que entra al cuadro se toma solo del vecino que ya lo tiene
    a,b=va(F0,w)*(1-w),va(F1,1-w)*w; return iguala(np.maximum((rm(A0,F0,w)*a+rm(B0,F1,1-w)*b)/(a+b),0),A0,B0,w)
def cam2(C,s_):
    c=object.__new__(Cam); c.__dict__.update(C.__dict__); c.cx=C.cx+s_[0]; c.cy=C.cy+s_[1]; return c
def aen(im,M,border=cv2.BORDER_CONSTANT): return np.maximum(cv2.warpAffine(im,np.float32(M),(W,H),flags=cv2.INTER_CUBIC,borderMode=border),0)
# ------------------------------------------------ paralaje por profundidad
def paralaje(im,z,C0,C1,it=5,zs=None):
    """Lleva la placa im (camara C0, profundidad z) a la camara C1 por punto fijo."""
    Y,X_=np.mgrid[0:C1.H:2,0:C1.W:2].astype(np.float32); d=((X_-C1.cx)/C1.F)[...,None]*np.float32(C1.r)-((Y-C1.cy)/C1.F)[...,None]*np.float32(C1.u)+np.float32(C1.f); o=np.float32(C1.c-C0.c); r_,u_,f_=(np.float32(v) for v in(C0.r,C0.u,C0.f)); dr,du,df=d@r_,d@u_,d@f_; s0=np.full(X_.shape,60.,np.float32)
    for _ in range(it): x=C0.cx+C0.F*((o@r_)+dr*s0)/((o@f_)+df*s0); y=C0.cy-C0.F*((o@u_)+du*s0)/((o@f_)+df*s0); zz=cv2.remap(z,np.float32(x),np.float32(y),cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); s0=np.maximum((zz-o@f_)/df,.3)
    x=C0.cx+C0.F*((o@r_)+dr*s0)/((o@f_)+df*s0); y=C0.cy-C0.F*((o@u_)+du*s0)/((o@f_)+df*s0); g=lambda v:cv2.resize(np.float32(v),(C1.W,C1.H),interpolation=cv2.INTER_LINEAR); x,y=g(x),g(y); o_=cv2.remap(im,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return o_ if zs is None else (o_,cv2.remap(np.float32(zs),x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE))
def prof(n,sz,cielo=None):
    """Mapa de profundidad suavizado; cielo: profundidad asignada al negro (evita desgarros junto a la nave)."""
    k='pf'+n
    if k not in _k:
        z=X(n,sz)[...,0].copy(); z[(z<=0)|(z>9e4)]=9e4
        if cielo: z[z>=3e4]=cielo; z=np.exp(cv2.GaussianBlur(cv2.erode(np.log(z),np.ones((7,7),np.uint8)),(0,0),5.))
        _k[k]=z
    return _k[k]
def tierra_foto(img,C,d,px,ang,k=1.):
    """Tierra real (foto AS11-44-6552) de px de diametro, girada ang grados."""
    if 'tf' not in _k: a=cv2.cvtColor(cv2.imread(f'{R0}/cache/p2_luna6552.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255; a=np.clip(a[1040:1680,1700:2380]-.02,0,1)**2.1; _k['tf']=cv2.GaussianBlur(a,(0,0),.6)
    a=_k['tf']; _k.move_to_end('tf'); p=C.pr(C.c+nrm(d)*1e4); s=px/608.; f=a if s>.5 else cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); q=f.shape[1]/a.shape[1]; c,n=math.cos(math.radians(ang))*s/q,math.sin(math.radians(ang))*s/q; x0,y0=(2038-1700)*q,(1444-1040)*q; return img+aen(f,[[c,-n,p[0]-c*x0+n*y0],[n,c,p[1]-n*x0-c*y0]])*k
# ------------------------------------------------ Tierra vista desde la Luna
def tierra(img,C,d,px,k=1.,head=20.):
    """Disco terrestre de px de diametro en la direccion de mundo d."""
    d=nrm(d); D_=6371.; F=px/2*384400/D_; o=object.__new__(Cam); o.__dict__.update(C.__dict__); p=C.pr(C.c+d*1e4); n=int(px*1.5)|1; o.f=d; o.r=nrm(np.cross(d,[0,0,1.])); o.u=np.cross(o.r,d); o.r,o.u=o.r,o.u; o.c=-d*384400.; o.F=F*2; o.W=o.H=n*2; o.cx=o.cy=n; e=earth(o,Q.SUN_L if not hasattr(C,'sol') else C.sol,*earth_axes(-d,o.u,.52,.50,head),expo=.30*k,clouds_=.40); e=cv2.resize(e,(n,n),interpolation=cv2.INTER_AREA)
    M=np.float32([[1,0,p[0]-n/2],[0,1,p[1]-n/2]]); Yy,Xx=np.mgrid[0:n,0:n]-n/2+.5; m=np.clip(px/2+1.2-np.hypot(Xx,Yy),0,1).astype(np.float32); return img*(1-aen(m,M))[...,None]+aen(e,M)
SZ1=(1242,2208)
_ini=[]
def fondo_ini():
    """Placa nueva de la apertura: cielo fotografiado + marisma con plantas."""
    if not _ini:
        import cielo_foto as CF
        C=P.cam_t(); a=X('ini',(C.W,C.H)); c_=CF.fondo(C,C.f[:2]/np.hypot(*C.f[:2]),100.,.62)*.66; _ini.append(np.float32(over(c_,a)))
    return _ini[0]
def sS1(t):
    """Nave en los brazos, luz dorada: retoma el final de la parte 1."""
    A._c['h_env']=fondo_ini()
    T=43.75+t*.9; o=A.view
    def v(cx,cy,k,t_,amp=2.6,vv=0.): kk=lerp(.79,.905,ease(-.6,2.5,t)); c=CTP.pr((0,0,SB-.42)); s_=shake(t,2.2)*(1-.6*ease(1.9,2.35,t)); return np.float32([[kk,0,540-c[0]*kk+s_[0]],[0,kk,1080-c[1]*kk+s_[1]]])
    A.view=v; sh_=A.shimmer; A.shimmer=lambda im,*a,**k:im                      # sin motores encendidos no hay ondulacion por calor
    try: img,M,p=tower_scene(T,False)
    finally: A.view=o; A.shimmer=sh_
    k=1-ease(0,.5,t); return blur(img,3.2*k),dict(expo=lerp(1.0,.90,ease(0,.5,t)),con=.20,sat=1.15)
def zcru(n,sz,cielo=3e4):
    """Profundidad sin suavizar, para el desenfoque."""
    k='zc'+n
    if k not in _k: z=X(n,sz)[...,0].copy(); z[(z<=0)|(z>9e4)]=cielo; _k[k]=z
    return _k[k]
def sS2(t):
    C0=cam_l1(1.15); u=(t-2.1)/2.8; C1=cam_l1(1.); C1.c=np.array([lerp(-.10,.10,u),lerp(-63.1,-62.45,u),1.55+.02*u]); s_=shake(t,1.6); C1=cam2(C1,s_); im=X('l1',SZ1)[...,:3]; z=prof('l1_z',SZ1,60.); f=int(np.clip(2*round((t-2.1)*15),0,74))
    w=X(f'l1w_{f:04d}',SZ1); im=im*(1-w[...,3:4])+w[...,:3] if w[...,3].max()>0 else im; img,zz=paralaje(im,z,C0,C1,zs=zcru('l1_z',SZ1))
    img=tierra_foto(img,C1,[.34,1.,.60],36,-76,1.5); foc=1/lerp(1/62.,1/5.75,ease(2.75,3.65,t)); img=aplica(img,coc(zz,foc,15.)); q=np.array([-.95,-57.3,1.1]); a,b=C0.pr(q),C1.pr(q); k=b[2] and (C1.F/b[2])/(C0.F/a[2]); el=aen(X('l1_a',SZ1),[[k,0,b[0]-k*a[0]],[0,k,b[1]-k*a[1]+.8*math.sin(t*2.1)]]); el=disco(np.ascontiguousarray(el),abs(15.*(1/foc-1/5.75))); return over(img,el),dict(tono='luna',brillo=.085,expo=1.95,con=.10,sat=1.06)
def sS3(t): return np.zeros((H,W,3),np.float32),{}
SC2=[(0,2.35,sS1),(2.35,4.7,sS2)]
def lin(t):
    for a,b,f in SC2:
        if a-1e-6<=t<b-1e-6: return f(t)
    return np.zeros((H,W,3),np.float32),{}
DIS=[(2.35,.16)]                                        # fundidos cortos centrados en el corte
def halacion(img,k=.055):
    """Halo rojizo de la pelicula alrededor de las luces fuertes y leve difusion de la optica."""
    s=cv2.resize(np.clip(img-.9,0,6),(W//3,H//3),interpolation=cv2.INTER_AREA).mean(2); h=.65*cv2.GaussianBlur(s,(0,0),3.2)+.35*cv2.GaussianBlur(s,(0,0),9.); h=cv2.resize(h,(W,H),interpolation=cv2.INTER_LINEAR); return img+h[...,None]*np.float32((1.,.30,.09))*k
def revela(t,img,o):
    img=np.nan_to_num(np.maximum(img,0)); img=sat(img,o.get('sat',1.13)); img=contraste(img,o['con']) if o.get('con') else img; img=etalona(img,o.get('tono')); img=halacion(glare(img,k=o.get('brillo',.060),th=1.55,streak=o.get('streak',.05))); return lens(img,.0007,.20)*o.get('expo',1.)
def cuadro(t,txt=True):
    img,o=lin(t); I=revela(t,img,o)
    for c,d in DIS:
        if c-d<t<c+d: a=(t-c+d)/(2*d); a=a*a*(3-2*a); i=[q for q in SC2 if q[0]-1e-6<=c<q[1]-1e-6][0][2]; j=[q for q in SC2 if abs(q[1]-c)<1e-3][0][2]; I=revela(t,*j(t))*(1-a)+revela(t,*i(t))*a
    f=float(ss(49.45,49.95,t)); im=grade(I*(1-f),1.,grain=.0012,seed=int(round(t*30)))
    if txt and os.path.exists('scripts/p2_textos.py'): import p2_textos as T_; im=T_.poner(im,t,1-f)
    return im
if __name__=='__main__':
    sys.modules['p2_comp']=sys.modules['__main__']; import p2_esc, p2_fin
    m=sys.argv[1]
    if m=='cuadro':
        import time,traceback
        for x in sys.argv[2:]:
            a=time.time()
            try: cv2.imwrite(f'out/p_{float(x):05.2f}.jpg',cuadro(float(x)),[1,93]); print(x,round(time.time()-a,2),flush=True)
            except Exception as e: print('FALLO',x,repr(e)[:200],[(q.name,q.lineno) for q in traceback.extract_tb(e.__traceback__)[-3:]],flush=True)
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); fn=f'cache/p2v_{a:04d}.mp4'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','9','-g','1','-pix_fmt','yuv420p','-threads','2',fn+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(cuadro(i/30).tobytes())
        p.stdin.close(); p.wait(); os.rename(fn+'.tmp.mp4',fn); print('tramo',a,b,flush=True)
