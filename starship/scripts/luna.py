"""Terreno lunar: mapas de crateres a cuatro escalas, montes, huellas y rocas; malla polar centrada en la camara."""
from util import *; import cv2, os
f32=np.float32; rg=np.random.default_rng
def _fb(r,n,beta,lo=1.5):
    f=np.fft.rfft2(r.normal(0,1,(n,n))); y=np.fft.fftfreq(n)[:,None]*n; x=np.fft.rfftfreq(n)[None]*n; q=np.hypot(x,y); q[0,0]=1; a=np.fft.irfft2(f*(q>lo)/q**beta,s=(n,n)); return (a/a.std()).astype(f32)
def _mapa(E,n,r0,r1,dens,seed,rug,beta=1.9):
    """Mapa periodico de lado E (m) con crateres de radio r0..r1."""
    f=f'cache/p2_luna_{int(E)}.npy'
    if os.path.exists(f): return np.load(f)
    r=rg(seed); h=_fb(r,n,beta)*rug; px=E/n; N=int(dens); R=r0*(1-r.random(N)*(1-(r0/r1)**1.9))**(-1/1.9); R=np.sort(R)[::-1]; ages=r.random(N)**.6
    for rad,ag in zip(R,ages):
        d=rad*.20*(1.15-ag); k=int(3.0*rad/px)+2; cx,cy=r.integers(0,n,2); y,x=np.mgrid[-k:k+1,-k:k+1].astype(f32); q=np.hypot(x,y)*px/rad; t=np.arctan2(y,x); q=q*(1+.05*np.sin(3*t+r.random()*6)+.03*np.sin(5*t+r.random()*6)); so=.10+.45*ag
        c=-d*np.clip(1-q*q,0,None)**(1.+.5*ag); ri=.24*d*np.exp(-((q-1.02)/(so))**2)*(q>=1.02)+.24*d*np.exp(-((q-1.02)/(.16+.1*ag))**2)*(q<1.02); w=c+ri*np.clip((3.-q)/.8,0,1)
        iy=(np.arange(-k,k+1)+cy)%n; ix=(np.arange(-k,k+1)+cx)%n; h[np.ix_(iy,ix)]+=w
    h-=h.mean(); np.save(f,h.astype(f32)); return h.astype(f32)
MP=None
def maps():
    global MP
    if MP is None: MP=[(26.,_mapa(26.,3072,.035,.9,5200,1,.0045,1.75),.37),(170.,_mapa(170.,3072,.5,7.,2600,2,.045,1.9),1.1),(1100.,_mapa(1100.,2048,4.,50.,1500,3,.55,2.1),2.0),(7000.,_mapa(7000.,2048,40.,420.,700,4,9.,2.2),.6)]
    return MP
def _s(m,E,a,x,y):
    n=m.shape[0]; c,s=math.cos(a),math.sin(a); u=((c*x-s*y)/E*n)%n; v=((s*x+c*y)/E*n)%n; mm=np.pad(m,((0,4),(0,4)),mode='wrap'); sh=u.shape; w=32000; u,v=u.ravel().astype(f32),v.ravel().astype(f32); o=np.empty(u.size,f32)
    for i in range(0,u.size,w): k=u[i:i+w]; o[i:i+w]=cv2.remap(mm,k[None],v[i:i+w][None],cv2.INTER_LINEAR)[0]
    return o.reshape(sh)
def ss_(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
HUE=[]                                                   # huellas: (x,y,angulo,lado)
def huellas(pts,paso=.62,seed=0):
    """Rastro de pisadas a lo largo de una polilinea."""
    r=rg(seed); P=np.asarray(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; i=0
    for s in np.arange(0,L[-1],paso): x,y=np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1]); x1,y1=np.interp(s+.1,L,P[:,0]),np.interp(s+.1,L,P[:,1]); a=math.atan2(y1-y,x1-x) if s+.1<L[-1] else a; l=1 if i%2 else -1; HUE.append((x-math.sin(a)*l*.15+r.normal(0,.03),y+math.cos(a)*l*.15+r.normal(0,.03),a+r.normal(0,.10),l)); i+=1
