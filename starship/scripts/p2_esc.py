"""Parte 2, escenas: Florida, Apolo 11, despegue, orbita, acople y trasvase."""
import p2_comp as G; from p2_comp import *
import p2_plan as Q; from p2_plan import *
from foco import disco,coc,aplica; from luz import rayos
TAU=2*math.pi
# ------------------------------------------------ vapor: bocanadas con textura de nube
_tx=[]
def textura():
    if not _tx:
        A.veil(0,.5)
        for i in range(8): y,x=np.mgrid[-1:1:96j,-1:1:96j]; r=np.hypot(x,y); n=A._vn[1][100+i*110:196+i*110,300:396]; n2=A._vn[0][50+i*100:146+i*100,500:596]; _tx.append(cv2.GaussianBlur((np.clip(1-r,0,1)**1.3*np.clip(.70+.20*n+.32*n2,0,1.5)).astype(np.float32),(0,0),2.2))
    return _tx
def bocanadas(img,P,f=.5):
    """P: lista (x,y,radio px,alfa,giro,tex,color). Capa a media resolucion, de atras hacia delante."""
    w,h=int(W*f),int(H*f); al=np.zeros((h,w),np.float32); co=np.zeros((h,w,3),np.float32); T=textura()
    for x,y,r,a,g,k,c in P:
        x,y,r=x*f,y*f,r*f
        if a<=.004 or r<.6 or x<-r or y<-r or x>w+r or y>h+r: continue
        s=r/48.; cs,sn=math.cos(g)*s,math.sin(g)*s; x0,x1,y0,y1=int(max(0,x-r*1.5)),min(w,int(x+r*1.5)+1),int(max(0,y-r*1.5)),min(h,int(y+r*1.5)+1)
        if x1-x0<2 or y1-y0<2: continue
        M=np.float32([[cs,-sn,x-x0-48*cs+48*sn],[sn,cs,y-y0-48*sn-48*cs]]); q=np.clip(cv2.warpAffine(T[k%8],M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)*a,0,1); al[y0:y1,x0:x1]=al[y0:y1,x0:x1]*(1-q)+q; co[y0:y1,x0:x1]=co[y0:y1,x0:x1]*(1-q)[...,None]+q[...,None]*np.float32(c)
    u=lambda v:cv2.resize(v,(W,H),interpolation=cv2.INTER_CUBIC); return img*(1-np.clip(u(al),0,1))[...,None]+np.maximum(u(co),0)
def fuente(C,p0,t,n,vida,v,r0,r1,a0,col,semilla=0,disp=.6,acel=(0,0,0)):
    """Emision continua: particulas ciclicas desde p0 con velocidad v (m/s)."""
    rg=np.random.default_rng(semilla); o=[]; v=np.asarray(v,float); ac=np.asarray(acel,float)
    for i in range(n):
        ph=rg.random(); d=rg.normal(0,disp,3); s=rg.random(4); b=((t/vida+ph)%1.); e=b*vida; p=np.asarray(p0)+(v+d)*e+.5*ac*e*e+rg.normal(0,.15,3)*r0; q=C.pr(p); r=(r0+(r1-r0)*b**.7)*C.F/q[2]*(.7+.6*s[0]); o.append((b,(q[0],q[1],r,a0*min(1,b*8)*(1-b)**1.4*(.6+.6*s[1]),s[2]*6.28+b*(s[3]-.5)*2,int(s[0]*8),col)))
    return [q for _,q in sorted(o,key=lambda x:-x[0])]
def sol_glow(img,p,k,col=(1.,.62,.34)):
    Y,X=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(X-p[0],Y-p[1])+1; g=3.2*np.exp(-r/34)+.62*np.exp(-r/130)+.20*np.exp(-r/420); a=np.arctan2(Y-p[1],X-p[0]); g=g*(1+.25*np.cos(a*7+.5)**10*np.exp(-r/380)); return img+np.float32(col)*(g*k)[...,None]
