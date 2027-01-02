"""Parte 2, escenas de la Luna: llegada, alunizaje, caminata y cierre con la Tierra."""
import p2_comp as G; from p2_comp import *
import p2_plan as Q, p2_esc as S; from p2_plan import *
from p2_esc import _g,bocanadas,rcs
TAU=2*math.pi; ZB=2.95                                   # altura del faldon posado
# ------------------------------------------------ llegada sobre el horizonte (fondo: foto del Apolo 11, AS11-44-6552)
def chorro_vacio(C,E,ax,t,on,f=.5):
    """Escape en el vacio: nucleo corto y brillante en cada tobera, abanico azulado que se abre y se desvanece sin borde."""
    h,w=int(H*f),int(W*f); Y,X=np.mgrid[0:h,0:w].astype(np.float32); X/=f; Y/=f; out=np.zeros((h,w,3),np.float32); ax=np.asarray(ax,float); E=np.asarray(E)
    def eje(p):
        a,b=C.pr(p),C.pr(p+ax*8.); d=np.array([b[0]-a[0],b[1]-a[1]]); L=np.hypot(*d); d/=L; return (((X-a[0])*d[0]+(Y-a[1])*d[1])/(L/8.)).astype(np.float32),(((Y-a[1])*d[0]-(X-a[0])*d[1])/(C.F/a[2])).astype(np.float32)
    for i,p in enumerate(E):
        s,l=eje(p); s=s+.35; v=np.clip(s*2.2,0,1); q=np.maximum(s,0); wc=.62+q*.085; wf=.70+q*.36; u=1+.05*math.sin(t*19+i*2.1)
        out+=(v*u*np.exp(-q/3.4)*np.exp(-(l/wc)**2*2.2))[...,None]*np.float32((2.6,2.45,2.6)); out+=(v*(.70/wf)**1.35*np.exp(-q/26.)*np.exp(-(l/wf)**2*1.9)*(1+.10*np.sin(l/wf*7+i*1.7+t*3.1)))[...,None]*np.float32((.30,.38,.66))
    s,l=eje(E.mean(0)); q=np.maximum(s,0); wh=4.2+q*.62; out+=(np.clip(s*.8+.4,0,1)*(4.2/wh)**1.5*np.exp(-q/34.)*np.exp(-(l/wh)**2*2.))[...,None]*np.float32((.085,.115,.235))
    return np.maximum(cv2.resize(out*on,(W,H),interpolation=cv2.INTER_CUBIC),0)
