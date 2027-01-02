"""Plataforma de Florida: costa atlantica, matorral verde, lagunas, torre antigua, tanque elevado, esfera y orilla de la laguna."""
from util import *; import cv2, bpy, base as B, sitio, extras as X, plan as P, stills
from base import F2,R2,W3,GF,_fbm
orilla=lambda v:612+26*np.sin(v/310+.6)+9*np.sin(v/97+2)
def mapa(seed=5):
    """Agua, vegetacion, arena, humedad en la malla (u profundidad, v lateral)."""
    rng=np.random.default_rng(seed); NU,NV=B.NU,B.NV; sh=(NU,NV); du,dv=(B.U1-B.U0)/NU,2*B.VH/NV; u=(B.U0+(np.arange(NU)+.5)*du)[:,None]; v=(-B.VH+(np.arange(NV)+.5)*dv)[None]
    A=_fbm(rng,sh,(150/du,170/dv),6,.55); b=_fbm(rng,sh,(46/du,40/dv),5,.6); q=_fbm(rng,sh,(12/du,11/dv),4,.6); w=_fbm(rng,sh,(90/du,80/dv),4,.5); s=u-orilla(v)
    h=.95+.28*b+.10*q-1.5*np.clip((A-.62)*2.2,0,1)                                               # charcas alargadas en el matorral
    for u0,am,wl,ph,w0 in((365,24,420,.4,15),(468,18,330,2.2,9),(-250,22,300,1.1,11)): c=u0+am*np.sin(v/wl*TAU+ph)+14*w; d=np.abs(u-c)-w0*(1+.5*np.sin(v/70+ph)+.25*b); h=np.minimum(h,np.clip(d/16,-1,3)+.2*q)
    r=np.hypot(u+4,(v-6)); pad=np.maximum(np.abs(u+4)-92,np.abs(v-6)-98)+5*w; h=np.maximum(h,np.clip(1.25-pad/26,-9,1.4)); ring=np.abs(r-205+3*w)-5.5; via=np.maximum(np.abs(u+14-.05*(v-90))-15,80-v)
    cam=np.minimum(np.minimum(ring,via),np.maximum(np.abs(v+96-.06*u)-5,-(u+4)+80)); cam=np.minimum(cam,np.maximum(np.abs(u-540-.10*v)-4,0*v-99)); h=np.maximum(h,np.clip(1.-cam/8,-9,1.)); h=np.where(s>-70,np.maximum(h,1.),h); h=np.where(s>-6,1.-np.clip((s+6)/9,0,1)*1.2,h)
    duna=np.clip(1-np.abs(s+30)/26,0,1); playa=np.clip((s+27)/9+.5*b*.4,0,1); wat=np.clip(.5-h*9,0,1); wet=np.maximum(np.clip(1-h*2.6,0,1)*(s<-60),np.clip((s+11)/8,0,1)); claro=np.clip(1-np.maximum(cam,0)/5,0,1)
    veg=np.clip(1.02+.34*b+.30*q+.25*w-1.5*np.clip(1-pad/20,0,1)-1.4*claro-1.6*playa-.35*np.clip(1-h*4,0,1)*(s<-60),0,1); sand=np.clip(.02+.22*A+1.*claro+1.2*playa+.9*np.clip(1-pad/40,0,1),0,1); MAPA['s'],MAPA['veg'],MAPA['wat'],MAPA['cam']=s.astype(np.float32),veg,wat,cam
    return np.stack([wat,veg,sand,wet],-1).astype(np.float32),h
