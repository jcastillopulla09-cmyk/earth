"""Efectos 2D: ruido, llamas, humo simulado, plasma, textos."""
import numpy as np, cv2, json, os, math
from scipy import fft as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
W,H=1080,1920; f32=np.float32
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,u): return a+(b-a)*u
def fbm(n,beta,seed):
    r=np.random.default_rng(seed); k=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)); k[0,0]=1
    F=np.fft.fft2(r.standard_normal((n,n)))*k**(-beta/2); F[0,0]=0; x=np.fft.ifft2(F).real; x=(x-x.mean())/x.std(); return x.astype(f32)
N1=fbm(1024,2.6,1); N2=fbm(1024,2.2,2); N3=fbm(1024,3.2,3); N4=fbm(512,1.6,4)
XX,YY=np.meshgrid(np.arange(W,dtype=f32),np.arange(H,dtype=f32)); hx,hy=XX[::2,::2],YY[::2,::2]
def samp(n,x,y): m=n.shape[0]-1; x,y=np.broadcast_arrays(x,y); return cv2.remap(n,np.mod(x,m).astype(f32),np.mod(y,m).astype(f32),cv2.INTER_LINEAR)
_c={}
def el(nm):
    if nm not in _c:
        if len(_c)>70: _c.clear()
        a=cv2.imread(f'cache/el/{nm}.png',-1).astype(f32)/255
        if a.shape[2]==4: a[...,:3]*=a[...,3:]
        _c[nm]=a
    return _c[nm]
def meta(nm): return json.load(open(f'cache/el/{nm}.json'))
def over(cv,a,k=1.):
    al=a[...,3:]*k; cv*=1-al; cv+=a[...,:3]*k; return cv