_DEM=None; GIRO=float(os.environ.get('GIRO','0'))
SITIOS=[('Site01',664,2040,330.),('Site01',280,2008,345.),('Site01',1592,632,345.),('Site23',3768,2136,210.),('Site23',1048,3704,150.)]
ROD=[]                                                   # rodadas del vehiculo: polilineas
def rodadas(pts,ancho=1.96):
    P=np.asarray(pts,float); u=np.linspace(0,1,160); t=np.linspace(0,1,len(P)); k=np.stack([np.interp(u,t,P[:,0]),np.interp(u,t,P[:,1])],1); k=np.stack([np.convolve(np.pad(k[:,i],12,mode='edge'),np.ones(25)/25,'valid') for i in(0,1)],1); ROD.append((k,ancho))
def con_rodadas(x,y,h):
    for k,an in ROD:
        m=(x>k[:,0].min()-2)&(x<k[:,0].max()+2)&(y>k[:,1].min()-2)&(y<k[:,1].max()+2)
        if not m.any(): continue
        from scipy.spatial import cKDTree
        d,i=cKDTree(k).query(np.stack([x[m],y[m]],1)); T=np.gradient(k,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); q=np.stack([x[m],y[m]],1)-k[i]; lat=q[:,0]*-T[i,1]+q[:,1]*T[i,0]; lon=i*np.linalg.norm(k[1]-k[0])+(q*T[i]).sum(1); w=np.abs(np.abs(lat)-an/2); ok=d<2.; s=ss_(.15,.10,w); h[m]+=ok*(-s*(.022-.007*(.5+.5*np.sin((lon+w*1.2)*2*math.pi/.085)))+.010*np.exp(-((w-.17)/.035)**2))
    return h
_SP={}
def _exacta(nm,m,i,j,modo):
    """Interpolacion cubica sin redondeo (cv2.remap redondea a 1/32 de pixel y deja un tramado en laderas lejanas)."""
    from scipy.ndimage import spline_filter,map_coordinates as MC
    if nm not in _SP or _SP[nm][0] is not m: _SP[nm]=(m,spline_filter(m,3,output=f32,mode=modo))
    c=_SP[nm][1]; o=np.empty(j.size,f32); w=1<<20
    for k in range(0,j.size,w): o[k:k+w]=MC(c,[i[k:k+w],j[k:k+w]],output=f32,order=3,mode=modo,prefilter=False)
    return o
SUAVE=.9
def montes(x,y):
    """Relieve real del polo sur lunar (LOLA, NASA GSFC, 5 m/px), girado para que la vista util quede hacia +Y."""
    global _DEM
    s,i0,j0,az=SITIOS[int(os.environ.get('SITIO','0'))]
    if _DEM is None: a=cv2.imread(f'cache/lola/{s}.tif',-1).astype(f32); a=np.nan_to_num(a,nan=float(np.nanmedian(a))); _DEM=cv2.GaussianBlur(a,(0,0),SUAVE); _DEM-=_DEM[i0-3:i0+4,j0-3:j0+4].mean()
    t=math.radians(az+GIRO); c,sn=math.cos(t),math.sin(t); j=j0+(y*c-x*sn)/5.; i=i0+(y*sn+x*c)/5.; return _exacta('dem',_DEM,i.ravel(),j.ravel(),'mirror').reshape(j.shape)   # fuera del mapa el relieve continua en espejo, nunca estirado
def _s3(m,E,a,x,y):
    n=m.shape[0]; c,s=math.cos(a),math.sin(a); return _exacta('m3',m,(((s*x+c*y)/E*n)%n).ravel(),(((c*x-s*y)/E*n)%n).ravel(),'grid-wrap').reshape(x.shape)
def altura(x,y,dr=None):
    x,y=np.asarray(x,float),np.asarray(y,float); M=maps(); lod=lambda a,b:1. if dr is None else ss_(b,a,dr); d=np.hypot(x,y); pl=ss_(18,90,d); le=ss_(1500,300,d)
    h=montes(x,y)*ss_(230,1500,d); h=h+_s(M[2][1],M[2][0],M[2][2],x+133,y+71)*(.10+.75*pl)*lod(4,14)*(.80+.20*le); h=h+_s(M[1][1],M[1][0],M[1][2],x,y)*(.30+.70*pl)*lod(.7,2.6); h=h+_s3(M[3][1],M[3][0],.9,x*1.1+300,y*1.1)*.34*ss_(300,1100,d)
    h=h+_s(M[0][1],M[0][0],M[0][2],x,y)*lod(.06,.30)
    return h-(x*x+y*y)/(2*1737400.)-.0
