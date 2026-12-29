"""Video de 50 s. montaje.py sims | cuadro t1 t2 ... | tramo i n"""
import sys,subprocess; sys.path.insert(0,'scripts')
from fx import *
FPS=30; NARANJA=(255,138,30); BLANCO=(255,255,255)
VO={'A':.40,'B':4.15,'C':13.45,'D':17.55,'E':27.05,'F':32.45,'G':36.15,'H':46.65}
def shake(t,a,seed=0): 
    f=lambda s:sum(math.sin(t*w*6.283+s*k)*g for w,k,g in((.23,1.3,1.),(.61,2.1,.55),(1.37,3.7,.3))); return a*f(seed+1.),a*f(seed+5.)
def vib(t,a,seed=0): r=np.random.default_rng(int(t*30)+seed*999); return r.normal(0,a,2)
# ================= simulaciones
GEN=meta('gen_fondo') if os.path.exists('cache/el/gen_fondo.json') else None
CAP=meta('cap_booster') if os.path.exists('cache/el/cap_booster.json') else None
T_LO=6.9
def src_launch(i,X,Y,u,v,d,h,rng):
    px,py=GEN['eje'][1][0]/2,GEN['eje'][0][1]/2; k=smooth(i,2,16); g=py-8
    for s in(-1,1):
        cx=px+s*(22+4*math.sin(i*.31+s)); m=np.exp(-((X-cx)/15)**2-((Y-g+4)/9)**2)*k
        n=.75+.6*rng.random()+.35*samp(N2,X*7+i*37,Y*7); d+=m*np.clip(n,0,2)*.34; h+=m*.5; u+=m*(s*(3.1+.9*math.sin(i*.37+s*2)))*.62; v-=m*(.40+.5*rng.random())
    m=np.exp(-((X-px)/9)**2-((Y-g+10)/14)**2)*k; v+=m*1.1; d+=m*.05
def src_catch(xc,yb,i0,i1,yg):
    def f(i,X,Y,u,v,d,h,rng):
        k=smooth(i,i0,i0+20)*smooth(i,i1+4,i1-3)
        if k>0:
            y=yb(i); m=np.exp(-((X-xc)/9)**2-((Y-yg+4)/8)**2)*k
            for s in(-1,1): u+=np.exp(-((X-xc-s*12)/11)**2-((Y-yg+3)/7)**2)*k*s*2.0
            d+=m*.22*np.clip(1+.5*samp(N2,X*6+i*29,Y*6),0,2); h+=m*.45
            m2=np.exp(-((X-xc)/5)**2-((Y-y-26)/16)**2)*k; d+=m2*.055*np.clip(1+.6*samp(N2,X*8+i*31,Y*8),0,2); v+=m2*.9; h+=m2*.1
        u+=.006
    return f
PXM=10.37; NAVE='cap_ship_v2' if os.path.exists('cache/el/cap_ship_v2.png') else 'cap_ship'
def sims():
    sim('lanza',540,960,150,src_launch,ground=GEN['eje'][0][1]/2+6)
    b=CAP['base'][0]; yg=meta('cap_dia')['eje'][0][1]
    sim('cap_b',450,800,215,src_catch(b[0]/3,lambda i:b[1]/3,70,140,yg/3),ground=yg/3+4,lift=.03)
    s=meta('cap_ship')['base'][0]
    sim('cap_s',450,800,240,src_catch(s[0]/3,lambda i:s[1]/3,30,82,yg/3),ground=yg/3+4,lift=.03)
# ================= escenas (devuelven lienzo BGR float)
def esc_A(t):
    u=min(t/4,1); f=lambda q:75.8+3.5+26*(1-q)**1.5; i=min(40,int(round(u*40))); q=(f(u)-f(i/40)); a=meta(f'gan_{i:02d}'); a2=meta(f'gan_{min(40,i+1):02d}' if i<40 else 'gan_39'); w=1 if i<40 else -1
    b0,b1=np.array(a['base'][0][:2]),np.array(a2['base'][0][:2]); fr=(f(i/40)-f(u))/((f(i/40)-f(min(40,i+1)/40)) or 1) if i<40 else 0
    d0=a['base'][0][2]; d1=a2['base'][0][2]; dst=lerp(b0,b1,fr); sc=d0/lerp(d0,d1,fr)
    sx,sy=shake(t,3.5); vx,vy=vib(t,1.0+3.2*u); z=1.04+.03*u; S=aff((540,960),(540+sx+vx,960+sy+vy),z)
    cv=np.zeros((H,W,3),f32); place(cv,el('gan_fondo'),S); M=S.copy(); E0=aff(b0,dst,sc); M=np.float32((np.vstack([S,[0,0,1]])@np.vstack([E0,[0,0,1]]))[:2])
    e=[apply(M,p) for p in a['eng'][:3]] ; bp,tp=apply(M,a['base'][0]),apply(M,a['top'][0]); dr=(bp-tp)/np.hypot(*(bp-tp)); ang=-math.degrees(math.atan2(dr[0],dr[1])); pm=21.*sc*z; hw=pm*1.9
    place(cv,el(f'gan_{i:02d}'),M,light=glowmap(bp,hw*5,(1.0,.95,1.05),1.5)); c=np.mean(e,0)
    for j,p in enumerate(e): flame(cv,p,pm*.60,pm*30,ang+(j-1)*1.0,t,.85,1.1,.75,seed=j)
    flame(cv,c+dr*pm*.6,pm*1.5,pm*44,ang,t,.60,1.0,.2,seed=5); glow(cv,c,pm*2.2,(1.1,.98,.98),.5); glow(cv,c,pm*9,(.65,.5,.62),.16)
    place(cv,el('gan_brazo'),S,light=glowmap(c,hw*7,(1,.9,1.),1.1))
    heat(cv,c,hw*3,hw*10,t,3.5); k=smooth(t,3.25,4.0)
    if k>0: glow(cv,c,160+1500*k**1.6,(1.12,1.12,1.2),3.2*k)
    return cv
