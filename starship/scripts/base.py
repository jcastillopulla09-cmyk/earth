"""Base de lanzamiento v3: marisma con canales, anillo de lanzamiento de 6 patas, zocalo de la torre, equipo y edificios lejanos."""
import sys,math; sys.path.insert(0,'scripts'); import bpy,numpy as np
from util import *; import sitio,plan as P
from sitio import TX,TW,TH,ZP,truss
from scipy.ndimage import gaussian_filter as GF
TAU=2*math.pi; F2=np.array([-math.cos(P.AZT),-math.sin(P.AZT)]); R2=np.array([F2[1],-F2[0]])      # adelante / derecha vistos desde la camara
W3=lambda f,l,z=0.: np.array([F2[0]*f+R2[0]*l,F2[1]*f+R2[1]*l,z])
U0,U1,VH=-460.,7540.,1500.; NU,NV=5000,3000
def _fbm(rng,sh,s0,o=5,g=.5):
    r=0; a=1.
    for i in range(o):
        s=(s0[0]/2**i,s0[1]/2**i)
        if min(s)<.7: break
        n=GF(rng.normal(0,1,tuple(int(q/max(1,min(s)*.5))+8 for q in sh)).astype(np.float32),tuple(max(.8,v/max(1,min(s)*.5)) for v in s)); n/=n.std()
        import cv2; r=r+a*cv2.resize(n,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC); a*=g
    return r/np.std(r)
def marisma(seed=11):
    """Mapas (NU profundidad x NV lateral): agua, vegetacion, arena, humedad."""
    rng=np.random.default_rng(seed); sh=(NU,NV); du,dv=(U1-U0)/NU,2*VH/NV; u=(U0+(np.arange(NU)+.5)*du)[:,None]; v=(-VH+(np.arange(NV)+.5)*dv)[None]
    A=_fbm(rng,sh,(260/du,180/dv),6,.55); B=_fbm(rng,sh,(70/du,45/dv),5,.6); C_=_fbm(rng,sh,(16/du,12/dv),4,.6); W_=_fbm(rng,sh,(120/du,90/dv),4,.5)
    far=np.clip((u-900)/2600,0,1); near=np.clip((260-u)/160,0,1); h=.55+.50*A+.20*B+.05*C_-1.15*far+.9*near-.75*np.exp(-((u-520)/260)**2)*np.clip((np.abs(v+40)-60)/200,0,1)
    dist=np.full(sh,1e9,np.float32)
    for (u0,am,wl,ph,w0,sl) in ((330,70,610,.3,13,.18),(470,95,820,1.9,24,-.22),(690,110,1050,4.0,34,.10),(980,120,1300,2.2,52,-.08),(210,40,330,5.1,5,.42)):       # canales serpenteantes
        c=u0+sl*v+am*np.sin(v/wl*TAU+ph)+.38*am*np.sin(v/wl*TAU*2.7+ph*2)+18*W_; w=w0*(1+.45*np.sin(v/190+ph)+.18*B); s=np.sqrt(1+(sl+am*TAU/wl*np.cos(v/wl*TAU+ph))**2); dist=np.minimum(dist,np.abs(u-c)/s-w)
    cr=np.abs(W_+.35*B); creek=np.where((u>120),(cr-.055)*26,9.)                                     # esteros finos
    h=np.minimum(h,np.clip(dist/26,-1,3)+.25*C_*.2); h=np.minimum(h,np.clip(creek,-.4,3)+np.clip((300-u)/60,0,5))
    pad=np.maximum(np.abs(u+4)-88,np.abs(v-6)-92)+7*W_; h=np.maximum(h,np.clip(1.2-pad/26,-9,1.4)); road=np.abs(v-(-70-.16*u+22*np.sin(u/210)))-6; h=np.maximum(h,np.where(u>-460,.7-np.clip(road/9,0,9),-9)*(u<1500)-(u>=1500)*9)
    p2=np.maximum(np.abs(u-3130)-330,np.abs(v-120)-620)+90*W_+40*B; h=np.maximum(h,np.clip(.95-p2/70,-9,1.)); p3=np.abs(v-(-560-.02*u+60*np.sin(u/600)))-14+6*W_; h=np.maximum(h,np.clip(.8-p3/16,-9,.8)*((u>1500)&(u<3300))-9*((u<=1500)|(u>=3300)))
    water=np.clip(.5-h*9,0,1); wet=np.clip(1-h*2.6,0,1); veg=np.clip(.5+.42*B+.30*C_+.45*W_-1.3*np.clip(1.-pad/34,0,1)-.9*np.clip(1-h*4.2,0,1)-1.2*np.clip(1-road/7,0,1),0,1); sand=np.clip(.40+.55*A-.25*B+.9*np.clip(1-pad/60,0,1),0,1)
    return np.stack([water,veg,sand,wet],-1).astype(np.float32),h