MAPA={}
def rumbo(): return rotz(math.atan2(F2[1],F2[0]))
def oceano(c):
    m,n,out=material('oceano'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; u=n.vm('DOT_PRODUCT',g,(*F2,0)); v=n.vm('DOT_PRODUCT',g,(*R2,0)); sn=lambda p,wl,ph,a:n.m('MULTIPLY',n.m('SINE',n.m('ADD',n.m('DIVIDE',p,wl),ph)),a); oo=n.m('ADD',612,n.m('ADD',sn(v,310,.6,26),sn(v,97,2.,9))); s=n.m('SUBTRACT',u,oo)
    w1=n.noise(n.vm('MULTIPLY',g,(1,1,1)),.018,4,.55,.5); w2=n.noise(g,.11,5,.62,.6); w3=n.noise(g,.9,5,.66,.4); ss_=n.m('ADD',s,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',w1,.5),34),n.m('MULTIPLY',n.m('SUBTRACT',w2,.5),12))); esp=0
    for p,a_,k in((4.,4.5,1.),(21.,5.,.95),(43.,4.,.75),(70.,3.,.5)):                   # lineas de rompiente
        d=n.m('ABSOLUTE',n.m('SUBTRACT',ss_,p)); e=n.m('MULTIPLY',n.ss(d,a_,a_*.25),k); e=n.m('MULTIPLY',e,n.ss(n.noise(g,.030,3,.6,.3,),.34,.50) if p>10 else 1.); esp=e if isinstance(esp,int) else n.m('MAXIMUM',esp,e)
    lace=n.m('MULTIPLY',n.ss(s,62,6),n.ss(n.noise(g,.20,7,.72,1.2),.52,.60)); esp=n.m('MAXIMUM',esp,n.m('MULTIPLY',lace,.55)); esp=n.m('MULTIPLY',esp,n.ss(w3,.30,.52))
    col=n.mix(n.ss(s,10,150),(.085,.105,.085),(.010,.026,.034)); col=n.mix(esp,col,(.80,.80,.78)); hb=n.m('ADD',n.m('MULTIPLY',n.noise(n.xyz(n.m('MULTIPLY',u,.05),n.m('MULTIPLY',v,.014),0),1.,4,.6,.4),2.2),n.m('ADD',n.m('MULTIPLY',w2,1.1),n.m('MULTIPLY',w3,.16)))
    principled(n,out,Base_Color=col,Roughness=n.fmix(esp,n.fmix(n.ss(u,700,5000),.13,.30),.8),IOR=1.34,Normal=n.bump(hb,1.,n.fmix(n.ss(u,700,6000),.55,.30))); b=Batch(); vs=np.linspace(-900,900,160); us=orilla(vs)-7
    V=[W3(a,d,.07) for a,d in zip(us,vs)]+[W3(60000,d*60,.07) for d in vs]; k=len(vs); b.add(V,[[i,i+1,k+i+1,k+i] for i in range(k-1)]); o=b.out('oceano_m',c,m,False); 
    if o.data.polygons[0].normal.z<0: o.data.flip_normals()
def mata_protos(c):
    """Palmito serrano, arbusto redondo y palma de abanico, con hojas de tarjeta."""
    rng=np.random.default_rng(3); pr=coll('prototipos'); out={'arb':[],'palma':[]}
    for k,(c0,c1) in enumerate((((.010,.020,.006),(.048,.066,.018)),((.016,.024,.010),(.072,.078,.030)),((.008,.015,.006),(.034,.050,.017)))): m=simple(f'hoja_{k}',c1,.55,0,.02,.9,.9); m['k']=k
    for i in range(7):
        n=900; d=nz(rng.normal(0,1,(n,3))); d[:,2]=np.abs(d[:,2])*.9+.02; lob=1+.30*np.sin(d[:,0]*4+i)+.22*np.sin(d[:,1]*5+2*i); r=rng.uniform(.62,1.,n)**.5*lob; p=d*r[:,None]*np.array([1.,1.,.78]); a=nz(rng.normal(0,1,(n,3))+d*1.2); b_=nz(np.cross(a,rng.normal(0,1,(n,3)))); L_,w_=rng.uniform(.10,.20,(n,1)),rng.uniform(.035,.07,(n,1))
        V=np.stack([p-a*L_*.3-b_*w_,p-a*L_*.3+b_*w_,p+a*L_+b_*w_*.25,p+a*L_-b_*w_*.25],1).reshape(-1,3); F=np.arange(n*4).reshape(-1,4); o=mesh(f'arb_{i}',V,F,pr,bpy.data.materials[f'hoja_{i%3}'],False); out['arb'].append(o)
    for i in range(4):
        b,f=Batch(),Batch(); hh=(6.5,8.5,7.4,5.6)[i]; cur=rng.uniform(-.5,.5,2); pts=[np.array([cur[0]*(z/hh)**2,cur[1]*(z/hh)**2,z]) for z in np.linspace(0,hh,9)]; b.path(pts,.17,9,r2=.13); top=pts[-1]
        for j in range(46):                       # hojas de abanico costilladas
            az=rng.uniform(0,TAU); el=rng.uniform(-.9,1.25); dr=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]); q=top+dr*rng.uniform(.7,1.1)+[0,0,.1]; b.tube(top,q,.018,5); s_=nz(np.cross(dr,[0,0,1.])+1e-6); up=np.cross(s_,dr); R_=rng.uniform(.75,1.05)
            for t in np.linspace(-1.25,1.25,15): e=q+(dr*math.cos(t)+s_*math.sin(t))*R_-np.array([0,0,.30*R_*(1-.3*abs(t))]); w_=up*.0+np.cross(nz(e-q),up)*.032; m_=q+(e-q)*.55+[0,0,.07]; f.add([q,m_-w_,e,m_+w_],[[0,1,2,3]])
        o=b.out(f'palma_t{i}',pr,simple('palma_tronco',(.060,.046,.032),.9,0,.01,6,.5),True); g=f.out(f'palma_h{i}',pr,bpy.data.materials['hoja_1'],False); out['palma'].append((o,g))
    return out
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def planta(c,objs,p,s,a,sz=1.):
    for o in(objs if isinstance(objs,tuple) else (objs,)): q=o.copy(); c.objects.link(q); q.hide_render=False; q.location=p; q.rotation_euler[2]=a; q.scale=(s,s,s*sz)