def sS9(t):
    u=(t-27.95)/3.8
    def carga():
        a=cv2.cvtColor(cv2.imread(f'{R0}/cache/p2_luna6552.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255; a=np.clip(a-.012,0,1)**2.1; a=cv2.resize(a,(3112,3112),interpolation=cv2.INTER_AREA); k=3112/4149; y0,y1,x0,x1=(int(v*k) for v in(1040,1700,1640,2440)); e=a[y0:y1,x0:x1].copy(); f=a.copy(); f[y0-30:y1+30,x0-30:x1+30]=a[:200].mean((0,1)); return f,e,(x0,y0)
    f,e,(x0,y0)=_g('luna6552',carga); s_=shake(t,1.4); k=lerp(.708,.765,u); gx,gy=lerp(190,204,u),lerp(800,832,u); px,py=1500.,1500.                                    # el punto (px,py) de la foto cae en (gx+..,gy)
    M=np.float32([[k,0,gx+440-px*k+s_[0]],[0,k,gy-py*k+s_[1]]]); img=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101); M2=M.copy(); M2[0,2]+=x0*k; M2[1,2]+=y0*k-26*u; img=np.maximum(img,cv2.warpAffine(e,M2,(W,H),flags=cv2.INTER_AREA)*1.25); Y=np.arange(H,dtype=np.float32)[:,None,None]; img=img*np.where(Y>gy+20,1.75,1.5)
    img=disco(np.ascontiguousarray(np.float32(img)),2.6)
    d=(lerp(46,-6,u)+s_[0]+5*math.sin(t*.9),lerp(210,168,u)+s_[1]); C=cam2(Q.hls9(t),d); el=aen(entre('l9',t,837,8,(W,H)),[[1,0,d[0]],[0,1,d[1]]]); on=ease(29.05,29.35,t)
    if on>0: M_=T4(0,0,.3); img=img+chorro_vacio(C,A.xf(M_,ES),-M_[:3,2],t,on)
    img=over(img,el); img=rcs(img,C,t,[(28.5,(-4.5,-2,44),(-.9,-.5,0)),(28.9,(4.4,-2,8),(.9,-.5,0)),(30.4,(-4.5,-2,8),(-.9,-.6,0))])
    return img,dict(tono='orbita',expo=1.08,con=.10,sat=1.06,streak=.04)
# ------------------------------------------------ alunizaje
SZ0=(round(W*1.1),round(H*1.1)); HS=(0.,8.,25.,60.)
def polvo(C,t,h,I,luz=0.):
    """Lamina radial de polvo balistico: planos finos a distinta altura, a media resolucion. Devuelve (detras, delante)."""
    f=.5; w,hh=int(W*f),int(H*f); Y,X=np.mgrid[0:hh,0:w].astype(np.float32); d=((X/f-C.cx)/C.F)[...,None]*np.float32(C.r)-((Y/f-C.cy)/C.F)[...,None]*np.float32(C.u)+np.float32(C.f); zs=-C.c[:2]@C.f[:2]; res=[]; n=_g('pn',lambda:[cv2.GaussianBlur(np.random.default_rng(70+i).normal(0,1,(1024,1024)).astype(np.float32),(0,0),s,sigmaY=s*7)*s*4.2 for i,s in enumerate((1.3,3.,7.))]); tb=np.zeros((hh,w),np.float32); tf=np.zeros((hh,w),np.float32); ms=np.zeros((hh,w),np.float32); ml=np.zeros((hh,w),np.float32)      # sombra de la nave dentro del polvo y luz de los motores
    for z in(.25,.8,1.6,2.8,4.4,6.5):
        s=(z-C.c[2])/np.where(abs(d[...,2])<1e-5,-1e-5,d[...,2]); ok=(s>0)&(s<2500); s=np.where(ok,s,1.); x=C.c[0]+d[...,0]*s; y=C.c[1]+d[...,1]*s; r=np.hypot(x,y)+.01; hu=(s*s/(C.F*f*max(abs(z-C.c[2]),.6))).astype(np.float32); th=np.arctan2(y,x); v=62.; lr=(r-v*t)*.9; q=0
        for a_,i,m in((.55,0,163.),(.75,1,81.5),(.7,2,40.75)): q=q+a_/(1+(hu/(1.1,4.2,14.)[i])**2)*cv2.remap(n[i],np.float32((th/TAU*m*6.2832+i*50)%1023),np.float32((lr*(5.,3.,2.)[i])%1023),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        den=np.clip(.42+.80*q,.03,2.8)*np.exp(-r/95)*np.clip((r-2.)/7,0,1)*np.exp(-((z-.035*r)/(1.0+.020*r))**2); tau=ok*den*I*.060/np.maximum(abs(d[...,2]),.045); q_=Q.SUN_L[0]**2+Q.SUN_L[1]**2; sS=-(x*Q.SUN_L[0]+y*Q.SUN_L[1])/q_; dl=np.abs(x*Q.SUN_L[1]-y*Q.SUN_L[0])/math.sqrt(q_); zn=z+np.maximum(sS,0)*Q.SUN_L[2]; som=np.clip((4.9-dl)/(.8+np.maximum(sS,0)*.008),0,1)*(sS>0)*np.clip((zn-h-ZB)/1.5,0,1)*np.clip((h+ZB+50-zn)/3,0,1); ms+=tau*som; ml+=tau/(r*r+(h+8.)**2); m=s<zs; tf+=tau*m; tb+=tau*(~m)
    tb,tf,ms,ml=(cv2.GaussianBlur(np.float32(v),(0,0),.8,sigmaY=2.2) for v in(tb,tf,ms,ml)); o=[]; tt=np.maximum(tb+tf,1e-4); ms=ms/tt; ml=ml/tt*luz
    for tau in(tb,tf): a=1-np.exp(-tau); lum=(.34+.16*np.exp(-tau*.7))*(1-.80*ms); c=np.stack([(lum*1.02+ml*1.)*a,(lum*.98+ml*.74)*a,(lum*.92+ml*.52)*a,a],-1); o.append(cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,None)); o[-1][...,3]=o[-1][...,3].clip(0,1)
    return o
def sombra(C0,z,h):
    """Sombra larga de la nave en el suelo, por trazado analitico sobre el mapa de profundidad."""
    Y,X=np.mgrid[0:C0.H,0:C0.W].astype(np.float32); p=[C0.c[i]+z*(((X-C0.cx)/C0.F)*C0.r[i]-((Y-C0.cy)/C0.F)*C0.u[i]+C0.f[i]) for i in range(3)]; S_=Q.SUN_L; q=S_[0]**2+S_[1]**2; s=-(p[0]*S_[0]+p[1]*S_[1])/q; dist=np.abs(p[0]*S_[1]-p[1]*S_[0])/math.sqrt(q); zz=p[2]+s*S_[2]-h-ZB; pen=.10+np.maximum(s,0)*.006; sm=lambda a:np.clip(a+.5,0,1); R_=np.where(zz<34,4.5,4.5*np.sqrt(np.clip(1-((zz-34)/16.5),0,1))); k=sm((R_-dist)/(2*pen))*sm((zz+.3)/(2*pen))*sm((50.3-zz)/(2*pen))
    for a in np.arange(6)*math.pi/3: lx,ly=6.0*math.cos(a),6.0*math.sin(a); d2=np.abs((p[0]-lx)*S_[1]-(p[1]-ly)*S_[0])/math.sqrt(q); s2=-((p[0]-lx)*S_[0]+(p[1]-ly)*S_[1])/q; z2=p[2]+s2*S_[2]-h; k=np.maximum(k,sm((.55-d2)/(2*pen))*sm((z2+.2)/(2*pen))*sm((4.2-z2)/(2*pen)))
    return (k*(s>-3)*(z<3000)).astype(np.float32)
def sS10(t):
    C0=Q.cam_l0(1.1); h=Q.baja(t); dt=t-Q.T_TD; h_=h-(.16*math.exp(-5*dt)*math.sin(9*dt) if dt>0 else 0); im=_g('l0d',lambda:aplica(X('l0',SZ0)[...,:3],coc(G.zcru('l0_z',SZ0),262.,170.))); z=prof('l0_z',SZ0); u=ease(31.3,36.2,t); k=lerp(.915,.97,u); c=C0.pr((0,0,lerp(50,28,ease(31.6,34.6,t)))); s_=shake(t,2.0)+vib(t,1.0*min(1,20/(h+12))*(1-ease(35.1,35.5,t))); ty=min(lerp(900,985,u),H*0+k*c[1]); M=np.float32([[k,0,540-C0.pr((0,0,0))[0]*k+s_[0]],[0,k,0]]); oy=lerp(960,1000,u)-c[1]*k; oy=float(np.clip(oy,H-k*SZ0[1]+6,-6)) ; M[1,2]=oy+np.clip(s_[1],-5,5); C=C0.crop(-M[0,2]/k,-M[1,2]/k,W,H,k)
    sh=sombra(C0,z,h_); im=im*(1-.985*sh)[...,None]; gl=max(0.,1-h/38)*(1-ease(35.05,35.3,t)); Yp,Xp=np.mgrid[0:C0.H,0:C0.W].astype(np.float32)
    p=[C0.c[i]+z*(((Xp-C0.cx)/C0.F)*C0.r[i]-((Yp-C0.cy)/C0.F)*C0.u[i]+C0.f[i]) for i in range(2)]; im=im+np.float32((.16,.115,.085))*(gl*900/(p[0]**2+p[1]**2+(h_+14)**2)*(z<4000)*.9)[...,None]; img=warp(im,M,border=cv2.BORDER_REPLICATE)
    I=float(np.clip((30-h)/26,0,1))**1.2*(1-ease(35.05,35.9,t)*.72)*1.25; I=max(I,.62*(1-ease(32.6,33.2,t))*ease(31.3,32.2,t)); db,df=polvo(C,t,h_,I,150.*gl) if I>0 else (None,None)
    if db is not None: img=over(img,db)
    Mv=T4(0,0,ZB+h_); m=1-ease(32.6,33.2,t)
    if m>0:                                                                     # el chorro se abre y se pierde en el polvo, sin corte recto
        pl_=plumes(jets(Mv,ES,50,1.05*m,r=.8,fl=.06,t=t,ap=6.5,dia=.15,col=(1.,.86,.84)),C,t,zg=.3); gx,gy=C.pr((0,0,0))[:2]; mt=abs(C.pr((0,0,10.))[1]-gy)/10.
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32); q=np.clip((gy+1.5*mt-yy)/(15.*mt),0,1); q=q*q*(3-2*q); luz=pl_.reshape(-1,3).max(0)*min(1.,max(0.,(50-h_)/30)); r2=((xx-gx)/(11.*mt))**2+((yy-gy)/(2.6*mt))**2
        img=img+pl_*q[...,None]+(np.exp(-.9*r2)*.16+np.exp(-.16*r2)*.05)[...,None]*float(luz.max())*np.float32((.92,.86,.82))
    i=int(np.clip(np.searchsorted(HS,h_,side='right')-1,0,2)); w=float(np.clip((h_-HS[i])/(HS[i+1]-HS[i]),0,1)); el=0
    for j,q in((i,1-w),(i+1,w)):
        if q<.01: continue
        hs=HS[j]; Cs=C0 if hs<30 else Cam(Q.CL0,(-2,0,23.+45),86,*SZ0); a=Cs.pr((0,0,ZB+hs)); b=C0.pr((0,0,ZB+h_)); a2=Cs.pr((0,0,ZB+hs+45)); b2=C0.pr((0,0,ZB+h_+45)); ks=(a[1]-a2[1]) and (b[1]-b2[1])/(a[1]-a2[1]); Mi=np.float32([[k*ks,0,0],[0,k*ks,0]]); Mi[0,2]=b[0]*k+M[0,2]-a[0]*k*ks; Mi[1,2]=b[1]*k+M[1,2]-a[1]*k*ks; el=el+warp(X(f'l0h_{int(hs):02d}',SZ0),Mi)*q
    img=over(img,el); on=ease(32.3,32.8,t)*(1-ease(35.06,35.2,t))
    if on>0: E_=[]; 
    if on>0:
        for a in np.arange(18)/18*TAU+.17:
            g=np.array([math.cos(a),math.sin(a),0]); ax=nrm(g*.42+np.array([0,0,-.91])); p_=Mv[:3,3]+g*4.75+np.array([0,0,29.6]); E_.append([*p_,*ax,.13,6.5,2.6*on*(1+.2*math.sin(t*50+a*9)),0,1.,3.0,.4,1.,.90,.84])
        img=img+plumes(E_,C,t,zg=.3)
    if df is not None: img=over(img,df)
    return img,dict(tono='luna',brillo=.085,expo=1.62,con=.10,sat=1.05,streak=.0)