OPACO=lambda a:a[0,0,3]>.99 and a[-1,-1,3]>.99 and a[0,-1,3]>.99
def place(cv,a,M,k=1.,light=None,gain=1.):
    """M: matriz 2x3 elemento->cuadro. light: mapa aditivo (H,W,3) enmascarado por el alfa."""
    if a.shape[2]==3 or OPACO(a): cv[:]=cv2.warpAffine(a[...,:3],M,(cv.shape[1],cv.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); return cv
    x=cv2.warpAffine(a,M,(cv.shape[1],cv.shape[0]),flags=cv2.INTER_LINEAR)

    c=x[...,:3]*gain
    if light is not None: c=c+light*x[...,3:]*(c*1.4+.10*x[...,3:])
    cv*=1-x[...,3:]*k; cv+=c*k; return cv
def aff(src,dst,scale=1.,rot=0.):
    """Escala+giro alrededor de src llevandolo a dst. rot en grados, horario en pantalla."""
    a=math.radians(rot); c,s=math.cos(a)*scale,math.sin(a)*scale
    return np.array([[c,-s,dst[0]-c*src[0]+s*src[1]],[s,c,dst[1]-s*src[0]-c*src[1]]],f32)
def apply(M,p): return M[:,:2]@np.array(p[:2])+M[:,2]
def glow(cv,p,r,col,k=1.,asp=1.):
    x0,x1,y0,y1=int(max(0,p[0]-3*r)),int(min(cv.shape[1],p[0]+3*r)),int(max(0,p[1]-3*r*asp)),int(min(cv.shape[0],p[1]+3*r*asp))
    if x1<=x0 or y1<=y0: return
    yy,xx=np.ogrid[y0:y1,x0:x1]; g=np.exp(-((xx-p[0])/r)**2-((yy-p[1])/(r*asp))**2).astype(f32); cv[y0:y1,x0:x1]+=g[...,None]*np.array(col,f32)*k
def glowmap(p,r,col,k): m=np.zeros((H,W,3),f32); glow(m,p,r,col,k); return m
def flame(cv,p,w,L,ang,t,k=1.,spread=.5,dia=0.,kind='mar',seed=0):
    """Chorro: p salida, w semiancho, L largo (px), ang grados desde 'abajo'. BGR."""
    if k<=0.01 or L<3: return
    n,m=128,420; v=np.linspace(0,1,m,dtype=f32)[:,None]; u=np.linspace(-3,3,n,dtype=f32)[None]
    sp=1+spread*v; nx=u*26+seed*97; nv=v*L*.42-t*2100
    turb=samp(N1,nx,nv*.55+seed*31); t2=samp(N2,nx*1.9+300,nv*1.2)
    uu=u+turb*(.10+.38*v)*(.6 if kind=='vac' else 1); r=np.abs(uu)/sp
    fin=smooth(1-v,0,.45); fade=(1-v)**(1.15 if kind!='vac' else 1.8)*smooth(v,0,.012)*(.4+.6*fin)
    core=np.exp(-(r/.50)**2)*np.exp(-v*2.3)*fin; body=np.exp(-(r/.95)**2)*(.78+.22*t2)*fade; edge=np.exp(-((r-.85)/.40)**2)*fade
    d=0
    if dia>0: d=dia*np.clip(np.cos(v*L/(w*2.1)*np.pi*2/1.35),0,1)**3*np.exp(-(r/.42)**2)*np.exp(-v*L/(w*9))
    if kind=='vac': I=body[...,None]*np.array([.95,.66,.55],f32)*.42+core[...,None]*np.array([1.2,1.05,1.],f32)*.8+edge[...,None]*np.array([.6,.30,.36],f32)*.22
    else:
        warm=smooth(v,.03,.45); mid=(1-warm)[...,None]*np.array([1.05,.78,.70],f32)+warm[...,None]*np.array([.36,.62,1.12],f32)
        I=core[...,None]*np.array([1.5,1.42,1.38],f32)+body[...,None]*mid*1.05+edge[...,None]*np.array([.62,.28,.46],f32)*.42*(1-.5*warm)[...,None]
    if dia>0: I=I+d[...,None]*np.array([1.2,1.05,.95],f32)
    I=I*(k*(.94+.06*math.sin(t*61+seed)))*smooth(3-np.abs(u),0,1.7)[...,None]
    a=math.radians(ang); c,s=math.cos(a),math.sin(a); sx,sy=w*6/n,L/m
    M=np.array([[c*sx,-s*sy,p[0]-c*sx*n/2],[s*sx,c*sy,p[1]-s*sx*n/2]],f32)
    cv+=cv2.warpAffine(I.astype(f32),M,(cv.shape[1],cv.shape[0]),flags=cv2.INTER_LINEAR)
def bloom(cv,k=.5,thr=.82):
    s=cv2.resize(cv,(W//4,H//4),interpolation=cv2.INTER_AREA); s=np.clip(s-thr,0,1.1)
    b=cv2.GaussianBlur(s,(0,0),5)+cv2.GaussianBlur(s,(0,0),16)*.8+cv2.GaussianBlur(s,(0,0),46)*.7; cv+=cv2.resize(b,(W,H))*k
def heat(cv,p,rw,rh,t,amp=3.):
    x0,x1,y0,y1=[int(v) for v in(max(0,p[0]-rw),min(W,p[0]+rw),max(0,p[1]),min(H,p[1]+rh))]
    if x1-x0<8 or y1-y0<8: return
    a=cv[y0:y1,x0:x1].copy(); X,Y=XX[y0:y1,x0:x1],YY[y0:y1,x0:x1]; n=samp(N2,X*2.2,Y*1.6-t*900); w=np.exp(-((X-p[0])/(rw*.5))**2)*amp
    cv[y0:y1,x0:x1]=cv2.remap(a,(X-x0+n*w).astype(f32),(Y-y0+n*w*.4).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# ------------------------------------------------ humo: fluido incompresible 2D
def sim(name,gw,gh,steps,src,ground=None,light=(-.75,-.66),sub=1,diss=.9985,lift=.02):
    fn=f'cache/humo_{name}.npy'
    if os.path.exists(fn): return
    cv2.setNumThreads(4); X,Y=np.meshgrid(np.arange(gw,dtype=f32),np.arange(gh,dtype=f32)); u=np.zeros((gh,gw),f32); v=u.copy(); d=u.copy(); h=u.copy(); rng=np.random.default_rng(5)
    kx,ky=np.meshgrid(sf.rfftfreq(gw)*2*np.pi,sf.fftfreq(gh)*2*np.pi); k2=kx**2+ky**2; k2[0,0]=1
    adv=lambda q,mx,my:cv2.remap(q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    out=np.lib.format.open_memmap(fn,'w+',np.uint8,(steps,gh,gw,4))
    for i in range(steps):
        for _ in range(sub):
            src(i,X,Y,u,v,d,h,rng)
            v-=lift*d*np.clip(h,0,1.5)
            w=cv2.Sobel(v,cv2.CV_32F,1,0,scale=.125)-cv2.Sobel(u,cv2.CV_32F,0,1,scale=.125); aw=cv2.GaussianBlur(np.abs(w),(0,0),1.5); gx=cv2.Sobel(aw,cv2.CV_32F,1,0); gy=cv2.Sobel(aw,cv2.CV_32F,0,1); l=np.hypot(gx,gy)+1e-4
            u+=.42*gy/l*w; v-=.42*gx/l*w
            U,V=sf.rfft2(u,workers=4),sf.rfft2(v,workers=4); D=(kx*U+ky*V)/k2; u=sf.irfft2(U-kx*D,(gh,gw),workers=4).astype(f32); v=sf.irfft2(V-ky*D,(gh,gw),workers=4).astype(f32)
            if ground is not None: g=int(ground); v[g:]=np.minimum(v[g:],0)*.2; u[g+3:]*=.8
            mx,my=X-u,Y-v; u,v=adv(u,mx,my)*.996,adv(v,mx,my)*.996; d=adv(d,mx,my)*diss; h=adv(h,mx,my)*.985
        # iluminacion: volumen aparente + autosombra
        dd=np.clip(d,0,2.2); q=cv2.GaussianBlur(dd,(0,0),1.2); q2=cv2.GaussianBlur(dd,(0,0),6)
        nx=cv2.Sobel(q,cv2.CV_32F,1,0)*.55+cv2.Sobel(q2,cv2.CV_32F,1,0)*2.6; ny=cv2.Sobel(q,cv2.CV_32F,0,1)*.55+cv2.Sobel(q2,cv2.CV_32F,0,1)*2.6
        sh=np.zeros_like(d)
        for j in(4,9,16,26,40): sh+=cv2.warpAffine(q,np.float32([[1,0,-light[0]*j],[0,1,-light[1]*j]]),(gw,gh))
        L=np.clip(.60-(nx*light[0]+ny*light[1])*-.62,0,1.15)*np.exp(-sh*.13)+.30
        L=np.clip(L,.22,1.08); a=1-np.exp(-dd*2.6)
        col=np.stack([L*.93+.07,L*.945+.035,L*.96+.01],-1); col=np.clip(col,0,1)
        out[i]=np.concatenate([col*255,(a*255)[...,None]],-1).astype(np.uint8)
    out.flush(); cv2.setNumThreads(1); print('humo',name,flush=True)
_s={}
def smoke(name,i):
    if name not in _s: _s[name]=np.load(f'cache/humo_{name}.npy',mmap_mode='r')
    a=_s[name]; return a[int(np.clip(i,0,len(a)-1))].astype(f32)/255
def oversmoke(cv,s,M,k=1.,light=None,tint=(1,1,1)):
    al=s[...,3:]; pm=np.concatenate([s[...,:3]*al*np.array(tint,f32),al],-1); x=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_CUBIC); a=np.clip(x[...,3:],0,1)*k; c=np.clip(x[...,:3],0,2)*k
    if light is not None: c=c+light*a
    cv*=1-a; cv+=c
# ------------------------------------------------ cielo, nubes, tierra
def sky(top,bot,y0=0,y1=H): v=smooth(np.arange(H,dtype=f32),y0,y1)[:,None,None]; return np.broadcast_to(np.array(top,f32)*(1-v)+np.array(bot,f32)*v,(H,W,3)).astype(f32).copy()
def clouds(ox,oy,sc=1.,cov=.4,soft=1.2,seed=0):
    """Nubes con volumen a media resolucion -> (rgb, alfa)."""
    x,y=(hx-540)/sc+ox+seed*211,(hy-960)/sc+oy; w=samp(N3,x*.22,y*.22)*34
    f=lambda a,b:samp(N1,a*.34+w,b*.52+w*.5)*.78+samp(N2,a*1.15,b*1.6)*.26
    n=f(x,y); s=f(x-26,y-30); a=smooth(n,1-2*cov,1-2*cov+soft); L=np.clip(.80+(n-s)*.30-.10*a,.45,1.05)
    c=np.stack([L*.95+.05,L*.965+.025,L*.98],-1); return cv2.resize(c,(W,H)),cv2.resize(a,(W,H))[...,None]
E=[None]
def earth(cv,cx,cy,R,rot=0.,bright=1.,atm=1.,src=(4000,4000),blur=0):
    """Disco de la Blue Marble de NASA como horizonte real. src: punto de la foto que cae en el centro."""
    if E[0] is None: a=cv2.imread('cache/earth.jpg'); g=cv2.resize(a,(1000,1000),interpolation=cv2.INTER_AREA).max(2)>18; xs=np.where(g.any(0))[0]; ys=np.where(g.any(1))[0]; E[0]=(a,(xs[0]+xs[-1])*4.,(ys[0]+ys[-1])*4.,(xs[-1]-xs[0]+ys[-1]-ys[0])*2.)
    a,ex,ey,er=E[0]; M=aff((ex,ey),(cx,cy),R/er,rot); x=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR).astype(f32)/255
    if blur: x=cv2.GaussianBlur(x,(0,0),blur)
    r=np.hypot(XX-cx,YY-cy)/R; m=smooth(r,1.001,.997)[...,None]; x=np.clip(x*1.12-.02,0,1)**1.05*bright; lim=np.exp(-np.clip(1-r,0,1)/.035)[...,None]; x=x*(1-.35*lim)+lim*np.array([.95,.62,.34],f32)*.62*atm*bright
    cv*=1-m; cv+=x*m; o=np.exp(-np.clip(r-1,0,1)/.0085)[...,None]*(1-m); cv+=o*np.array([1.,.60,.26],f32)*.95*atm
def stars(cv,k=1.):
    r=np.random.default_rng(9)
    for x,y,b in zip(r.integers(0,W,230),r.integers(0,H,230),r.random(230)**3): cv2.circle(cv,(int(x),int(y)),1,(float(.75*b*k),)*3,-1,cv2.LINE_AA)
# ------------------------------------------------ textos
FONT='fonts/Montserrat.ttf'
def font(sz,wt=b'ExtraBold'): f=ImageFont.truetype(FONT,sz); f.set_variation_by_name(wt); return f
_t={}
def text(parts,sz,wt=b'ExtraBold',track=0,shadow=.75):
    """parts: [(texto,color RGB)] -> BGRA premultiplicado con sombra suave."""
    key=(tuple(parts),sz,wt,track)
    if key not in _t:
        f=font(sz,wt); wd=sum(f.getlength(ch)+track for s,_ in parts for ch in s) if track else sum(f.getlength(s) for s,_ in parts); p=46; im=Image.new('RGBA',(int(wd)+2*p,int(sz*1.35)+2*p)); a=Image.new('L',im.size); d=ImageDraw.Draw(im); da=ImageDraw.Draw(a); x=p
        for s,c in parts:
            for q in(s if track else [s]): d.text((x,p),q,font=f,fill=(*c,255)); da.text((x,p),q,font=f,fill=255); x+=f.getlength(q)+track
        s1=np.asarray(a.filter(ImageFilter.GaussianBlur(11)),f32)/255; s2=np.asarray(a.filter(ImageFilter.GaussianBlur(3)),f32)/255; sh=np.clip(s1*1.15*shadow+s2*.45*shadow,0,.85)
        r=np.asarray(im,f32)/255; al=r[...,3]; _t[key]=np.dstack([r[...,2]*al,r[...,1]*al,r[...,0]*al,al+sh*(1-al)])
    return _t[key]
def puttext(cv,im,cx,cy,k=1.,sc=1.,left=False):
    if k<=0: return
    h,w=im.shape[:2]; c=(46,h/2) if left else (w/2,h/2); x=cv2.warpAffine(im,aff(c,(cx,cy),sc),(W,int(h*sc)+8),flags=cv2.INTER_LINEAR) if False else None
    M=aff(c,(cx,cy),sc); y0=max(0,int(cy-h*sc/2-4)); y1=min(H,int(cy+h*sc/2+4)); M[1,2]-=y0; x=cv2.warpAffine(im,M,(W,y1-y0),flags=cv2.INTER_LINEAR); r=cv[y0:y1]; r*=1-x[...,3:]*k; r+=x[...,:3]*k
# ------------------------------------------------ nubes de vapor con volumen (campo de alturas de esferas)
def puffs(cv,ps,k=1.,light=None,tint=(1,1,1),amb=(.735,.675,.625),dens=1.,sun=(-.62,-.62,.48)):
    """ps: lista (x,y,r,z,semilla,alfa) en px del cuadro."""
    hh,ww=H//2,W//2; Z=np.full((hh,ww),-1e4,f32); T=np.ones((hh,ww),f32); Q=np.zeros((hh,ww),f32)
    for x,y,r,z,s,a in ps:
        x,y,r,z=x/2,y/2,r/2,z/2; R=r*1.35; x0,x1,y0,y1=int(max(0,x-R)),int(min(ww,x+R+1)),int(max(0,y-R)),int(min(hh,y+R+1))
        if x1-x0<2 or y1-y0<2 or a<.01: continue
        X=(np.arange(x0,x1,dtype=f32)-x)[None]/r; Y=(np.arange(y0,y1,dtype=f32)-y)[:,None]/r; g=62.
        n=samp(N3,X*g*1.3+s*137,Y*g*1.3+s*71)*.15+samp(N1,X*g*.8+s*57,Y*g*.8+s*191)*.10+samp(N2,X*g*1.2+s*31,Y*g*1.2+s*11)*.028
        d2=X*X+Y*Y; h=1-d2+n*1.5; m=smooth(h,.0,.62); q=z+r*(np.sqrt(np.clip(h,0,1.6))+n*.55); S=Z[y0:y1,x0:x1]
        ok=(h>.02)&(q>S); w=np.where(ok,m,0)*min(1,a*1.6); S[:]=np.where(S<-9e3,np.where(ok,q,S),S+(q-S)*w); T[y0:y1,x0:x1]*=1-m*a*.93*dens
    al=1-T; b=Z<-9e3
    if b.all(): return
    k0=(~b).astype(f32); Z=np.where(b,0,Z).astype(f32); zf=cv2.GaussianBlur(Z,(0,0),12)/(cv2.GaussianBlur(k0,(0,0),12)+1e-3); Z=np.where(b,zf,Z).astype(f32); z1=cv2.GaussianBlur(Z,(0,0),1.7); z2=cv2.GaussianBlur(Z,(0,0),7); z3=cv2.GaussianBlur(Z,(0,0),26)
    gx=cv2.Sobel(z1,cv2.CV_32F,1,0,scale=.125)*.75+cv2.Sobel(z2,cv2.CV_32F,1,0,scale=.125)*.7; gy=cv2.Sobel(z1,cv2.CV_32F,0,1,scale=.125)*.75+cv2.Sobel(z2,cv2.CV_32F,0,1,scale=.125)*.7
    L=(-gx*sun[0]-gy*sun[1]+sun[2])/np.sqrt(1+gx*gx+gy*gy); L=smooth(L,-.45,.95); ao=np.clip(1+(z1-z2)*.022+(z2-z3)*.010,.74,1.10)
    c=(np.array(amb,f32)+(np.array([.99,.985,.975],f32)-np.array(amb,f32))*L[...,None])*ao[...,None]*np.array(tint,f32)
    c=cv2.resize(c.astype(f32),(W,H),interpolation=cv2.INTER_CUBIC); a=np.clip(cv2.resize(al.astype(f32),(W,H),interpolation=cv2.INTER_CUBIC),0,1)[...,None]*k
    if light is not None: c=c+light*(.35+.65*cv2.resize(ao.astype(f32),(W,H))[...,None])
    cv*=1-a; cv+=np.clip(c,0,1.6)*a