def con_huellas(x,y,h):
    for (a,b,an,l) in HUE:
        m=(np.abs(x-a)<.4)&(np.abs(y-b)<.4)
        if not m.any(): continue
        u=(x[m]-a)*math.cos(an)+(y[m]-b)*math.sin(an); v=-(x[m]-a)*math.sin(an)+(y[m]-b)*math.cos(an); w=.078*(1+.13*np.cos(u*17-1.0)); q=(np.abs(u/.175)**3.2+np.abs(v/w)**2.6)**(1/2.9); i=ss_(1.22,.80,q); tr=.0055*(.5+.5*np.sin(u*2*math.pi/.030))*ss_(.95,.7,q); rb=.0055*np.exp(-((q-1.38)/.24)**2)*(1+.5*np.sin(v*60+u*41)); h[m]=h[m]-i*(.019-tr)+rb
    return h
FINO=None                                                # (desde, hasta, paso): ladera visible con malla mas fina
def anillos(F,hc,r0,r1=14000,px=.8,mont=15.):
    """Radios con paso proyectado constante en pantalla y tope para las laderas lejanas."""
    o=[r0]
    while o[-1]<r1: q=o[-1]; o.append(q+min(max(px*q*q/(F*hc),.0035*q/2.2 if q<8 else 0),(FINO[2] if FINO and FINO[0]<q<FINO[1] else mont) if q>1500 else 6.))
    return np.array(o)
def malla(c,C,mat,az,hw,na=1500,px=.8,r0=1.):
    """Malla polar: fina en el cono de vista, gruesa alrededor (sombras y rebote)."""
    cx,cy=C.c[0],C.c[1]; hc=C.c[2]-float(altura(np.array([cx]),np.array([cy]))[0]); rr=anillos(C.F,hc,r0,px=px)
    def patch(a0,a1,na_,rr_):
        a=np.linspace(a0,a1,na_); R_,A=np.meshgrid(rr_,a,indexing='ij'); D=np.broadcast_to(np.gradient(rr_)[:,None],R_.shape); x=cx+R_*np.cos(A); y=cy+R_*np.sin(A); h=altura(x,y,np.maximum(D,R_*(a[1]-a[0])*.7)); h=con_huellas(x,y,h) if HUE else h; h=con_rodadas(x,y,h) if ROD else h; n=len(rr_); i,k=np.meshgrid(np.arange(n-1),np.arange(na_-1),indexing='ij'); f=np.stack([i*na_+k,(i+1)*na_+k,(i+1)*na_+k+1,i*na_+k+1],-1).reshape(-1,4); return np.stack([x,y,h],-1).reshape(-1,3),f
    print('malla',len(rr),'x',na,'alto camara',round(hc,2),flush=True); v,f=patch(az-hw,az+hw,na,rr); a=mesh('luna_cerca',v,f,c,mat,True); v,f=patch(az+hw,az-hw+2*math.pi,300,r0*(14000/r0)**np.linspace(0,1,300)); return a,mesh('luna_resto',v,f,c,mat,True)