SEC=[(30,33,4.30),(20,30,4.55),(0,20,4.85)]
def esc_B1(t):
    q=t-4; sx,sy=shake(t,3); vx,vy=vib(t,.6+7*smooth(t,4.5,5.4)); S=aff((540,900),(540+sx+vx,960+sy+vy),1.10+.05*q); m=meta('mot_frio'); P=[apply(S,p) for p in m['eng']]
    cv=np.zeros((H,W,3),f32); place(cv,el('mot_frio'),S); cv[:]=np.clip(cv,0,1)**.86*.86+.012
    on=[]
    for j,p in enumerate(P):
        # orden real del modelo: 3 centro, 10 medio, 20 fuera
        t0=4.22 if j<3 else 4.50+(j-3)*.030 if j<13 else 4.85+(j-13)*.024
        k=smooth(t,t0,t0+.10); fl=1+.9*math.exp(-((t-t0-.08)/.07)**2); on.append(k*fl)
    tot=sum(on)/33; hot=cv2.warpAffine(el('mot_calor'),S,(W,H)); w=np.zeros((H//4,W//4),f32)
    yy,xx=np.mgrid[0:H//4,0:W//4].astype(f32)
    for p,k in zip(P,on):
        if k>0: w+=k*np.exp(-((xx-p[0]/4)**2+(yy-p[1]/4)**2)/(30**2))
    w=cv2.resize(np.clip(w,0,1),(W,H))[...,None]; cv=cv*(1-w)+hot[...,:3]*w
    ctr=np.mean(P,0)
    for j in sorted(range(33),key=lambda j:P[j][1]):
        k=on[j]
        if k<=0: continue
        p=P[j]; r=58*S[0,0]; d=(p-ctr)*.10; flame(cv,p+(0,4),r*.50,r*(6+6*tot),-d[0]*.09,t+j*.13,(.40-.19*tot)*min(k,1.5),.55,.5,seed=j); glow(cv,p,r*.50,(1.2,1.12,1.10),(.80-.25*tot)*k,.62); glow(cv,p,r*1.5,(.75,.42,.52),(.14-.09*tot)*k)
    if tot>0: glow(cv,ctr+(0,60),620,(.62,.46,.60),.16*tot); heat(cv,ctr,460,900,t,6*tot)
    k=smooth(t,5.35,6.35)
    if k>0:
        r=np.random.default_rng(21); ps=[]
        for n in range(64):
            q_=r.random(6); te=5.30+n*.0125; a_=t-te
            if a_>0: rad=lerp(110,330,1-math.exp(-a_*1.6))*(.7+.6*q_[0]); ps.append((q_[1]*1300-110+(q_[2]-.5)*200*a_,2230-(1500+900*q_[3])*a_**.9,rad,q_[4]*500*a_+n*6,q_[5]*50,.95))
        lm=glowmap(ctr+(0,120),520,(.30,.46,.72),.42); puffs(cv,ps,1.,light=lm)
        cv=cv*(1-k**3)+k**3*np.array([.93,.945,.95],f32)
    if t<4.5: cv+=np.array([1.12,1.12,1.2],f32)*(1-smooth(t,4.0,4.42))**1.5*1.2
    return cv
def vapor(t,ox,oy,m,t0,t1,rate,v,up,r0,r1,seed,xs=(-1,1),tau=1.5,fadeT=7.,al=.9):
    """Nubes que ruedan a los lados desde (ox,oy); m = px por metro."""
    r=np.random.default_rng(seed); o=[]
    for i in range(int((t1-t0)*rate)):
        q=r.random(7); te=t0+i/rate; a=t-te; s=xs[i%2]*(.55+.6*q[0])
        if a<=0: continue
        R=v*tau*(1-math.exp(-a/tau))*s+(q[1]-.5)*5+1.6*a*(q[2]-.4); g=1-math.exp(-a/1.3); rad=lerp(r0,r1*(.6+.7*q[3]),g); y=up*a**1.35*(.25+1.1*q[4])+rad*.42
        o.append((ox+R*m,oy-y*m,rad*m,(q[5]-.5)*40*m*g+rad*m*.2,q[6]*50,al*min(1,a/.12)*float(1-smooth(a,fadeT*.45,fadeT))))
    return o
def alt(t): q=max(0,t-T_LO); return 2.9*q*q+.35*q**3
def esc_B2(t):
    m=GEN; o=m['eje'][1]; pxm=(m['eje'][1][1]-m['eje'][2][1])/124.4; q=t-6.3; sx,sy=shake(t,2.); vx,vy=vib(t,2.6*smooth(t,6.3,7.2)); z=1.16-.05*q; dy=alt(t)*pxm
    S=aff((o[0],o[1]-250),(540+sx+vx,1010+sy+vy+min(dy,160)*.35),z); cv=np.zeros((H,W,3),f32); place(cv,el('gen_fondo'),S)
    g=meta('gen_cohete'); e0=g['base'][0]; k=pxm*z*124.4/(g['base'][0][1]-g['top'][0][1]); b=apply(S,(o[0],o[1]-dy)); M=aff(e0,b,k); pt=apply(S,o); fw=4.6*pxm*z; L=min(95+dy/pxm*1.3,190)*pxm*z
    i=(t-6.3)*30+38; s=smoke('lanza',i); Ms=np.float32((np.vstack([S,[0,0,1]])@np.array([[2,0,0],[0,2,0],[0,0,1.]]))[:2])
    lit=glowmap((b[0],pt[1]-30),150*z,(.22,.46,.95),.62)+glowmap((b[0],pt[1]-20),60,(.6,.7,1.),.5)
    place(cv,el('gen_cohete'),M,light=glowmap(b,90,(.55,.75,1.05),1.1))
    yc=int(np.clip(pt[1]+6,10,H)); flame(cv[:yc],b-(0,3),fw,L,0,t,1.0,.45,.30,seed=1); flame(cv[:yc],b,fw*.7,L*.55,0,t*1.1,.6,.3,seed=2); glow(cv,b+(0,16),34,(.9,.95,1.05),.45,1.6)
    heat(cv,b,120,L*1.2,t,2.5); oversmoke(cv,s,Ms,.8,light=lit*.6); puffs(cv,vapor(t,pt[0],apply(S,m['eje'][0])[1]+3,pxm*z,4.7,9.5,80,50,2.9,2.0,15.,3,tau=1.9,fadeT=11.,al=.8),1.,light=lit); glow(cv,(b[0],lerp(b[1],pt[1],.5)),120,(.30,.45,.75),.16,1.5)
    # hielo que se desprende
    r=np.random.default_rng(4)
    for n in range(70):
        t0=6.7+r.random()*2.2; q2=t-t0; hh=r.uniform(25,120); xx=r.uniform(-4.6,4.6)
        if q2>0:
            p=apply(S,(o[0]+(xx+q2*xx*.5)*pxm,o[1]-dy-hh*pxm+4.9*q2*q2*pxm)); 
            if p[1]<pt[1]: cv2.line(cv,(int(p[0]),int(p[1]-2-q2*5)),(int(p[0]),int(p[1])),(.93,.93,.92),1,cv2.LINE_AA)
    k=1-smooth(t,6.3,6.95)
    if k>0: cv=cv*(1-k)+k*np.array([.93,.945,.95],f32)
    return cv
def esc_B3(t):
    q=t-9.35; hi=smooth(q,0,3.7); cv=sky(lerp(np.array([.78,.60,.44]),np.array([.36,.17,.07]),hi),lerp(np.array([.90,.80,.70]),np.array([.70,.46,.28]),hi)); sx,sy=shake(t,13); vx,vy=vib(t,2.2)
    c,a=clouds(120+q*9,-q*70-q*q*26,1.7,.30,1.5,2); a=a*.8*(1-hi*.3); cv=cv*(1-a)+c*a
    m=meta('asc_cohete'); z=1.18-.10*q; b0=np.mean([p[:2] for p in m['eng']],0); S=aff((540,960),(540+sx+vx,760+sy+vy+30*q),z); b=apply(S,b0); fw=np.ptp([p[0] for p in m['eng']])/2*z
    for n in range(16):   # estela
        y=b[1]+500+n*70-((q*620)%70); r=60+n*13
        glow(cv,(b[0]+math.sin(n*1.7+q*2)*r*.2,y),r,(.32,.33,.35),.10)
    flame(cv,b+(0,fw*.2),fw*.98,1500,0,t,.55,1.0,.0,seed=3); flame(cv,b+(0,fw*.05),fw*.92,760,0,t*1.1,.72,.30,.30,seed=4)
    place(cv,el('asc_cohete'),S,light=glowmap(b,110,(.75,.8,1.05),1.0)); ex=[apply(S,p) for p in m['eng']]
    for p in ex: glow(cv,p,fw*.17,(1.2,1.12,1.1),.55)
    glow(cv,b+(0,40),fw*1.5,(.95,.85,.95),.25); heat(cv,b,fw*2.4,800,t,4)
    k=smooth(t,11.5,12.75)
    if k>0:
        for sd in(1,5): c,a=clouds(sd*90+q*8,-(t-11.5)*430-sd*200,3.1,.10+.62*k,1.0,sd); a=np.clip(a*(.4+k),0,1); cv=cv*(1-a)+a*c
        w=smooth(t,12.3,12.85); cv=cv*(1-w)+w*np.array([.95,.955,.96],f32)
    return cv
def esc_C(t):
    q=t-12.85; cv=np.zeros((H,W,3),f32)+np.array([.018,.008,.005],f32); stars(cv,.5*smooth(q,.3,1.)); fol=smooth(t,15.5,17.1); vx,vy=vib(t,.7+2.5*math.exp(-((t-14.05)/.18)**2)); sx,sy=shake(t,7)
    v=smooth(YY,300,1700)[...,None]; cv+=v*np.array([.20,.085,.03],f32); earth(cv,560,4550-fol*900,3100,28+q*.5,.80,1.1,blur=2.2)
    A=-24-q*1.0; z=1.42; mb,ms=meta('sep_booster'),meta('sep_ship'); j=np.array(mb['top'][0][:2]); c0=np.array([575+sx+vx,860+sy+vy])
    ax=np.array([math.sin(math.radians(-A)),-math.cos(math.radians(-A))])*np.array([-1,1]); s=max(0,t-14.15); ds=ax*(26*s+92*s*s)*(1.0); db=-ax*(12*s+20*s*s)+np.array([-10*s*s,14*s*s]); rb=A-5.2*s*s
    cam_=-db*fol*.8+np.array([40,-160])*fol; pj=c0+db+cam_; ps=c0+ds+cam_; Mb=aff(j,pj,z,rb); Ms=aff(j,ps,z,A)
    ig=smooth(t,13.55,13.8); L=glowmap(ps,190,(1.05,.82,.72),2.6*ig*math.exp(-s*1.3)); place(cv,el('sep_booster'),Mb,light=L,gain=1.12)
    be=np.mean([apply(Mb,p) for p in mb['eng']],0); k=smooth(t,13.0,13.05)*(1-.80*smooth(t,13.3,13.6)); 
    flame(cv,be,34*z,900,-rb*0+rb,t,.62*k*(1-fol*.6),2.4,kind='vac',seed=7)
    if ig>0:
        e=np.mean([apply(Ms,p) for p in ms['eng']],0); fan=math.exp(-s*1.1)
        for sd,an in((1,A-64),(2,A+64),(3,A-88),(4,A+88)): flame(cv,ps-ax*10,17,330+70*math.sin(t*37+sd),an,t+sd,.95*ig*fan,1.5,kind='vac',seed=sd)
        flame(cv,e,30*z,180+1100*smooth(s,0,1.5),A,t,1.1*ig,3.0,.3,kind='vac',seed=8); flame(cv,e,18*z,120+420*smooth(s,0,1.2),A,t,.9*ig,1.2,.5,kind='vac',seed=9); glow(cv,ps-ax*8,95,(1.25,1.1,1.05),1.0*ig*max(.35,fan)); glow(cv,ps,330,(.55,.36,.30),.40*ig*max(.3,fan))
    place(cv,el('sep_ship'),Ms,light=glowmap(ps,120,(1.05,.9,.8),1.2*ig),gain=1.12)
    r=np.random.default_rng(8)                      # hielo y restos
    for n in range(60):
        if s>0: a=r.uniform(0,6.28); sp=r.uniform(20,210); p=pj+np.array([math.cos(a),math.sin(a)])*sp*s*(.6+.4*s); cv2.circle(cv,(int(p[0]),int(p[1])),1 if n%4 else 2,(.85,.85,.85),-1,cv2.LINE_AA)
        else: r.uniform(0,1);r.uniform(0,1)
    w=1-smooth(t,12.85,13.45)
    if w>0: c,a=clouds(90,-q*900,3.1,.8*w,1.,1); a=np.clip(a*w*1.6,0,1); cv=cv*(1-a)+a*c; cv=cv*(1-w**2)+w**2*np.array([.95,.955,.96],f32)
    return cv
def esc_D1(t):
    q=t-16.6; vx,vy=vib(t,.8+4.5*math.exp(-((t-20.6)/.10)**2)+1.5*smooth(t,19.2,19.5)); sx,sy=shake(t,12); cv=sky((.66,.42,.24),(.90,.77,.62))
    c,a=clouds(60+q*12,q*150,2.0,.34,1.4,6); a*=.85; cv=cv*(1-a)+c*a; m=meta('caida_booster'); z=.92+.12*q; rot=-13*(1-smooth(t,16.6,19.0))+1.5*math.sin(t*1.7); b0=np.mean([p[:2] for p in m['eng']],0)
    S=aff((540,900),(540+sx+vx,800+sy+vy),z,rot); b=apply(S,b0); fw=np.ptp([p[0] for p in m['eng']])/2*z; ig=smooth(t,19.05,19.3); ig2=smooth(t,20.0,20.4)
    if ig>0: flame(cv,b+(0,fw*.15),fw*(.66-.22*ig2),880,rot,t,.72*ig,.55,.4,seed=2); flame(cv,b,fw*.42,460,rot,t*1.1,.6*ig,.3,.6,seed=3)
    place(cv,el('caida_booster'),S,light=glowmap(b,130,(.7,.8,1.05),1.0*ig))
    if ig>0:
        for n,p in enumerate(m['eng']):
            if n<13: glow(cv,apply(S,p),fw*.15,(1.2,1.12,1.1),.75*ig)
        glow(cv,b+(0,30),fw*1.4,(.95,.85,.95),.22*ig); heat(cv,b,fw*2.2,700,t,4)
    return cv
def damp(q,a,f=1.5,d=2.0): return a*math.exp(-d*q)*math.cos(6.283*f*q) if q>0 else 0.
def captura(t,kind):
    """Plano de torre compartido por propulsor y nave. Devuelve lienzo; la camara es un recorte de la placa."""
    B=kind=='b'; tc=25.25 if B else 43.0; ti=20.6 if B else 40.3; el_=('cap_booster' if B else NAVE); m=meta(el_); q=max(0,tc-t); a=t-tc
    b0=np.array(m['base'][0][:2]); D=tc-ti; u=q/D; hz=(78*u**1.9+3.2*smooth(q,0,.9)) if B else (74*u**1.9+3.2*smooth(q,0,.9)); xo=(30 if B else 23)*smooth(u,.10,.98)*(1 if B else 1); rot=(-3.6 if B else 3.6)*math.sin(min(1,u*1.1)*math.pi)*(1 if u>0 else 0)
    sag=.42*(1-math.exp(-7*a))+damp(a,-.22,1.7,2.6) if a>0 else 0; sway=damp(a,1.15,.62,1.0) if a>0 else 0
    p=b0+np.array([xo*PXM,(sag-hz)*PXM])
    if B: z=lerp(1.12,1.38,smooth(t,ti,tc)); fx_=lerp(760,690,smooth(t,ti,tc)); fy=lerp(990,1225,smooth(t,ti,tc-.4))
    else: zo=smooth(t,46.0,50.4); z=lerp(lerp(1.12,1.42,smooth(t,ti,tc)),.80,zo); fx_=lerp(lerp(752,690,smooth(t,ti,tc)),675,zo); fy=lerp(lerp(800,985,smooth(t,ti,tc-.4)),1200,zo)
    sx,sy=shake(t,3.2); vx,vy=vib(t,(1.7 if a<0 else 5.5*math.exp(-a*5))*(1 if t<46 else 0)); cy=lerp(900,960,0 if B else zo); S=aff((fx_,fy),(540+sx+vx,cy+sy+vy),z)
    # limites de la placa
    S[0,2]=min(0,max(W-1350*S[0,0],S[0,2])); S[1,2]=min(0,max(H-2400*S[1,1],S[1,2]))
    cv=np.zeros((H,W,3),f32); place(cv,el('cap_dia'),S); ang=np.interp(t,[tc-2.1,tc-.55,tc-.12],[26,3.2,0]); ang=int(round(ang)); A_=S.copy(); A_[1,2]+=sag*PXM*z
    V=np.float32((np.vstack([S,[0,0,1]])@np.vstack([aff(b0,p,1.,rot+sway),[0,0,1]]))[:2])
    if a>0:   # pivota sobre los brazos, no sobre la base
        pv=np.array([b0[0],CAP['base'][0][1]-60.8*PXM]); V=np.float32((np.vstack([S,[0,0,1]])@np.vstack([aff(pv,pv+(0,sag*PXM),1.,sway),[0,0,1]]))[:2])
    e=[apply(V,x) for x in m['eng']]; n=(e[30:32] if False else e[:2]) if (B and q<1.6) else (e[:3] if B else e[:6:2] if False else [e[i] for i in SL]); off=1-smooth(t,tc+.03,tc+.16); kk=off*(1 if B else 1)
    nb=np.mean(n,0); lit=glowmap(nb+(0,20),85*z,(.75,.82,1.05),1.1*kk); place(cv,el(f'cap_af_{ang}'),A_,light=glowmap(nb,240*z,(.7,.8,1.),.8*kk))
    if kk>0:
        w=(1.05 if q<1.6 or not B else 2.1)*PXM*z; L=(54 if B else 48)*PXM*z*(1 if q>1.2 else .86)
        for j,x in enumerate(n): flame(cv,x,w*.70,L*.82,rot+(j-.5)*.8,t+j*.2,.70*kk,.65,.75,seed=j)
        flame(cv,nb+(0,6),w*1.15,L,rot,t,.45*kk,.8,seed=6); glow(cv,nb+(0,10),20*z,(1.2,1.1,1.1),.5*kk)
    place(cv,el(el_),V,light=lit); place(cv,el(f'cap_an_{ang}'),A_,light=glowmap(nb,240*z,(.7,.8,1.),.8*kk))
    if kk>0: heat(cv,nb,70*z,520*z,t,2.6); glow(cv,nb+(0,40),150*z,(.45,.42,.55),.12*kk,1.6)
    Ms=np.float32((np.vstack([S,[0,0,1]])@np.array([[3,0,0],[0,3,0],[0,0,1.]]))[:2]); s=smoke('cap_b' if B else 'cap_s',(t-ti)*30); g0=apply(S,(b0[0],meta('cap_dia')['eje'][0][1])); oversmoke(cv,s,Ms,.45*(1-smooth(a,.5,4))); puffs(cv,vapor(t,g0[0],g0[1]+10*z,PXM*z,tc-2.6,tc+.05,46,34,2.2,1.6,10.5,11 if B else 12,tau=1.4,fadeT=6.5,al=.62),1.,light=glowmap((nb[0],g0[1]-20),150*z,(.25,.42,.75),.5*kk),tint=(.97,.985,1.) if t<46 else lerp(np.array([.97,.985,1.]),np.array([.62,.72,.92]),float(smooth(t,45.9,47.5))))
    return cv,S,z
SL=[0,1,2]
def esc_D2(t):
    return captura(t,'b')[0]
def esc_E(t):
    q=t-26.6; cv=np.zeros((H,W,3),f32)+np.array([.012,.006,.004],f32); stars(cv,.35); sx,sy=shake(t,3); z=smooth(q,0,5.6); earth(cv,250-q*16,2870+q*16,2020,-20-q*1.1,1.05,1.)
    m=meta('orb_ship'); S=aff((960,980),(610+sx-q*7,690+sy+q*5),.98+.018*q,-62-q*.9); L=np.zeros((H,W,3),f32); mv=smooth(YY,300,1500)[...,None]*np.array([.22,.13,.06],f32)
    sat=el('orb_sat'); sc=np.array(meta('orb_sat')['c'][0][:2]); path=np.array(m['path']); cnt=0; d0=path[8][2]
    for n in range(23,-1,-1):
        t0=28.0+n*3.2/24; s=t-t0
        if s<=0: continue
        cnt+=1; pos=1+s*20+s*s*8
        if pos>=len(path)-1.01: continue
        i=int(pos); p=lerp(path[i],path[i+1],pos-i); k=min(1,s/.12); Mx=np.float32((np.vstack([S,[0,0,1]])@np.vstack([aff(sc,p[:2],path[4][2]/p[2]*.92,s*9*(1 if n%2 else -1)),[0,0,1]]))[:2]); place(cv,sat,Mx,k,gain=1.35)
    place(cv,el('orb_ship'),S,gain=1.25,light=mv+.0)
    k=smooth(t,31.0,32.15)      # el Sol asoma en el borde -> primer plasma
    if k>0:
        p=(640,950); glow(cv,p,30+40*k,(1.2,1.2,1.25),1.6*k); glow(cv,p,130+900*k**2,(.62,.72,1.10),1.0*k+.9*k**3); glow(cv,p,900*k+50,(.9,.9,1.),.35*k,.035)
        w=smooth(t,31.7,32.2); cv=cv*(1-.55*w)+w*np.array([.62,.50,1.05],f32)*.9
    return cv,cnt
def esc_F(t):
    q=t-31.7; I=smooth(t,31.9,34.6); off=smooth(t,35.35,36.1); vx,vy=vib(t,1.2+3.6*I*(1-off)); sx,sy=shake(t,4); S=aff((540,960),(540+sx+vx,960+sy+vy),1.05+.012*q); cv=np.zeros((H,W,3),f32)+np.array([.05,.018,.02],f32)
    earth(cv,-300,3500,2500,40+q,.35,.9,blur=5); X,Y=hx,hy
    # flujo: el plasma viene de la panza (izquierda) y resbala hacia arriba-derecha
    ax,ay=.60,-.80; s=X*ax+Y*ay; n=-X*ay+Y*ax; w=samp(N3,s*.10-t*160,n*.16)*46; w2=samp(N1,s*.09-t*200,n*.4+w)*16
    f=lambda k1,k2,sp:samp(N1,s*k1-t*sp,(n+w+w2)*k2); a=f(.060,1.0,300); b=f(.11,2.3,520); c=f(.045,.42,220)
    dens=np.clip(.50+.24*a+.17*b+.28*c,0,2); edge=smooth(X,980,120)*.95+.22; hot=np.clip(dens*edge*1.25,0,2.2); hot=cv2.resize(hot.astype(f32),(W,H)); g=cv2.resize(np.clip(.5+.5*b,0,1.5).astype(f32),(W,H))
    pal=lambda h:np.stack([np.interp(h,[0,.3,.6,1,1.5,2.2],[.05,.42,.86,.62,.72,1.1]),np.interp(h,[0,.3,.6,1,1.5,2.2],[.01,.07,.24,.46,.78,1.15]),np.interp(h,[0,.3,.6,1,1.5,2.2],[.03,.26,.80,1.10,1.25,1.3])],-1).astype(f32)
    P=pal(hot)*(.16+.95*I)*(1-off); cv+=P*.85
    e=el('pb_frio')*(1-I)+el('pb_calor')*I; x=cv2.warpAffine(e,S,(W,H)); al=x[...,3:]; cv=cv*(1-al)+x[...,:3]*(1.5-.45*I)*(1-off*.3)
    # plasma pegado al borde: halo desplazado de la silueta
    m=al[...,0]; h1=cv2.GaussianBlur(m,(0,0),9); h2=cv2.GaussianBlur(m,(0,0),42); rim=np.clip(h1*(1-m)*2,0,1); wide=np.clip(h2*(1-m)*2,0,1); ins=np.clip((1-h1)*m*2,0,1)
    fl=(.65+.6*g)*(1-off); cv+=(rim[...,None]*np.array([.95,.72,1.25],f32)*1.15+wide[...,None]*np.array([.72,.26,.95],f32)*.62)*(fl*(.10+.95*I))[...,None]+ins[...,None]*np.array([.45,.38,1.0],f32)*(.55*fl*I)[...,None]; cv+=al*P*.20
    r=np.random.default_rng(int(t*30))
    for _ in range(int(16*I*(1-off))): p=np.array([r.uniform(0,900),r.uniform(200,1900)]); L=r.uniform(30,150); cv2.line(cv,(int(p[0]),int(p[1])),(int(p[0]+ax*L),int(p[1]+ay*L)),(.8,1.0,1.4),1,cv2.LINE_AA)
    w=1-smooth(t,31.7,32.35); cv+=w*np.array([.62,.50,1.05],f32)*.8
    k=smooth(t,35.45,36.15)
    if k>0: sk=sky((.66,.42,.24),(.90,.77,.62)); cv=cv*(1-k)+sk*k
    return cv
def esc_G1(t):
    q=t-35.8; ig=smooth(t,37.55,37.8); u=smooth(t,37.7,40.1); i=u*45 if t>37.7 else 0; vx,vy=vib(t,1.+2.2*ig+4*math.exp(-((t-40.4)/.1)**2)); sx,sy=shake(t,13); cv=sky((.66,.42,.24),(.90,.77,.62))
    c,a=clouds(q*18,q*165+300,2.0,.36,1.4,7); a*=.88; cv=cv*(1-a)+c*a; i=i+(4+4*math.sin((t-35.8)*3.3-1.2))*float(1-smooth(t,37.45,38.1)); n=int(np.clip(round(i),0,45)); m=meta(f'giro_{n:02d}'); wob=2.2*math.sin(q*3.1)*(1-u); z=1.08+.09*smooth(t,35.8,38); S=aff((540,540),(530+sx*.7+vx,860+sy+vy),z,wob)
    fr=i-n; n1=int(np.clip(n+(1 if fr>0 else -1),0,45)); m1=meta(f'giro_{n1:02d}'); g=lambda mm,k:np.array(mm[k][0][:2]); P0,P1=g(m,'base'),g(m,'top'); Q0=lerp(P0,g(m1,'base'),abs(fr)); Q1=lerp(P1,g(m1,'top'),abs(fr))   # giro continuo entre poses
    va,vb=P1-P0,Q1-Q0; S=np.float32((np.vstack([S,[0,0,1]])@np.vstack([aff(P0,Q0,np.hypot(*vb)/np.hypot(*va),math.degrees(math.atan2(vb[1],vb[0])-math.atan2(va[1],va[0]))),[0,0,1]]))[:2])
    E_=[apply(S,m['eng'][j]) for j in SL]; b,tp=apply(S,m['base'][0]),apply(S,m['top'][0]); d=(b-tp); d=d/np.hypot(*d); an=-math.degrees(math.atan2(d[0],d[1])); px=np.hypot(*(np.array(m['base'][0][:2])-np.array(m['top'][0][:2])))/52*z; px=max(px,9)
    if ig>0:
        for j,p in enumerate(E_): flame(cv,p,px*.85,px*34,an+(j-1)*1.2-7*math.sin(u*math.pi),t+j*.2,.95*ig,.7,.7,seed=j)
        flame(cv,np.mean(E_,0),px*1.7,px*44,an-7*math.sin(u*math.pi),t,.75*ig,.9,seed=5); 
        for n2 in range(9): qv=n2*.10; glow(cv,np.mean(E_,0)+d*px*(34+n2*9),px*(3+n2*.9),(.35,.36,.38),.16*ig*(1-n2/9))
    x=el(f'giro_{n:02d}'); place(cv,x,S,light=glowmap(np.mean(E_,0),px*12,(.75,.85,1.05),1.5*ig),gain=1.06)
    # estela tenue por friccion en caida
    if ig>0: glow(cv,np.mean(E_,0)+d*px,px*2.0,(1.2,1.1,1.1),.9*ig); heat(cv,np.mean(E_,0),px*6,px*30,t,3)
    k=1-smooth(t,35.8,36.5)
    if k>0: cv=cv*(1-.5*k)+.5*k*np.array([.80,.74,.98],f32)
    return cv
def esc_GH(t):
    cv,S,z=captura(t,'s'); k=smooth(t,45.9,47.5)
    if k>0: o=np.zeros_like(cv); place(o,el('cap_ocaso'),S); o=np.clip(o,0,1)**1.28*np.array([.86,.92,.98],f32); cv=cv*(1-k)+o*k
    if k>0: glow(cv,(880,1010),300,(.10,.28,.55),.32*k); glow(cv,(880,1010),900,(.10,.20,.38),.16*k)
    return cv
# ================= montaje
CX=[(20.60,esc_D1,esc_D2),(40.30,esc_G1,esc_GH)]
def nube(cv,t,c,w,vy=-420,seed=1):
    k=max(0,1-abs(t-c)/w); k=k*k*(3-2*k)
    if k<=0: return cv
    for sd in(seed,seed+4): c_,a=clouds(sd*90+t*20,(t-c)*vy+sd*77,3.1,.08+.72*k,1.,sd); a=np.clip(a*(.25+1.2*k),0,1); cv=cv*(1-a)+a*c_
    q=float(smooth(k,.55,1)); return cv*(1-q)+q*np.array([.95,.955,.96],f32)
def imagen(t):
    cnt=None
    def X(a,b,t0,t1): k=float(smooth(t,t0,t1)); return a(t) if k<=0 else b(t) if k>=1 else a(t)*(1-k)+b(t)*k
    if t<4: cv=esc_A(t)
    elif t<6.35: cv=esc_B1(t)
    elif t<9.45: cv=esc_B2(t)
    elif t<12.85: cv=esc_B3(t)
    elif t<16.95: cv=nube(esc_C(t),t,16.95,.55,vy=520)
    elif t<20.7: cv=nube(esc_D1(t),t,16.95,.55,vy=520)
    elif t<26.95: cv=nube(esc_D2(t),t,26.95,.6,vy=60)
    elif t<31.75:
        cv,cnt=esc_E(t); cv=nube(cv,t,26.95,.75,vy=60)
    elif t<32.3: k=float(smooth(t,31.75,32.25)); e,cnt=esc_E(t); cv=e*(1-k)+esc_F(t)*k
    elif t<35.85: cv=esc_F(t)
    elif t<36.2: k=float(smooth(t,35.85,36.2)); cv=esc_F(t)*(1-k)+esc_G1(t)*k
    elif t<40.5: cv=esc_G1(t)
    else: cv=esc_GH(t)
    return cv,cnt
KEY={'órbita','entero','diciembre','motores','despega','dieciséis','separa','propulsor','heavy','torre','brazos','atrapan','aire','nave','tierra','satélites','atmósfera','plasma','panza','gira','atrapa','etapas','historia','bitácora','jairo','catorce','veinticuatro'}
GR={'A':[3,2,4],'B':[2,2,2,3,3,3,2],'C':[3,3,2,2],'D':[2,3,2,2,3,4,2,3],'E':[3,2,3,2,2],'F':[2,2,3],'G':[3,3,1,4,3,3,3,3],'H':[2,3]}
SRC={'A':"Este cohete fue a la órbita y volvió entero.",'B':"Texas, veintiuno de diciembre. Starship enciende treinta y tres motores y despega. Es el vuelo número dieciséis.",'C':"A los dos minutos y veinte, se separa en dos.",'D':"El propulsor, el Super Heavy, regresa solo. Frena junto a la torre, y dos brazos gigantes lo atrapan en el aire.",'E':"La nave sigue: catorce vueltas a la Tierra y veinticuatro satélites liberados.",'F':"Luego cruza la atmósfera, envuelta en plasma.",'G':"Cae de panza, enciende tres motores, gira, y la misma torre también la atrapa. Las dos etapas, por primera vez en la historia.",'H':"Sígueme en Bitácora de Jairo."}
def subs():
    o=[]
    for k,g in GR.items():
        w=json.load(open(f'audio/voz/{k}.json')); s=SRC[k].split(); assert len(w)==len(s)==sum(g),(k,len(w),len(s),sum(g)); i=0
        for n in g: o.append([VO[k]+w[i][0]-.04,VO[k]+w[i+n-1][0]+w[i+n-1][1]+.10,[(s[j],VO[k]+w[j][0]) for j in range(i,i+n)]]); i+=n
    for a,b in zip(o,o[1:]): a[1]=b[0] if b[0]-a[1]<.35 else a[1]
    return o
SUB=subs(); lim=lambda s:s.strip('.,:;').lower()
def subtitulo(cv,t):
    for a,b,ws in SUB:
        if a<=t<b:
            vis=[(s,t>=tw-.04) for s,tw in ws]; key=[lim(s) in KEY for s,_ in ws]; f=font(62); sp=f.getlength(' '); tot=sum(f.getlength(s) for s,_ in ws)+sp*(len(ws)-1); x=540-tot/2; pop=smooth(t,a,a+.09)
            for (s,tw),k in zip(ws,key):
                wd=f.getlength(s); on=smooth(t,tw-.05,tw+.05); im=text([(s,NARANJA if k else BLANCO)],62); puttext(cv,im,x+wd/2,1405,float(.42+.58*on)*float(pop),float(.95+.05*on)); x+=wd+sp
            return
def fade(t,a,b,i=.25,o=.25): return float(smooth(t,a,a+i)*(1-smooth(t,b-o,b)))
def reloj(cv,txt,k): 
    puttext(cv,text([(txt,BLANCO)],44,b'Bold',2),70,262,k*.95,left=True)
def textos(cv,t,cnt):
    k=fade(t,-.12,3.75,.14,.35)
    if k>0: puttext(cv,text([('VOLVIÓ',BLANCO)],132),540,300,k,1.0+.02*t/4); puttext(cv,text([('ENTERO',NARANJA)],132),540,432,k,1.0+.02*t/4)
    k=fade(t,6.7,9.9)
    if k>0: puttext(cv,text([('TEXAS · 21 DIC 2026',BLANCO)],52,b'Bold',2),70,262,k,left=True)
    k=fade(t,13.5,16.5)
    if k>0: reloj(cv,'T+00:02:20',k)
    k=fade(t,23.4,26.7)
    if k>0: reloj(cv,'T+00:06:29',k)
    k=fade(t,27.7,31.9)
    if k>0 and cnt is not None: puttext(cv,text([(f'{cnt:02d}',NARANJA),(' / 24',BLANCO)],84,b'ExtraBold'),70,285,k,left=True); puttext(cv,text([('SATÉLITES LIBERADOS',BLANCO)],34,b'Bold',2),70,358,k,left=True)
    k=fade(t,41.3,46.0)
    if k>0: reloj(cv,'T+22:33',k)
    k=fade(t,43.45,46.3,.3,.5)
    if k>0: puttext(cv,text([('PRIMERA VEZ',BLANCO)],100),540,385,k,.96+.04*float(smooth(t,43.45,43.8))); puttext(cv,text([('EN LA HISTORIA',NARANJA)],100),540,490,k,.96+.04*float(smooth(t,43.45,43.8)))
    k=float(smooth(t,46.7,47.3))
    if k>0: puttext(cv,text([('Bitácora de Jairo',NARANJA)],86),540,330,k); puttext(cv,text([('@bitacora_de_jairo',BLANCO)],50,b'Bold'),540,425,k); puttext(cv,text([('Animación ilustrativa',BLANCO)],32,b'Medium'),540,1470,k*.9)
VIG=(1-.24*np.clip((np.hypot((XX-540)/760,(YY-960)/1220)),0,1.3)**2.6)[...,None].astype(f32)
def cuadro(t):
    cv,cnt=imagen(t); cv=cv.astype(f32); bloom(cv,.30,.88); cv*=VIG
    cv=np.where(cv>.80,.80+.20*np.tanh((cv-.80)/.32),cv); g=cv.mean(2,keepdims=True); cv=g+(cv-g)*1.07; cv=cv+.045*np.sin((np.clip(cv,0,1)-.5)*np.pi*2)*-1*-.6
    r=np.random.default_rng(int(round(t*30))); gr=cv2.resize(r.normal(0,1,(H*2//3,W*2//3)).astype(f32),(W,H)); cv+=(gr*.0125)[...,None]
    cv=np.clip(cv,0,1).astype(f32); textos(cv,t,cnt); subtitulo(cv,t); f=float(smooth(t,49.55,49.97)); cv*=1-f
    return (np.clip(cv,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sims': sims()
    elif m=='cuadro':
        import time,traceback
        for x in sys.argv[2:]:
            a=time.time()
            try: cv2.imwrite(f'out/m_{float(x):05.2f}.jpg',cuadro(float(x)),[1,93]); print(x,round(time.time()-a,2),flush=True)
            except Exception as e: print('FALLO',x,str(e)[:150],traceback.extract_tb(e.__traceback__)[-2:])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); fn=f'cache/tramo_{a:04d}.mp4'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','10','-g','1','-pix_fmt','yuv420p','-threads','1',fn+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(cuadro(i/30).tobytes())
        p.stdin.close(); p.wait(); os.rename(fn+'.tmp.mp4',fn); print('tramo',a,b,flush=True)