# ------------------------------------------------ caminata
SZ2=(round(W*1.15),round(H*1.15))
def sin_cinta(w,x0=685,x1=708,y0=1384,y1=1393):
    """Quita una cinta del traje que quedo suelta junto al panel del pecho: interpola en vertical la franja de pocos pixeles que ocupa."""
    w=w.copy(); k=(np.arange(y1-y0,dtype=np.float32)[:,None,None]+1)/(y1-y0+1); w[y0:y1,x0:x1]=w[y0-1:y0,x0:x1]*(1-k)+w[y1:y1+1,x0:x1]*k; return w
def sS11(t):
    C0=Q.cam_l2(1.15); u=(t-35.8)/7.9; C1=Q.cam_l2(1.); C1.c=np.array([lerp(-7.53,-7.44,u),lerp(-41.49,-41.31,u),1.62+.01*u]); C1.F=C1.F*lerp(1.,1.045,u); C1=cam2(C1,shake(t,2.2)); im=X('l2',SZ2)[...,:3]; z=prof('l2_z',SZ2,42.); tt=min(max(t,36.),43.5); w=sum(entre('l2w',min(tt+q,43.5),1080,2,SZ2) for q in(0.,.006,.012))/3; w=sin_cinta(w); im=im*(1-w[...,3:4])+w[...,:3]; zz=_g('z2',lambda:z); zd=G.zcru('l2_z',SZ2); fz=int(np.clip(1080+4*round((tt*30-1080)/4),1080,1304)); wz=X(f'l2wz_{fz:04d}',SZ2)[...,0]; zd=np.where((wz>.1)&(wz<9e4),wz,zd); img,zd=S_par(im,zz,C0,C1,tt,zd); foc=1/lerp(1/42.,1/5.1,ease(36.35,37.15,t)*(1-ease(41.3,42.3,t))); img=aplica(img,coc(zd,foc,15.))
    return img,dict(tono='luna',brillo=.085,expo=1.78,con=.10,sat=1.06)