def vegeta(c,pr,n,rng,u0,u1,hv):
    """Arbustos y palmas segun el mapa."""
    u=rng.uniform(u0,u1,n); v=rng.uniform(-1,1,n)*hv(u); iu=((u-B.U0)/(B.U1-B.U0)*B.NU).astype(int).clip(0,B.NU-1); iv=((v+B.VH)/(2*B.VH)*B.NV).astype(int).clip(0,B.NV-1); ok=(MAPA['veg'][iu,iv]>.45+.35*rng.random(n))&(MAPA['wat'][iu,iv]<.2)&(MAPA['cam'][iu,iv]>6)&(MAPA['s'][iu,iv]<-36); u,v=u[ok],v[ok]; k=0
    for a,b in zip(u,v): s=rng.choice([1.,1.5,2.2,3.],p=(.26,.34,.27,.13))*rng.uniform(.8,1.2); planta(c,pr['arb'][rng.integers(7)],W3(a,b,.5),s,rng.uniform(0,TAU),rng.uniform(.6,1.)); k+=1
    for a,b in zip(u[::34],v[::34]): planta(c,pr['palma'][rng.integers(4)],W3(a,b,.3),rng.uniform(.8,1.15),rng.uniform(0,TAU))
    print('plantas',k,flush=True)
def flush(c,L,pre):
    for n,b_,mt in L: b_.out(pre+n,c,bpy.data.materials[mt],n in('w','g','i'))