tinte=lambda img,m:np.maximum(img@np.float32(m).T,0)
def grad(im,top,bot,y0,y1): k=np.clip((np.arange(H,dtype=np.float32)-y0)/(y1-y0),0,1)[:,None,None]; k=k*k*(3-2*k); return im*(np.float32(top)*(1-k)+np.float32(bot)*k)
# ------------------------------------------------ Florida
import cielo_foto as CF; AZS=74.; KC=.62                                       # sol a la derecha de la vista (grados) y nivel del cielo
def sS3(t):
    u=(t-4.7)/5.05; C0=Q.cam_fl(-.02,1.14); C1=cam2(Q.cam_fl1(u*u*(3-2*u)*.35+u*.65),shake(t,1.8)); sz=(round(W*1.14),round(H*1.14)); im=X('fl',sz); z=_g('fl_zz',lambda:suelo_z(C0)); hy=C1.pr(Q.G3(50000,0,0))[1]; sh=C1.pr(Q.G3(606,0,0))[1]
    img=over(CF.fondo(C1,Q.FD,AZS+.35*(t-7.))*KC,paralaje(im,z,C0,C1)); Y=np.arange(H,dtype=np.float32)[:,None]; mar=np.clip((Y-hy)/3,0,1)*np.clip((sh-Y)/3,0,1)     # destellos del mar
    r=_g('ruido',lambda:np.random.default_rng(3).random((H//2,W//2)).astype(np.float32)); tw=.55+.9*np.clip(np.sin((r+t*(.5+r[::-1]))*6.283),-.4,1); lum=img.mean(2); img=img*(1+(cv2.resize(tw,(W,H),interpolation=cv2.INTER_LINEAR)-1)*.35*mar*np.clip(lum*1.6-.5,0,1))[...,None]
    for n,p in(('fl_t2',Q.G3(196,-84)),('fl_t3',Q.G3(118,57)),('fl_t1',Q.G3(0,-3))): a_,b_=C0.pr(p),C1.pr(p); k=(C1.F/b_[2])/(C0.F/a_[2]); img=over(img,aen(X(n,sz),[[k,0,b_[0]-k*a_[0]],[0,k,b_[1]-k*a_[1]]]))
    wind=Q.LD*-3.2+np.array([0,0,-.6]); P=[]
    for i,(zz,sd,n) in enumerate(((14+52,1,26),(14+70.5,2,30),(14+27,3,18),(14+98,4,20))): P+=fuente(C1,np.array([0,0,zz])-Q.LD*4.5-Q.FD*1.5,t,n,4.2,wind*(1+.25*i),.8,7.,.34,(1.05,.94,.84),sd,.55,(0,0,-.5))
    P+=fuente(C1,np.array([0,0,11.])+Q.LD*3,t,26,5.,Q.LD*2.4+np.array([0,0,.5]),2.,10.,.26,(.90,.82,.74),9,.8); img=bocanadas(img,P)
    zz=_g('fl_zd',lambda:np.minimum(suelo_z(Q.cam_fl1(.5)),3e4)); img=aplica(img,np.minimum(coc(zz,600.,850.),.3))
    img=grad(img,(1,1,1),(1.62,1.68,1.48),hy+300,hy+820); return img,dict(tono='florida',expo=.86,con=.17,sat=1.13)
_gc={}
def suelo_z(C):
    """Profundidad del plano del suelo (para mover la camara sin deformar)."""
    Y,X_=np.mgrid[0:C.H,0:C.W].astype(np.float32); dz=((X_-C.cx)/C.F)*C.r[2]-((Y-C.cy)/C.F)*C.u[2]+C.f[2]; return np.where(dz<-C.c[2]/3e4,C.c[2]/np.maximum(-dz,1e-6),3e4).astype(np.float32)
def _g(k,f):
    if k not in _gc: _gc[k]=f()
    return _gc[k]
# ------------------------------------------------ Apolo 11, foto de archivo (NASA S69-39526)
def sS3b(t):
    a=_g('apolo',lambda:cv2.cvtColor(cv2.imread(f'{R0}/cache/p2_apolo11.jpg'),cv2.COLOR_BGR2RGB).astype(np.float32)/255); u=(t-9.6)/2.3; k=.575*(1+.030*u); gx,gy=453.,1465.; s_=shake(t,.8); M=[[k,0,gx-1860*k+s_[0]+8*u],[0,k,gy-2675*k+s_[1]]]; im=cv2.warpAffine(a,np.float32(M),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT_101); l=np.clip(im,0,.985)**2.2; l=l*1.25/(1.06-l*.72)                                  # deshace la curva de la foto
    return l,dict(expo=.82,con=.0,sat=1.02)
# ------------------------------------------------ despegue desde la laguna
SZL=(round(W*1.12),round(H*1.12))
import sims; MET0=sims.META['lanz']
def sS4(t):
    C0=Q.cam_lg(1.12); u=(t-11.6)/4.6; k=lerp(.915,.955,u*u*(3-2*u)); c=C0.pr(Q.G3(0,0,0)); s_=shake(t,2.)+vib(t,.9*ease(11.2,12.2,t)); hh=Q.h_fl(t); gy=lerp(1465,1500,ease(12.5,16.3,t)); M=np.float32([[k,0,lerp(519,500,u)-c[0]*k+s_[0]],[0,k,gy-c[1]*k+s_[1]]]); C=C0.crop(-M[0,2]/k,-M[1,2]/k,W,H,k); w_=lambda n:warp(X(n,SZL),M,border=cv2.BORDER_REFLECT_101)
    yh=C.pr(Q.G3(0,0,0))[1]; cz=CF.fondo(C,Q.FD,AZS,.28,x_ref=-.35*(t-14.))*KC; pl=over(cz,w_('lg')); tn=lambda i:i
    Mv=pose((0,0,14.+hh)); fr=64+(t-11.6)*15.4; E_=math.radians(9.5); a=math.atan2(Q.FD[1],Q.FD[0])-math.radians(AZS); sv_=np.array([math.cos(E_)*math.cos(a),math.cos(E_)*math.sin(a),math.sin(E_)]); D_=float(np.dot(np.array([0,0,20.])-C.c,C.f)); L=firepos(Mv,L_=max(10,min(60,14+hh)),I=6500)
    nn_,dx_,o_=MET0; kh=1.25+1.15*min(1.,max(0.,(t-11.5)/4.6)); sims.META['lanz']=(nn_,dx_*kh,tuple(v*kh for v in o_))                 # la nube del despegue se abre hacia los lados
    sm=smoke('lanz',fr,None,sv_,L,1.,sigma=1.0,ero=.85,ns=.10,warp=9.,fina=3.,step=.7,sem=5,per=.45,suave=2.,split=D_,f=.5,cam=C.scaled(.75),sun=sv_,sc=(2.1,1.45,.95),sky=(.34,.40,.50),gr=(.10,.10,.08)); hz=np.float32(CF.horizonte(AZS)*KC); sm=[np.concatenate([s[...,:3]*.90+hz*.10*s[...,3:4],s[...,3:4]],-1) for s in sm]
    img=over(pl,sm[0]); tor=w_('lg_tor'); tor=np.concatenate([tn(tor[...,:3]),tor[...,3:4]],-1); img=over(img,tor)
    pl_=jets(Mv,EB,min(70,30+14+hh),.75,r=1.15,fl=.12,t=t,ap=1.0,far=.6,fr=4.4); fl=plumes(pl_,C,t,zg=.5); img=img+fl*1.05; Mr=M.copy(); Mr[1,2]-=(C.pr((0,0,14.))[1]-C.pr((0,0,14.+hh))[1]); el=warp(X('lg_coh',SZL),Mr); el=np.concatenate([tn(el[...,:3]),el[...,3:4]],-1); img=over(img,el); img=over(img,sm[1]); img=over(img,w_('lg_fr')); q=C.pr((0,0,14.+hh-16)); Y,X_=np.mgrid[0:H,0:W].astype(np.float32); r=np.hypot(X_-q[0],Y-q[1])+1; on=ease(11.,11.3,t); img=img+np.float32((1.,.56,.27))*((.85*np.exp(-r/60)+.26*np.exp(-r/260))*on)[...,None]
    # reflejo en la laguna de todo lo que cambio respecto a la placa
    ag=w_('lg_agua')[...,0]; dif=np.clip(img-pl,-1.,14.); dep=np.clip((Y-yh)/380,.02,1.3); rn=_g('olas',lambda:[cv2.GaussianBlur(np.random.default_rng(i).normal(0,1,(700,700)).astype(np.float32),(0,0),3)*10 for i in(1,2)]); o=lambda n,sx,sy,v:cv2.remap(n,np.float32((X_/(sx*(dep+.15)*8))%698),np.float32((np.log(dep+.05)*sy+v*t)%698),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); w1,w2=o(rn[0],1.2,95,8.),o(rn[1],.7,150,-12.)
    ya=2*yh-Y+(w1*.9+w2*.6)*(2+10*dep); xa=X_+(w1*.5+w2*.35)*(1.0+2.6*dep); d2=cv2.GaussianBlur(np.concatenate([img,pl],-1),(0,0),1.,sigmaY=8) if 0 else np.concatenate([cv2.GaussianBlur(q_,(0,0),1.,sigmaY=8) for q_ in(img,pl)],-1); rf=cv2.merge([cv2.remap(d2[...,i_],np.float32(xa),np.float32(np.clip(ya,0,H-1)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for i_ in range(6)]); m=np.clip(ag,0,1)*np.clip((Y-yh)/6,0,1); pl3=pl.copy(); am=(.5+4.5*dep)*m; aw=cv2.remap(pl3,np.float32(X_+(w1*.5+w2*.25)*am*.5),np.float32(Y+(w1*.8+w2*.5)*am),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ri,rp=rf[...,:3],np.maximum(rf[...,3:],.02); qr=ri/rp; qr=.35*qr+.65*(qr@np.float32([.30,.55,.15]))[...,None]; ag_=aw*np.clip(qr,.06,1.7)+.72*ri*(np.clip(ri.mean(2)-1.7*rp.mean(2),0,14)/np.maximum(ri.mean(2),.02))[...,None]; img=img*(1-m[...,None])+ag_*m[...,None]; g=cv2.GaussianBlur(cv2.resize(fl.max(2),(W//4,H//4)),(0,0),14); img=shimmer(img,t,.55,cv2.resize(np.clip(g*2,0,1),(W,H))*np.clip((yh-60-Y)/60,0,1).astype(np.float32)); img=img*(1+.07*on*(.8+.2*math.sin(t*13.1)*math.sin(t*7.3)))
    zr=C.F*8.5/np.maximum(Y-yh,1.); img=aplica(img,np.minimum(coc(zr,2400.,800.),0))                      # los juncos cercanos salen de foco
    return img,dict(tono='florida',expo=.82,con=.24,sat=1.06,streak=.10)
# ------------------------------------------------ orbita
U6=-Q.DN_S
ANC=dict(s6=(540.,842.,-15.2,18.4,1.00,2150.),s7=(560.,830.,-4.,20.8,1.05,1900.),s8=(540.,930.,-16.,25.,.98,2450.))      # limbo en pantalla: x, y, inclinacion, t de referencia, escala, columna de la foto
def fondo(C,t,esc='s6',k=1.,bok=2.2):
    """Tierra real (foto ISS040-E-088891, NASA, reflejada) solidaria con la orientacion de la camara y con avance orbital."""
    def carga():
        a=cv2.cvtColor(cv2.imread(f'{R0}/cache/tierra/iss040e088891.jpg')[:,::-1],cv2.COLOR_BGR2RGB).astype(np.float32)/255; l=np.clip(a-.006,0,1)**2.25; l=l*1.30/(1.10-l*.62); g=l.mean(2); y=np.argmax(cv2.GaussianBlur(g,(0,0),3)>.030,axis=0); return l,np.polyfit(np.arange(0,4256,8),y[::8],4)
    f,pl=_g('iss',carga); x0,y0,inc,tr,s,cu=ANC[esc]; fn={'s6':Q.cam_s6,'s7':Q.cam_s7,'s8':Q.cam_s8}[esc]; Cr=fn(tr); cv_=float(np.polyval(pl,cu)); pe=float(np.polyval(np.polyder(pl),cu)); an=math.radians(inc)-math.atan(pe)
    Y,X_=np.mgrid[0:H:4,0:W:4].astype(np.float32); d=((X_-C.cx)/C.F)[...,None]*np.float32(C.r)-((Y-C.cy)/C.F)[...,None]*np.float32(C.u)+np.float32(C.f); zz=np.maximum(d@np.float32(Cr.f),.05); u=Cr.cx+Cr.F*(d@np.float32(Cr.r))/zz-x0; v=Cr.cy-Cr.F*(d@np.float32(Cr.u))/zz-y0
    i0=math.radians(inc); xl,yl=u*math.cos(i0)+v*math.sin(i0),-u*math.sin(i0)+v*math.cos(i0); q=1/np.clip(1+np.maximum(yl,0)*7.7*(t-tr)/(Cr.F*430),.5,2); xl,yl=xl*q,np.where(yl>0,yl*q,yl); e=1/(s*.80); th=math.atan(pe); mx=cu+(xl*math.cos(th)-yl*math.sin(th))*e; my=cv_+(xl*math.sin(th)+yl*math.cos(th))*e; r_=lambda m:cv2.resize(np.float32(m),(W,H),interpolation=cv2.INTER_LINEAR); im=cv2.remap(_g('iss2',lambda:cv2.GaussianBlur(f,(0,0),.55)),r_(mx),r_(my),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); im=im*r_(np.clip((my+40)/60,0,1))[...,None]
    return disco(np.ascontiguousarray(im),bok)*k
def rcs(img,C,t,L):
    """Chorros cortos de control: (t0, punto, direccion)."""
    P=[]
    for i,(t0,p,d) in enumerate(L):
        e=t-t0
        if not -.01<e<.85: continue
        rg=np.random.default_rng(i); d=nrm(d)
        for k in range(54):
            a=rg.random()*.24; b=e-a
            if b<0: continue
            q=np.asarray(p)+(d+rg.normal(0,.075,3))*(30*b**.75*(.25+rg.random())); s=C.pr(q); P.append((s[0],s[1],(.28+4.2*b)*C.F/s[2],.17*math.exp(-b*5.6),k,k,(1.05,1.12,1.25)))
    return bocanadas(img,P,.75) if P else img
def punto2(t,p):
    """Punto p (local de la segunda nave) en el mundo."""
    q=Q.nave2(t); Rx=R4(q['rx'],'X')[:3,:3]; Ry=R4(q['ry'],'Y')[:3,:3]; v=np.array([-p[0],-p[1],p[2]-25.]); return Rx@Ry@v+np.array([q['x'],q['y'],q['z']+25])
def sS6(t):
    s_=shake(t,1.6); C=cam2(Q.cam_s6(t),s_); img=fondo(C,t,'s6'); el=aen(entre('s6',t,477,2,(W,H)),[[1,0,s_[0]],[0,1,s_[1]]]); el[...,:3]*=1.35; img=over(img,el); dd=lambda x,y=0,z=0:np.array([x,y,z],float)
    img=rcs(img,C,t,[(16.45,punto2(16.45,(-2,-4.2,44)),dd(-.4,-1,.1)),(17.15,punto2(17.15,(-3,-3.6,6)),dd(.5,-1,0)),(17.9,(2.5,-4,44),dd(.7,-.8,.3)),(18.55,punto2(18.55,(-3,-3.6,40)),dd(.9,-.5,0)),(19.0,punto2(19.,(-3,-3.6,8)),dd(.9,-.5,-.2))]); return img,dict(tono='orbita',expo=1.04,con=.12,streak=.12)
def sS7(t):
    s_=shake(t,2.2)+(vib(t,3.2*math.exp(-(t-Q.T_CON)*7)) if t>Q.T_CON else 0); C=cam2(Q.cam_s7(t),s_); img=fondo(C,t,'s7',1.,13.); el=aen(entre('s7',t,579,2,(W,H)),[[1.012,0,s_[0]-.006*W],[0,1.012,s_[1]-.006*H]],cv2.BORDER_REPLICATE); e=t-Q.T_CON; P=[]; g=Q.hueco(t)
    for i,(y,z) in enumerate(((-1.75,11.6),(1.75,11.6),(0.,9.2),(0.,13.6))):
        x=-Q.DJ/2-g/2; rg=np.random.default_rng(40+i)
        for k in range(60 if i!=1 else 24):
            b=e-rg.random()*.35*(1 if i<2 else 2.2)
            if b<0: continue
            a=rg.random()*TAU; d=np.array([rg.normal(0,.25),math.cos(a),math.sin(a)]); q=np.array([x,y,z])+d*(.45+3.4*b**.62*(.4+rg.random()*.8)); s=C.pr(q); P.append((s[0],s[1],(.20+1.5*b)*C.F/s[2],.17*math.exp(-b*2.0),k*1.3+b,k,(1.12,1.18,1.28)))
    img=bocanadas(over(img,el),P); return img,dict(tono='orbita',expo=1.06,con=.12,streak=.08)
def tanque(img,C,t):
    """Nivel de propelente a traves del casco: rayo contra cilindro, por nave."""
    k=ease(22.35,23.0,t)*(1-ease(27.75,28.2,t)); 
    if k<=0: return img
    Y,X_=np.mgrid[0:H:2,0:W:2].astype(np.float32); d=((X_-C.cx)/C.F)[...,None]*np.float32(C.r)-((Y-C.cy)/C.F)[...,None]*np.float32(C.u)+np.float32(C.f); R_=4.28; col=np.zeros((H//2,W//2,3),np.float32); al=np.zeros((H//2,W//2),np.float32); lv=Q.nivel(t)
    for n,x0 in((1,-(Q.DJ+Q.hueco(t))),(0,0.)):
        o=np.float32(C.c-np.array([x0,0,0])); a=d[...,0]**2+d[...,1]**2; b=o[0]*d[...,0]+o[1]*d[...,1]; q=b*b-a*(o[0]**2+o[1]**2-R_*R_); pe=np.sqrt(np.maximum(o[0]**2+o[1]**2-b*b/a,0)); hit=np.clip((R_-pe)*C.F/(2*np.maximum(-b/a,1.))-.4,0,1); sq=np.sqrt(np.maximum(q,0)); t0,t1=(-b-sq)/a,(-b+sq)/a; z0,z1=o[2]+d[...,2]*t0,o[2]+d[...,2]*t1; gros=np.clip(2*sq/np.sqrt(a)/(2*R_),0,1)
        for za,zb,c in((3.6,16.3,(.16,.50,.92)),(17.5,27.3,(.95,.44,.13))):
            s_=lambda z,e:np.clip((z-e)*3.2+.5,0,1); ola=.10*np.sin(t*2.1+n*2)*np.clip(1-abs(lv[n]-.5),0,1); N=za+(zb-za)*lv[n]; xs=(o[0]+d[...,0]*(N-o[2])/np.where(abs(d[...,2])<1e-4,1e-4,d[...,2])); N=N+ola*np.sin(Y*.02+t*1.7)*.4
            dentro=hit*s_(z0,za)*(1-s_(z0,zb)); liq=dentro*(1-s_(z0,N)); tt=(N-o[2])/np.where(abs(d[...,2])<1e-4,1e-4,d[...,2]); px,py=o[0]+d[...,0]*tt,o[1]+d[...,1]*tt; sup=hit*np.clip((R_-np.hypot(px,py))*3,0,1)*(tt>0)*(1-liq); bor=np.exp(-((z0-N)/.16)**2)*dentro
            marco=hit*(np.exp(-((z0-za)/.10)**2)+np.exp(-((z0-zb)/.10)**2)); fre=(1-gros)**2; cau=.80+.20*np.sin(z0*1.3+2.*np.sin(X_*.013+t*1.1)+t*.8)*np.sin(z0*.6-t*.5+X_*.011); A_=np.clip(liq*(.50+.34*fre)+dentro*.16*(1-liq)+sup*.34,0,.88)
            E_=np.float32(c)*((liq*(.34+.75*fre+.18*gros)*cau)+dentro*(1-liq)*.03+sup*.62)[...,None]+np.float32((1.1,1.15,1.2))*(bor*.42+marco*.26+dentro*fre*.10)[...,None]; A_=np.maximum(A_,np.clip(bor*.35+marco*.25,0,1)*hit); col=col*(1-A_)[...,None]+E_; al=al*(1-A_)+A_
    # flujo por las placas de trasvase
    fl=ease(22.9,23.4,t)*(1-ease(27.3,27.8,t)); cap=np.zeros((H//2,W//2,3),np.float32)
    for z,c in((9.2,(.35,.95,1.6)),(13.6,(1.6,.80,.28))):
        for i in range(9):
            u=((i/9+t*.55)%1.); x=-(Q.DJ+.2)+2.2+(Q.DJ-4.2)*u; p=C.pr((x,-.4,z)); r_=max(1.2,.19*C.F/p[2]/2); cv2.circle(cap,(int(p[0]*4),int(p[1]*4)),int(r_*8),tuple(float(v)*min(1,6*u,6*(1-u)) for v in c),-1,cv2.LINE_AA,3)
    cap=cv2.GaussianBlur(cap,(0,0),1.2)+.8*cv2.GaussianBlur(cap,(0,0),6); u_=lambda v:cv2.resize(v,(W,H),interpolation=cv2.INTER_LINEAR); return img*(1-u_(al)*k)[...,None]+u_(col)*k*.95+u_(cap)*fl*k
def sS8(t):
    s_=shake(t,1.5); C=cam2(Q.cam_s8(t),s_); img=fondo(C,t,'s8'); el=aen(entre('s8',t,657,3,(W,H)),[[1,0,s_[0]],[0,1,s_[1]]]); el[...,:3]*=1.35; img=over(img,el); P=[]
    for i,x in enumerate((0.,-Q.DJ)): P+=fuente(C,(x,-1.,-1.5),t,16,1.1,(0,0,-16.),.5,4.,.16,(.9,1.0,1.2),60+i,1.3)      # empuje minimo que asienta el propelente
    return tanque(bocanadas(img,P),C,t),dict(tono='orbita',expo=1.04,con=.12,streak=.12)
G.SC2[:]=[(0,2.35,G.sS1),(2.35,4.7,G.sS2),(4.7,9.75,sS3),(9.75,11.75,sS3b),(11.75,16.1,sS4),(16.1,19.5,sS6),(19.5,22.1,sS7),(22.1,28.2,sS8)]; G.DIS[:]=[(2.35,.26),(9.75,.22),(11.75,.34),(16.1,.20),(28.2,.25)]