def S_par(im,z,C0,C1,t,zs=None):
    """Paralaje con los astronautas como planos a su distancia."""
    z=z.copy()
    for x,y in((-5.75,-36.7),Q.camina2(t)[:2]): p,q=C0.pr((x,y,-.1)),C0.pr((x,y,2.1)); r=(p[1]-q[1])*.30; x0,x1,y0,y1=int(max(0,p[0]-r)),int(min(C0.W,p[0]+r)),int(max(0,q[1]-r*.35)),int(min(C0.H,p[1])); z[y0:y1,x0:x1]=np.minimum(z[y0:y1,x0:x1],p[2])
    return paralaje(im,np.exp(cv2.GaussianBlur(np.log(z),(0,0),24.)),C0,C1,zs=zs)
# ------------------------------------------------ cierre con la Tierra
SZ3=(round(W*1.1),round(H*1.1))
def sS12(t):
    C0=Q.cam_l3(1.1); u=(t-43.2)/6.8; k=lerp(.925,.99,u*(2-u)); s_=shake(t,1.3); c=(C0.cx+lerp(10,-6,u),C0.cy+lerp(-20,14,u)); M=np.float32([[k,0,540-c[0]*k+s_[0]],[0,k,960-c[1]*k+s_[1]]]); M[1,2]=float(np.clip(M[1,2],H-k*SZ3[1]+2,-2)); C=C0.crop(-M[0,2]/k,-M[1,2]/k,W,H,k); d=C0.f*C0.F+C0.r*(330-C0.cx)-C0.u*(690-C0.cy); C.sol=nrm(Q.SUN_L*[1,1,1]+.15*C0.u); img=np.zeros((H,W,3),np.float32)+np.float32((.0006,.0006,.0009)); img=tierra_foto(img,C,d,232*k,-74,1.35); el=warp(_g('l3d',lambda:(lambda a,c:np.dstack([aplica(a[...,:3],c),aplica(np.repeat(a[...,3:],3,2),c)[...,:1]]))(X('l3',SZ3),coc(G.zcru('l3_z',SZ3),560.,600.))),M); return over(img,el),dict(tono='luna',brillo=.085,expo=1.68,con=.10,sat=1.08,streak=.08)
G.SC2+=[(28.2,31.5,sS9),(31.5,36.,sS10),(36.,43.5,sS11),(43.5,50.01,sS12)]; G.DIS+=[(31.5,.20),(36.,.22),(43.5,.30)]