PAL=dict(sd=((.165,.108,.064),(.270,.188,.118)),md=((.064,.046,.031),(.118,.084,.056)),gr=((.012,.020,.007),(.062,.066,.022)),seco=(.092,.068,.030),ks=.75)
def suelo(c,root):
    m4,h=marisma(); globals()['MAPA']=m4; im=bpy.data.images.new('marisma',NV,NU,alpha=True,float_buffer=False); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(m4.ravel()); im.pack()
    m,n,out=material('marisma'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; fu=n.vm('DOT_PRODUCT',g,(*F2,0)); fv=n.vm('DOT_PRODUCT',g,(*R2,0)); uv=n.xyz(n.m('DIVIDE',n.m('ADD',fv,VH),2*VH),n.m('DIVIDE',n.m('SUBTRACT',fu,U0),U1-U0),0)
    t=n.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Cubic'; t.extension='EXTEND'; n.set(t.inputs[0],uv); q=n.new('ShaderNodeSeparateColor'); n.set(q.inputs[0],t.outputs[0]); wat,veg,sand=q.outputs[0],q.outputs[1],q.outputs[2]; wet=t.outputs[1]
    f1=n.noise(g,.45,6,.66,.4); f2=n.noise(g,2.6,5,.66); f3=n.noise(g,.06,5,.6,.5); f4=n.noise(g,9.,3,.7)
    sd=n.mix(f1,*PAL['sd']); md=n.mix(f3,*PAL['md']); gr=n.mix(f2,*PAL['gr']); gr=n.mix(n.m('MULTIPLY',n.ss(f3,.42,.70),PAL['ks']),gr,PAL['seco'])
    land=n.mix(n.ss(n.m('ADD',sand,n.m('MULTIPLY',n.m('SUBTRACT',f1,.5),.6)),.42,.66),md,sd); v_=n.ss(n.m('ADD',veg,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',f2,.5),1.1),n.m('MULTIPLY',n.m('SUBTRACT',f1,.5),1.3))),.42,.58); land=n.mix(v_,land,gr); land=n.mix(n.m('MULTIPLY',wet,.55),land,(.052,.043,.033))
    fx=n.m('ADD',fu,n.m('MULTIPLY',n.m('SUBTRACT',n.noise(g,.012,2,.4),.5),90)); tr=0
    for per,ang,seed in((31.,.35,0.),(43.,-.55,11.),(57.,1.25,23.)):
        cr=n.m('ADD',n.m('MULTIPLY',fx,math.cos(ang)),n.m('ADD',n.m('MULTIPLY',fv,math.sin(ang)),seed)); d=n.m('ABSOLUTE',n.m('SUBTRACT',n.m('MULTIPLY',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',cr,per)),.5),per),0)); dd=n.m('ABSOLUTE',n.m('SUBTRACT',d,.95)); e=n.ss(dd,.42,.12); tr=e if isinstance(tr,int) else n.m('MAXIMUM',tr,e)
    tr=n.m('MULTIPLY',n.m('MULTIPLY',tr,n.ss(f3,.40,.60)),n.m('SUBTRACT',1,n.m('MULTIPLY',v_,.6))); land=n.mix(n.m('MULTIPLY',tr,.62),land,(.052,.036,.024))
    w_=n.ss(n.m('ADD',wat,n.m('MULTIPLY',n.m('SUBTRACT',f1,.5),.35)),.42,.58); rip=n.noise(n.vm('MULTIPLY',g,(1,1,1)),.8,5,.62,.4); hb=n.m('ADD',n.m('MULTIPLY',f2,.22),n.m('ADD',n.m('MULTIPLY',f4,.05),n.m('MULTIPLY',n.m('MULTIPLY',v_,n.noise(g,1.4,5,.7)),.9)))
    col=n.mix(w_,land,(.030,.034,.030)); ro=n.fmix(w_,n.fmix(wet,.95,.55),.045); principled(n,out,Base_Color=col,Roughness=ro,IOR=1.36,Normal=n.bump(n.fmix(w_,hb,n.m('MULTIPLY',rip,.012)),1.))
    # malla: rejilla fina cerca con relieve suave, plano hasta el horizonte
    us=np.concatenate([np.linspace(-460,700,420),np.linspace(710,7500,120)]); vs=np.linspace(-1,1,300); vs=np.sign(vs)*np.abs(vs)**1.7*1480; gu,gv=np.meshgrid(us,vs,indexing='ij'); iu=np.clip(((gu-U0)/(U1-U0)*NU).astype(int),0,NU-1); iv=np.clip(((gv+VH)/(2*VH)*NV).astype(int),0,NV-1); hs=GF(np.clip(h,-.1,1.3),(2,3))
    z=(np.clip(hs[iu,iv],0,1.3)*.85)*np.clip((np.maximum(np.abs(gu+4)-80,np.abs(gv-6)-86))/40,0,1); V=gu[...,None]*np.array([*F2,0])+gv[...,None]*np.array([*R2,0]); V[...,2]=z-.02; a,b=len(us),len(vs); i,k=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); F=np.stack([i*b+k,i*b+k+1,(i+1)*b+k+1,(i+1)*b+k],-1).reshape(-1,4)[:,::-1]
    o=mesh('marisma_m',V.reshape(-1,3),F,c,m,True,root); B=Batch(); s=60000.; B.add([W3(-s,-s,-.35),W3(s,-s,-.35),W3(s,s,-.35),W3(-s,s,-.35)],[[0,1,2,3]]); m2,n2,o2=material('laguna_lejos'); g2=n2.new('ShaderNodeNewGeometry').outputs['Position']; principled(n2,o2,Base_Color=(.030,.036,.034),Roughness=.09,IOR=1.34,Normal=n2.bump(n2.noise(g2,.10,4,.6,.4),.35)); B.out('laguna_l',c,m2,False,root)
    return m4,h
def losa_mat():
    m,n,out=material('losa_base'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; x,y,z=n.sep(g); f=n.noise(g,.08,6,.62,.5); f2=n.noise(g,1.7,6,.68); st=n.noise(n.vm('MULTIPLY',g,(.03,.5,1)),1.,4,.6,.6)
    jx=n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',x,7.5)),.5)); jy=n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',y,7.5)),.5)); j=n.ss(n.m('MAXIMUM',jx,jy),.490,.497)
    c_=n.mix(f,(.120,.090,.066),(.225,.182,.140)); c_=n.mix(n.m('MULTIPLY',n.ss(f2,.50,.75),.45),c_,(.120,.100,.082)); c_=n.mix(n.m('MULTIPLY',n.ss(st,.56,.70),.42),c_,(.080,.072,.064)); r=n.m('SQRT',n.m('ADD',n.m('MULTIPLY',x,x),n.m('MULTIPLY',y,y))); c_=n.mix(n.m('MULTIPLY',n.ss(n.m('ADD',r,n.m('MULTIPLY',f,26)),46,20),.62),c_,(.055,.050,.046)); c_=n.mix(n.m('MULTIPLY',j,.55),c_,(.06,.055,.05))
    pud=n.ss(n.noise(g,.05,4,.55,.3),.63,.66); principled(n,out,Base_Color=n.mix(n.m('MULTIPLY',pud,.6),c_,(.045,.040,.035)),Roughness=n.fmix(pud,.86,.10),Normal=n.bump(n.m('MULTIPLY',f2,n.m('SUBTRACT',1,pud)),.10)); return m
def anillo(c,M):
    root=empty('PLATAFORMA',c); S,D,Pp,G,L=(Batch() for _ in range(5)); k=96; a=np.arange(k)/k*TAU; lay=lambda r,z:np.stack([r*np.cos(a),r*np.sin(a),np.full(k,z)],1)
    pr=[(5.0,9.6),(9.0,9.2),(9.9,9.9),(9.9,12.6),(9.3,13.5),(8.9,13.82),(5.0,13.82)]; V=np.concatenate([lay(r,z) for r,z in pr]); q=len(pr); S.add(V,[[l*k+j,l*k+(j+1)%k,((l+1)%q)*k+(j+1)%k,((l+1)%q)*k+j] for l in range(q) for j in range(k)])
    for j in range(24):
        t=j/24*TAU; q=rotz(t); S.box(q@np.array([10.0,0,11.25]),(.22,.34,2.9),q,bevel=.03)
        if j%3==1: D.box(q@np.array([10.25,0,11.2]),(.8,1.5,1.9),q,bevel=.06)
        if j%4==2: Pp.path([q@np.array([10.3,.4,0]),q@np.array([10.3,.4,11.6]),q@np.array([9.6,.4,12.4])],.17,10)
    for j in range(20):
        t=(j+.5)/20*TAU; q=rotz(t); D.box(q@np.array([5.45,0,ZP+.12]),(1.1,.6,.9),q,bevel=.05); D.box(q@np.array([4.78,0,ZP+.72]),(.5,.36,.5),q,bevel=.05); D.box(q@np.array([7.4,0,ZP+.05]),(1.9,.32,.42),q,bevel=.04)
    for j in range(6):
        t=(j+.5)/6*TAU; q=rotz(t); b0,b1=q@np.array([11.0,0,0.]),q@np.array([8.6,0,9.9]); S.beam(b0,b1,2.7,2.1,bevel=.10)
        for f in(.12,.34,.56,.78): p=b0+(b1-b0)*f; S.box(p,(2.5,3.05,.22),q,bevel=.03)
        S.box(q@np.array([11.2,0,.35]),(3.9,4.2,.9),q,bevel=.08); D.box(q@np.array([9.9,1.7,4.4]),(.5,.5,6.5),q,bevel=.04); q2=rotz(t+TAU/12); S.beam(q@np.array([9.7,0,5.6]),rotz(t+TAU/6)@np.array([9.7,0,5.6]),.42,.55,bevel=.03)
        for s in(-.5,0,.5): Pp.path([q2@np.array([12.6,s*2,0]),q2@np.array([12.3,s*2,4.5]),q2@np.array([9.8,s*1.6,9.4])],.13,10)
    for z,r,w in((13.0,10.25,.20),(12.2,10.3,.15),(10.4,10.25,.24)): Pp.path([(r*math.cos(t),r*math.sin(t),z) for t in np.linspace(0,TAU,64,endpoint=False)],w,10,closed=True)
    for hz in(.55,1.1): G.path([(9.2*math.cos(t),9.2*math.sin(t),13.8+hz) for t in np.linspace(0,TAU,72,endpoint=False)],.032,6,closed=True)
    for t in np.linspace(0,TAU,36,endpoint=False): G.path([(9.2*math.cos(t),9.2*math.sin(t),13.7),(9.2*math.cos(t),9.2*math.sin(t),14.9)],.03,6)
    for t in(.55,2.6,4.4):                                   # escaleras de acceso
        q=rotz(t)
        for i in range(4): p0,p1=q@np.array([12.4,(-2.4 if i%2 else 2.4),i*3.3+.2]),q@np.array([12.4,(2.4 if i%2 else -2.4),i*3.3+3.5]); G.beam(p0,p1,.9,.10); G.path([p0+[0,0,1],p1+[0,0,1]],.03,6); G.box(p1,(1.3,1.3,.08),q)
        for sy in(-3,3): G.beam(q@np.array([12.4,sy,0]),q@np.array([12.4,sy,13.8]),.14)
        G.box(q@np.array([11.2,0,13.75]),(2.6,1.4,.08),q)
    S.box((0,0,.30),(17,17,.5),bevel=.06)                    # plancha de acero perforada (diluvio)
    for x in np.arange(-7.5,7.6,1.5): D.box((x,0,.57),(.10,16.5,.05)); D.box((0,x,.57),(16.5,.10,.05))
    for s in(-1,1): Pp.path([(9.5,s*3.2,.9),(30,s*7,.9),(58,s*9,.9)],.55,16,caps=True)
    # brazo de conexion rapida del propulsor
    D.box((-9.9,0,ZP+1.6),(3.2,3.6,3.4),bevel=.12); 
    S.out('mesa',c,M['anillo'],False,root); D.out('mordazas',c,M['darks'],False,root); Pp.out('mesa_tub',c,M['pipe'],True,root); G.out('mesa_gal',c,M['galv'],False,root); return root
def pluma(B,D,p,az,h,reach,s=1.):
    """Grua de celosia sobre orugas."""
    q=rotz(az); T=lambda v:q@np.asarray(v,float)*s+np.asarray(p,float); D.box(T((0,0,2.6)),tuple(np.array((8,5.4,2.8))*s),q,bevel=.15); D.box(T((-4.6,0,3.2)),tuple(np.array((2.2,5.6,2.6))*s),q,bevel=.1)
    for y in(-2.9,2.9): D.box(T((0,y,.8)),tuple(np.array((9.5,1.2,1.6))*s),q,bevel=.3)
    a,b=T((3,0,3.4)),T((reach,0,h)); truss(B,a,b,1.7*s,1.7*s,26,.09*s,.045*s); m_=T((-3.5,0,14)); truss(B,T((-1,0,4)),m_,1.,1.,5,.07,.04)
    for w in(-.5,.5): D.path([m_+[0,0,0],b+q@np.array([0,w,0])],.045,6); D.path([m_,T((-5,w*4,3.5))],.045,6)
    D.path([b,b*[1,1,0]+[0,0,h*.42]],.04,6); D.box(b*[1,1,0]+np.array([0,0,h*.42]),(.7,.7,1.3),bevel=.08)
def equipo(c,M,XM):
    import extras as X; root=empty('ENTORNO_EQ',c); W,D,Pp,G,Y,Cn,L,Or,Hz=(Batch() for _ in range(9)); rng=np.random.default_rng(21)
    # tanques horizontales blancos (izquierda y frente derecho), con soportes y tuberias
    for (f0,l0,nn,ln,rr,az) in((66,-64,7,19,1.75,1.25),(-46,38,8,25,2.0,1.12),(-70,30,5,16,1.5,1.12),(92,40,6,17,1.7,1.3)):
        for i in range(nn):
            o=W3(f0-i*rr*2.5*math.cos(az),l0+i*rr*2.5*math.sin(az)); d=W3(math.sin(az),math.cos(az)); a,b=o-d*ln/2+[0,0,rr+1.1],o+d*ln/2+[0,0,rr+1.1]; W.path([a,b],rr,36,caps=True)
            for e,s in((a,-1),(b,1)): W.path([e,e+d*s*rr*.35,e+d*s*rr*.55],rr*.86,28,r2=rr*.45,caps=True)
            for k in(-.33,0,.33): D.box(o+d*ln*k+[0,0,.8],(.6,2.6,1.6),rotz(math.atan2(d[1],d[0])),bevel=.03)
            Pp.path([b+d*.9,b+d*1.8-[0,0,rr],b+d*1.8+W3(-rr*2.5*math.cos(az),rr*2.5*math.sin(az))-[0,0,rr]],.12,8)
    # tanques verticales
    prof=lambda r,h:[(.001,0),(r,0),(r,h),(r*.92,h+r*.22),(r*.6,h+r*.42),(.001,h+r*.5)]
    for i in range(4):
        for j in range(2):
            p=W3(58+j*11,-104+i*10.5); (W if (i+j)%3 else Pp).rev(prof(3.7,23+3*((i+j)%2)),48,tuple(p)); G.path([p+W3(-3.9,0),p+W3(-3.9,0,24)],.35,8)
    for i in range(4):
        z0=1.2+.5*i; Pp.path([W3(60,-70+i*.7,z0),W3(30,-50+i*.7,z0),W3(12,-34+i*.7,z0),W3(8,-24,z0)],.22+.05*(i%2),12)
    # muros de contencion, contenedores, casetas, generadores
    for s in range(26): Cn.box(W3(-40+s*4.1,46,.55),(4.0,.5,1.1),rotz(math.atan2(F2[1],F2[0])),bevel=.08)
    for s in range(20): Cn.box(W3(-46,-34+s*4.1,.55),(.5,4.0,1.1),rotz(math.atan2(F2[1],F2[0])),bevel=.08)
    for (f,l,h,w,dp) in((20,58,5.5,16,9),(44,66,7,12,10),(-20,70,4,10,7),(78,20,6,22,10),(36,-72,4.5,12,8)): Cn.box(W3(f,l,h/2),(dp,w,h),rotz(math.atan2(F2[1],F2[0])),bevel=.05); Hz.box(W3(f,l,h+.12),(dp+.6,w+.6,.24),rotz(math.atan2(F2[1],F2[0])),bevel=.03); [D.box(W3(f+rng.uniform(-3,3),l+rng.uniform(-4,4),h+.7),(1.6,1.3,1.1),rotz(.6),bevel=.05) for _ in range(3)]
    q=rotz(math.atan2(F2[1],F2[0])+.05)
    for i in range(16): (Or if i%5==0 else W if i%3 else Hz).box(W3(-30+(i%6)*3.0+rng.uniform(-.2,.2),-56-7*(i//6),1.35+2.62*(i%4==3)*0),(2.44,6.06,2.6),q,bevel=.04)
    cen=[(-24,-52),(-12,-60),(18,-40),(30,28),(8,50),(-20,48),(52,-30),(62,12),(-44,60),(26,62)]
    for i in range(95):                                       # material paletizado, en grupos ordenados junto a las casetas
        f0,l0=cen[i%len(cen)]; f,l=f0+((i//10)%4)*2.1+rng.normal(0,.12),l0+((i//40)*2.3)+rng.normal(0,.12)
        s=np.array([1.2,1.0,rng.choice([.35,.7,1.05,1.4])])*rng.uniform(.85,1.1); az_=rotz(math.atan2(F2[1],F2[0])+rng.normal(0,.06)); D.box(W3(f,l,.17),(1.25,1.05,.14),az_); (D,Hz,Or,G,Cn)[int(rng.choice(5,p=(.38,.22,.07,.15,.18)))].box(W3(f,l,s[2]/2+.24),tuple(s),az_,bevel=.05)
    for i in range(26): f,l=(-52,-20+i*2.6) if i<14 else (-12+(i-14)*2.6,40); Or.path([W3(f,l,.1),W3(f,l,.82)],.17,10,r2=.03)      # conos
    for i in range(14): f,l=rng.uniform(-50,80),rng.choice([-1,1])*rng.uniform(26,76); a=rng.uniform(0,3); [Pp.path([W3(f,l+k*.5,.35),W3(f,l+k*.5,.35)+np.array([math.cos(a),math.sin(a),0])*rng.uniform(6,12)],.17,8) for k in range(4)]
    # mastiles de luz
    for f,l in((-52,-30),(-52,44),(40,-46),(48,38),(96,-20),(12,82)):
        p=W3(f,l); G.path([p,p+[0,0,27]],.26,12,r2=.13); D.box(p+[0,0,27],(.5,3.6,1.5),q,bevel=.05)
        for k in range(4): L.box(p+W3(-.3,-1.3+k*.87,27),(.05,.62,1.0),q)
    # plataforma elevadora articulada junto al anillo, camion grua y excavadora
    for (f,l,az,z1,z2) in((-19,9,2.2,9,15),(-9,-20,.7,7,12)):
        p=W3(f,l); qz=rotz(az); D.box(p+[0,0,1.0],(5.2,2.4,1.2),qz,bevel=.12); [D.box(p+qz@np.array([x,y,.5]),(1.,.45,1.),qz,bevel=.2) for x in(-1.9,1.9) for y in(-1.2,1.2)]; a=p+[0,0,1.8]; b=a+qz@np.array([-3.4,0,z1]); e=b+qz@np.array([7.4,0,z2-z1]); W.beam(a,b,.55,.65,bevel=.04); W.beam(b,e,.42,.5,bevel=.04); W.box(e+[0,0,.5],(1.9,1.1,.12),qz); G.path([e+qz@np.array([x,y,1.5]) for x,y in((-.9,-.5),(.9,-.5),(.9,.5),(-.9,.5))],.035,6,closed=True)
    pluma(Y,D,W3(70,34),P.AZT+2.4,62,34); pluma(Or,D,W3(420,150),P.AZT+1.2,78,40); pluma(G,D,W3(36,-58),P.AZT+.9,46,26,.8)
    for (f,l,a) in((-30,-14,.4),(-34,22,2.7),(26,40,1.2)):       # camiones cisterna / plataforma
        B_,Wh,Gl=Batch(),Batch(),Batch(); sitio.vehicle_mesh(B_,Wh,Gl,tuple(W3(f,l,.14)),a+P.AZT,'truck'); i=int(f+100); B_.out(f'cis{i}',c,M['white'],False,root); Wh.out(f'cisr{i}',c,M['rubber'],False,root); Gl.out(f'cisv{i}',c,M['glass'],False,root)
    B_={k:Batch() for k in('white','darks','galv')}; Wh,Gl=Batch(),Batch()
    for i in range(30):
        if i<16: f,l,a=(-24+(i%8)*3.3,33+(i//8)*7,P.AZT+1.5+rng.normal(0,.05))
        else: s=(i-16)*92.+rng.uniform(0,40); f=150+s; l=-70-.16*f+22*math.sin(f/210)+(1.8 if i%2 else -1.8); a=math.atan2(*(W3(1,-.16+22/210*math.cos(f/210))[[1,0]]))
        sitio.vehicle_mesh(B_[('white','white','galv','darks')[i%4]],Wh,Gl,tuple(W3(f,l,.14 if i<16 else .75)),a,'pickup' if i%5 else 'van')
    for k,b in B_.items(): b.out('autos2_'+k,c,M[k],False,root)
    Wh.out('autos2_r',c,M['rubber'],False,root); Gl.out('autos2_v',c,M['glass'],False,root)
    # camionetas angulares alrededor de la torre y en primer plano
    n=0
    for (f,l,a,dk) in((-27,-6,.35,0),(-31,3,.5,1),(-24,17,2.5,0),(-36.5,-25,.10,0),(-36.8,-21.2,.13,1),(-36.4,-17.4,.09,0),(-36.7,-13.6,.12,0),(10,27,1.8,1),(15,30,1.9,0),(-14,-30,.9,0),(-60,-8,.12,0),(-66,14,3.3,1),(-74,-22,.1,0),(-70,-40,1.4,0)): X.truck(f'CTB{n}',c,None,XM,tuple(W3(f,l,.12)),P.AZT+a,bool(dk),getattr(P,'LUCES',0.)); n+=1
    # edificios lejanos: naves altas de montaje con portones, paneles, anexos y equipos de techo
    seco=lambda f,l:MAPA[int(np.clip((f-U0)/(U1-U0)*NU,0,NU-1)),int(np.clip((l+VH)/(2*VH)*NV,0,NV-1)),0]<.25
    Fo,Gc,Ve,Vi=(Batch() for _ in range(4)); qx=lambda f,l,z=0.: W3(f,l,z)
    for (f,l,w,h,np_) in((3050,215,62,92,2),(3080,140,56,72,1)):
        Gc.box(qx(f,l,h/2),(70,w,h),q,bevel=.6); face=f-35.6; Fo.box(qx(f,l,h+.9),(71.5,w+1.6,1.8),q); Fo.box(qx(f,l,3.2),(71.2,w+1.2,6.4),q)
        for k in range(1,int(w/7)): Hz.box(qx(face,l-w/2+k*7,h/2),(.8,.55,h-2),q)
        for z in np.arange(14,h-3,13): Hz.box(qx(face,l,z),(.8,w-1,.7),q)
        for k in range(np_):
            c0=l+(k-(np_-1)/2)*w*.46; dw=w*(.34 if np_>1 else .46); dh=h*.80; Fo.box(qx(face-.3,c0,dh/2),(1.2,dw,dh),q)
            for z in np.arange(8,dh-2,8.5): Hz.box(qx(face-.9,c0,z),(.5,dw-1.2,.55),q)
        Vi.box(qx(face-.2,l,h-5.5),(1.,w*.86,2.4),q)
        for k in range(5): Fo.box(qx(f+rng.uniform(-24,24),l+rng.uniform(-.4,.4)*w,h+3.2),(7,5,4),q)
        G.path([qx(f,l+w*.3,h),qx(f,l+w*.3,h+16)],.45,6,r2=.2)
    for (f,l,w,h,d_) in((3000,262,38,24,40),(2990,300,30,17,34),(3010,88,34,20,36),(2985,52,44,13,30),(3020,345,60,11,40),(3040,-60,70,12,40),(3200,-180,52,15,40),(2950,410,46,13,36),(3120,455,34,20,30)):
        (Gc if h>14 else Hz).box(qx(f,l,h/2),(d_,w,h),q,bevel=.4); Fo.box(qx(f,l,h+.5),(d_+1,w+1,1.),q); Vi.box(qx(f-d_/2-.2,l,h*.62),(.6,w*.8,1.8),q)
        for k in range(int(w/11)): Fo.box(qx(f-d_/2-.3,l-w/2+6+k*11,3.),(.8,5.,6.),q)
    for i in range(70):
        f=rng.uniform(2350,4300); l=rng.uniform(-.16,.22)*f; h=rng.uniform(3.2,6.5); w=rng.uniform(8,20); q3=rotz(rng.uniform(0,3)); f=rng.uniform(2830,3440) if i%4 else f; l=rng.uniform(-430,680) if i%4 else l
        if not seco(f,l): continue
        (Hz,Gc,Fo)[int(rng.choice(3,p=(.5,.35,.15)))].box(qx(f,l,h/2+.4),(w,w*.6,h),q3); Fo.box(qx(f,l,h+.9),(w+1.2,w*.6+1.2,.9),q3)
    for i in range(170):                                       # manchas de matorral bajo
        f0=rng.uniform(1300,3900); l0=rng.uniform(-.2,.26)*f0
        for k in range(int(rng.integers(3,12))):
            f,l=f0+rng.normal(0,26),l0+rng.normal(0,11)
            if not seco(f,l): continue
            r=rng.uniform(1.,3.6); Ve.rev([(r,-.2),(r*1.04,r*.12),(r*.72,r*.34),(r*.35,r*.46),(.01,r*.49)],7,tuple(qx(f,l,0)))
    for nm_,b_,mt_ in(('foso',Fo,'fach_osc'),('gc',Gc,'fach_clara'),('ve',Ve,'mata'),('vi',Vi,'glass')): b_.out('eqf_'+nm_,c,M[mt_],nm_=='ve',root)
    for i in range(9): p=W3(2700+i*150,-300+i*95); G.path([p,p+[0,0,34]],.5,6)
    for nm,b,mt,sm in(('blanco',W,'white',1),('osc',D,'darks',0),('tubos',Pp,'pipe',1),('galv',G,'galv',0),('grua',Y,'white',0),('cn',Cn,'conc',0),('luz',L,'lamp',0),('nar',Or,'naranja',0),('gris',Hz,'gris',0)): b.out('eq_'+nm,c,M[mt],bool(sm),root)
    return root
def matorral(c,m4,rng,quick=False):
    """Matas bajas segun el mapa de vegetacion, en la cuna visible."""
    import extras as X; n=9000 if quick else 90000; f=-250+1150*rng.random(n)**1.25; l=rng.uniform(-1,1,n)*(f+520)*.20; iu=np.clip(((f-U0)/(U1-U0)*NU).astype(int),0,NU-1); iv=np.clip(((l+VH)/(2*VH)*NV).astype(int),0,NV-1); ok=(m4[iu,iv,1]>.30+.45*rng.random(n))&(m4[iu,iv,0]<.3)&~((np.abs(f+4)<74)&(np.abs(l-6)<82)); f,l=f[ok],l[ok]; p=f[:,None]*F2+l[:,None]*R2; h=rng.random(len(p))<.3
    X.meadow(c,None,rng,p[~h],.42,.035,9,'pradera_m',.30); X.meadow(c,None,rng,p[h],.85,.06,11,'pradera_n',.22)
def rehacer(c,XM,quick=False,plantas=True):
    """Sustituye entorno y plataforma del sitio por la base v3 y oscurece la torre."""
    M={k:bpy.data.materials[v] for k,v in dict(white='pintura_blanca',darks='torre_oscuro',pipe='tuberia_inox',galv='galvanizado',conc='hormigon',lamp='lampara',rubber='goma',glass='vidrio_osc',paint='torre_pintura').items()}
    for r in('ENTORNO','PLATAFORMA'):
        for o in list(bpy.data.objects[r].children_recursive): bpy.data.objects.remove(o)
        bpy.data.objects.remove(bpy.data.objects[r])
    M['anillo']=simple('anillo_acero',(.16,.145,.13),.62,.35,.010,.7,.40); M['naranja']=simple('pintura_naranja',(.40,.13,.03),.5,0,.004,2,.2); M['gris']=simple('fachada_gris',(.25,.25,.25),.7,0,.004,.05,.16); M['fach_osc']=simple('fachada_osc',(.060,.064,.072),.6,.1,.004,.05,.2); M['fach_clara']=simple('fachada_clara',(.42,.42,.41),.65,0,.004,.05,.14); M['mata']=simple('mata_v',(.024,.034,.014),.9,0,.3,.6,.4)
    root=empty('ENTORNO',c); m4,h=suelo(c,root); B=Batch(); n=72; a=np.arange(n)/n*TAU; r=1/np.maximum(np.abs(np.cos(a))/70,np.abs(np.sin(a))/78); r=np.minimum(r,86)*(1+.03*np.sin(a*7)+.02*np.sin(a*13+1)); V=[W3(-4+r[i]*math.cos(a[i]),6+r[i]*math.sin(a[i]),.10) for i in range(n)]+[W3(-4,6,.10)]; B.add(V,[[i,(i+1)%n,n] for i in range(n)]); B.add(V[:n]+[v*[1,1,0]-[0,0,.6] for v in V[:n]],[[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)]); o=B.out('losa_v3',c,losa_mat(),False,root)
    if o is not None and o.data.polygons[0].normal.z<0: o.data.flip_normals()
    anillo(c,M); e=equipo(c,M,XM); e.parent=root
    # zocalo blindado de la torre y pintura oscura
    T=bpy.data.objects['TORRE']; S,D,Cn=Batch(),Batch(),Batch(); hw=TW/2
    for z0,z1 in((.6,7.2),(7.5,14.2),(14.5,21.4)):
        for sx,sy in((1,0),(-1,0),(0,1),(0,-1)): S.box((TX+sx*(hw+.1),sy*(hw+.1),(z0+z1)/2),((.25 if sx else TW-.6),(.25 if sy else TW-.6),z1-z0),bevel=.05)
    for sx in(-1,1):
        for sy in(-1,1): Cn.box((TX+sx*hw,sy*hw,2.4),(3.8,3.8,4.8),bevel=.12)
    for i in range(7): D.box((TX+hw+.35,-3.6+i*1.2,10.8),(.25,.12,20.),bevel=.02)
    for i in range(5): D.box((TX+(-4+i*2.),-hw-.35,10.8),(.14,.3,20.),bevel=.02)
    D.box((TX,-hw-3.2,2.2),(7,4.6,4.2),bevel=.1); D.box((TX-7,3,3.),(4,7,6.),bevel=.12); S.out('zocalo',c,M['darks'],False,T); D.out('zocalo_d',c,M['paint'],False,T); Cn.out('zocalo_c',c,M['conc'],False,T)
    oscurecer(); 
    if plantas: matorral(c,m4,np.random.default_rng(8),quick)
    return m4
def oscurecer():
    for nm,k in(('torre_pintura',.36),('galvanizado',.55)):
        for nd in bpy.data.materials[nm].node_tree.nodes:
            if nd.type=='MIX' and nd.data_type=='RGBA':
                for i in(6,7):
                    if not nd.inputs[i].links: v=nd.inputs[i].default_value; nd.inputs[i].default_value=(v[0]*k,v[1]*k,v[2]*k*1.02,1)
            if nd.type=='BSDF_PRINCIPLED' and not nd.inputs['Base Color'].links: v=nd.inputs['Base Color'].default_value; nd.inputs['Base Color'].default_value=(v[0]*k,v[1]*k,v[2]*k,1)