def antigua(c,M):
    """Torre fija antigua con pararrayos y brazo, tanque elevado, esfera blanca y nave de montaje sin marcas."""
    S,D,W_,G,Wi=(Batch() for _ in range(5)); q=rumbo(); o=W3(196,-84); t=12.; 
    sitio.truss(S,o,o+[0,0,82],t,t,20,.62,.34,up=tuple(W3(1,0))); 
    for i in range(20): D.box(o+[0,0,2+i*4.1],(t+.9,t+.9,.45),q); D.box(o+W3(0,0,3.6+i*4.1),(3.2,3.2,2.2),q)
    S.beam(o+[0,0,82],o+[0,0,88],6.,6.); G.path([o+[0,0,88],o+[0,0,112]],.55,10,r2=.20); [G.path([o+[0,0,106],W3(196+a,-84+b_,0)],.03,4) for a,b_ in((120,0),(-120,20))]
    S.beam(o+W3(-2,6,60),o+W3(-4,24,60),2.6,3.2); D.box(o+W3(-4,26,59),(5,5,6),q,bevel=.2)
    flush(c,(('s',S,'torre_pintura'),('d',D,'torre_oscuro'),('g',G,'galvanizado')),'antA_'); G=Batch(); p=W3(118,57); W_.rev([(.001,71),(4,71.3),(8.6,74),(10.2,78.5),(9.6,83),(6.5,86.3),(.001,87.6)],56,tuple(p)); Wi.path([p+[0,0,0],p+[0,0,72]],1.5,24)
    for i in range(6): a=i*TAU/6+.3; r_=lambda z:13.5-5.2*z/76; f=lambda z,b_=0:p+np.array([r_(z)*math.cos(a+b_),r_(z)*math.sin(a+b_),z]); W_.path([f(0),f(76)],.55,12); [W_.path([f(z),f(z,TAU/6)],.22,8) for z in(19,38,57)]; [G.path([f(z),f(z+19,TAU/6)],.07,5) for z in(0,19,38,57)]; [G.path([f(z+19),f(z,TAU/6)],.07,5) for z in(0,19,38,57)]
    flush(c,(('w',W_,'pintura_blanca'),('g',G,'galvanizado'),('i',Wi,'pintura_blanca')),'antB_'); W_,G,Wi=Batch(),Batch(),Batch()
    for e,rr in((W3(40,86),10.5),(W3(74,-118),8.)):
        a=np.linspace(-math.pi/2,math.pi/2,40); W_.rev([(max(.001,rr*math.cos(x)),rr+3.2+rr*math.sin(x)) for x in a],64,tuple(e)); [Wi.path([e+rr*.93*np.array([math.cos(x),math.sin(x),0]),e+rr*.93*np.array([math.cos(x),math.sin(x),0])+[0,0,rr+3.2]],.28,10) for x in np.arange(10)/10*TAU]; G.path([e+[rr*.4,0,2*rr+2.9],e+[rr+.6,0,rr+3],e+[rr+.6,0,0]],.22,8)
    flush(c,(('w',W_,'pintura_blanca'),('g',G,'galvanizado'),('i',Wi,'pintura_blanca')),'esf_')
def recorta(umax=560.):
    """Quita del equipo los edificios lejanos que caerian en el mar."""
    import bmesh
    for o in list(bpy.data.objects['ENTORNO_EQ'].children_recursive):
        if o.type!='MESH': continue
        n=len(o.data.vertices); a=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',a); m=np.array(o.matrix_world); u=(a.reshape(-1,3)@m[:3,:3].T+m[:3,3])[:,:2]@F2
        if u.max()<umax: continue
        if u.min()>umax: bpy.data.objects.remove(o); continue
        q=bmesh.new(); q.from_mesh(o.data); q.verts.ensure_lookup_table(); bmesh.ops.delete(q,geom=[q.verts[i] for i in np.nonzero(u>umax)[0]],context='VERTS'); q.to_mesh(o.data); q.free()
def preparar(c,quick,seed=5):
    B.U0,B.U1,B.VH,B.NU,B.NV=-460.,760.,620.,3300,3300; B.marisma=mapa; B.matorral=lambda *a,**k:None
    sitio.build([(0,-120,30,60,.6,.05)]); X.regrade(); X.cylinders(c); XM=X.mats(); B.rehacer(c,XM,quick=quick,plantas=False); recorta(); oceano(c); antigua(c,None); return XM
def luz(R,el=4.2,az=None,e=7.,haz=15000.,hc=(.80,.50,.35),st=.080):
    """Amanecer a contraluz sobre el mar; az en grados respecto al eje de la vista (+ derecha)."""
    a=math.atan2(F2[1],F2[0])-math.radians(az); E_=math.radians(el); R.sun((math.cos(E_)*math.cos(a),math.cos(E_)*math.sin(a),math.sin(E_)),e,.010,(1,.60,.33)); R.sky(el,math.degrees(a),st=st,dust=1.1,cirrus=1.,cum=.8,sol=.55,cal=.90); stills.haze(haz,hc)