def suelo_mat():
    m,n,out=material('regolito'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; cd=n.new('ShaderNodeCameraData').outputs['View Distance']; a=n.noise(g,.035,6,.62); b=n.noise(g,.9,6,.62); e=n.noise(g,17.,8,.70); f=n.noise(g,210.,3,.6); k=n.ss(cd,60,6); k2=n.ss(cd,14,2)
    l=n.m('ADD',.165,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',a,.5),.075),n.m('MULTIPLY',n.m('SUBTRACT',b,.5),.045))); l=n.m('ADD',l,n.m('MULTIPLY',n.m('SUBTRACT',e,.5),n.m('MULTIPLY',k,.040))); x,y,z=n.sep(g); d=n.m('SQRT',n.m('ADD',n.m('MULTIPLY',x,x),n.m('MULTIPLY',y,y))); st=n.noise(n.xyz(n.m('MULTIPLY',n.m('ARCTAN2',y,x),14),n.m('MULTIPLY',d,.05),0),1.,5,.7); l=n.m('MULTIPLY',l,n.m('ADD',1,n.m('MULTIPLY',n.ss(d,46,8),n.m('MULTIPLY',n.m('SUBTRACT',st,.38),.75))))
    c=n.new('ShaderNodeCombineColor',{0:n.m('MULTIPLY',l,1.03),1:l,2:n.m('MULTIPLY',l,.945)}); far=n.m('MULTIPLY',n.ss(cd,40,160),n.m('ADD',n.m('MULTIPLY',b,14.),n.m('MULTIPLY',n.noise(g,.16,6,.6),42.))); h=n.m('ADD',far,n.m('ADD',n.m('MULTIPLY',e,k),n.m('MULTIPLY',f,n.m('MULTIPLY',k2,.22)))); b_=n.new('ShaderNodeBsdfDiffuse',{'Color':c,'Roughness':1.,'Normal':n.bump(h,.022)}); n.set(out.inputs[0],b_); return m
def _roca(r,n=2):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1.); V=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    for _ in range(26): d=r.normal(0,1,3); d/=np.linalg.norm(d); k=r.uniform(.52,.86); q=V@d; V=V-np.outer(np.clip(q-k,0,None),d)*.92
    for s in(2.,4.,8.): ph=r.random(3)*6; V=V*(1+.10/s*2*np.sin(V[:,[0]]*s*1.7+ph[0])*np.sin(V[:,[1]]*s*1.9+ph[1])*np.sin(V[:,[2]]*s*1.5+ph[2]))
    return V*np.array([1,r.uniform(.65,1.),r.uniform(.45,.8)]),F
def rocas(c,mat,cx,cy,n=5200,seed=5,claro=()):
    r=rg(seed); P=[_roca(r,3) for _ in range(5)]+[_roca(r,2) for _ in range(5)]; Vs=[];Fs=[];k=0; rr=1.6*(420/1.6)**r.random(n); a=r.uniform(0,2*math.pi,n); s=.008*(1-r.random(n)*(1-(.008/1.1)**1.5))**(-1/1.5); s=np.minimum(s*np.clip(rr/7,.55,4.),1.3); x=cx+rr*np.cos(a); y=cy+rr*np.sin(a); ok=(np.hypot(x,y)>7.5)
    for (px,py,pr) in claro: ok&=np.hypot(x-px,y-py)>pr+s
    x,y,s=x[ok],y[ok],s[ok]; h=altura(x,y)
    for i in range(len(x)): V,F=P[int(r.integers(0,5)) if s[i]>.16 else 5+int(r.integers(0,5))]; q=rotz(r.uniform(0,6.28)); Vs.append((V@q.T)*s[i]+[x[i],y[i],h[i]+s[i]*.18]); Fs.append(F+k); k+=len(V)
    return mesh('luna_rocas',np.concatenate(Vs),np.concatenate(Fs),c,mat,True,sharp=32)
def roca_mat():
    m,n,out=material('roca'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; a=n.noise(g,3.,7,.66); b=n.noise(g,24,5,.7); nz=n.sep(n.new('ShaderNodeNewGeometry').outputs['Normal'])[2]; l=n.m('ADD',.19,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',a,.5),.16),n.m('MULTIPLY',n.m('SUBTRACT',b,.5),.10))); l=n.fmix(n.m('MULTIPLY',n.ss(nz,.45,.9),n.ss(a,.42,.60)),l,.155); c=n.new('ShaderNodeCombineColor',{0:n.m('MULTIPLY',l,1.02),1:l,2:n.m('MULTIPLY',l,.95)}); n.set(out.inputs[0],n.new('ShaderNodeBsdfDiffuse',{'Color':c,'Roughness':1.,'Normal':n.bump(n.m('ADD',a,n.m('MULTIPLY',b,.35)),.05)})); return m