def laguna(c,pr,rng,quick):
    """Laguna entre la camara (u=-4300) y la plataforma: agua, barras con pasto y orilla lejana con palmas."""
    m,n,out=material('agua_laguna'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; u=n.vm('DOT_PRODUCT',g,(*F2,0)); v=n.vm('DOT_PRODUCT',g,(*R2,0)); hb=n.m('ADD',n.m('MULTIPLY',n.noise(n.xyz(n.m('MULTIPLY',u,.55),n.m('MULTIPLY',v,.16),0),1.,5,.6,.5),.030),n.m('MULTIPLY',n.noise(n.xyz(n.m('MULTIPLY',u,.05),n.m('MULTIPLY',v,.02),0),1.,3,.5,.3),.16)); principled(n,out,Base_Color=(.014,.020,.021),Roughness=.07,IOR=1.34,Normal=n.bump(hb,1.,.5)); b=Batch(); b.add([W3(-4400,-900,.02),W3(-4400,900,.02),W3(-452,900,.02),W3(-452,-900,.02)],[[0,1,2,3]]); o=b.out('agua_lag',c,m,False)
    if o.data.polygons[0].normal.z<0: o.data.flip_normals()
    d0=-4300.; d=np.exp(np.linspace(math.log(90),math.log(3850),760)); x=np.linspace(-1,1,360); D,X_=np.meshgrid(d,x,indexing='ij'); V_=X_*(D*.056+6); nb=_fbm(rng,D.shape,(26,120),5,.55); nf=_fbm(rng,D.shape,(7,30),4,.6); ld=np.log(D); h=-.9*np.ones_like(D)
    for c_,w_,k in((math.log(150),.13,1.),(math.log(262),.075,.8),(math.log(430),.10,.95),(math.log(760),.07,.8),(math.log(1250),.10,.9),(math.log(2150),.08,.9),(math.log(3700),.16,1.5)): h=np.maximum(h,k*(1-((ld-c_-.10*nb)/w_)**2)+.25*nf-.25)
    h=np.clip(h,-.5,1.2)*.55; U_=d0+D; Vv=U_[...,None]*np.array([*F2,0])+(V_+10)[...,None]*np.array([*R2,0]); Vv[...,2]=h; a,k=D.shape; i,j=np.meshgrid(np.arange(a-1),np.arange(k-1),indexing='ij'); F=np.stack([i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j],-1).reshape(-1,4)[:,::-1]; o=mesh('barras',Vv.reshape(-1,3),F,c,simple('lodo_lag',(.070,.052,.034),.75,0,.05,.6,.5),True)
    if o.data.polygons[0].normal.z<0: o.data.flip_normals()
    if 'P' in pr: import verde; return verde.orillas(c,pr,rng,quick,d0,d,h,nf,a,k)
    for lo,hi,N,hh,wd,nm in((90,520,26000 if not quick else 7000,.62,.013,'a'),(520,1600,26000 if not quick else 6000,.9,.04,'b')):
        r=np.exp(rng.uniform(math.log(lo),math.log(hi),N*3)); w=rng.uniform(-1,1,N*3); iu=np.searchsorted(d,r).clip(0,a-1); iv=((w+1)/2*(k-1)).astype(int); ok=(h[iu,iv]>.10)&(nf[iu,iv]>-.5+rng.normal(0,.5,N*3)); r,w=r[ok][:N],w[ok][:N]; p=(d0+r)[:,None]*F2+(10+w*(r*.056+6))[:,None]*R2; X.meadow(c,None,rng,p,hh,wd,11,'pasto_lag_'+nm,.30)
    r=np.exp(rng.uniform(math.log(700),math.log(3840),9000)); w=rng.uniform(-1,1,9000); iu=np.searchsorted(d,r).clip(0,a-1); iv=((w+1)/2*(k-1)).astype(int); ok=(h[iu,iv]>.16); r,w=r[ok],w[ok]
    for i,(a_,b_) in enumerate(zip(r,w)):
        p=W3(d0+a_,10+b_*(a_*.056+6),.1); planta(c,pr['arb'][rng.integers(7)],p,rng.uniform(.8,2.2)*(1+.35*(a_>2500)),rng.uniform(0,TAU),.8)
        if a_>2600 and i%7==0: planta(c,pr['palma'][rng.integers(4)],p,rng.uniform(.9,1.5),rng.uniform(0,TAU))
