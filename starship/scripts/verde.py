"""Zona verde de la plataforma 39A segun fotos aereas reales: cesped cortado dentro del anillo, manglar denso, pasto de marisma y lagunas oscuras.
Arboles y arbustos: geometria escaneada de Poly Haven (CC0), repartida por instancias sobre caras."""
from util import *; import os,cv2,bpy,base as B,florida as FL
from base import F2,R2,W3,GF,_fbm
U0,U1,VH,N=-460.,760.,620.,4096; D={}; f32=np.float32
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mx=lambda a,b,t:a+(b-a)*t[...,None]
def mapa(seed=11):
    rg=np.random.default_rng(seed); sh=(N,N); du,dv=(U1-U0)/N,2*VH/N; u=(U0+(np.arange(N)+.5)*du)[:,None].astype(f32); v=(-VH+(np.arange(N)+.5)*dv)[None].astype(f32); F=lambda a,b,o=5,g=.55:_fbm(rg,sh,(a/du,b/dv),o,g).astype(f32)
    A,b,q,w,e=F(52,190,6),F(22,40),F(6,7,5,.62),F(80,80,4,.5),F(1.6,1.7,4,.62); r=np.hypot(u+4,v-6); an=np.arctan2(v-6,u+4); s=u-FL.orilla(v); rr=r+4*w
    pad=np.maximum(np.abs(u+4)-90,np.abs(v-6)-96)+3*w+2*b
    cam=np.abs(r-205+2*w)-4.6
    for a0,a1,cu in((math.pi,.0,.10),(2.45,.0,-.14),(-2.55,.0,.12),(1.85,0,.1),(-1.75,0,-.1),(.9,0,.1),(-.8,0,-.12)): a_=a0+cu*(r-95)/110; d=np.abs((an-a_+math.pi)%(2*math.pi)-math.pi)*r; cam=np.minimum(cam,np.maximum(np.maximum(d-2.7,90-r),r-205))
    for cu_,cv_,ra,rb in((-150,34,21,40),(-148,-62,17,34),(-60,-158,30,18),(-70,160,34,17),(120,-120,22,30),(128,110,26,22)): d=(np.hypot((u-cu_)/ra,(v-cv_)/rb)-1)*min(ra,rb); cam=np.minimum(cam,np.abs(d)-2.1)
    cam=np.minimum(cam,np.maximum(np.abs(u+14-.05*(v-90))-13,92-v)); cam=np.minimum(cam,np.abs(u-548-.07*v+5*w)-3.6)
    cesped=ss(203,198,rr)*(cam>0)*ss(0,6,pad); zan=np.exp(-((r-188+5*w)/2.6)**2)*(np.sin(an*3+1)>.1)+np.exp(-((r-126+6*w)/2.)**2)*(np.sin(an*2.+2.2)>.45)      # zanjas de drenaje
    ber=ss(262+16*b,250+16*b,r)*ss(207,213,r)                                                              # cinturon de manglar
    h=.10+.62*A+.16*b+.05*q; h=np.maximum(h,-.9+1.9*ber); h=np.where((r>250)&(r<300),np.minimum(h,(np.abs(r-277+14*w)-11-5*b)/12),h); h=np.where(r<212,1.,h); h=np.maximum(h,ss(-96,-78,s)*1.1); h=np.maximum(h,1.-np.maximum(cam,0)/5)
    playa=ss(-20,-13,s+4*b); agua=(ss(.03,-.03,h)*(s<-70)).astype(f32); man=(ss(.22,.38,h+.14*b+.08*q)*(r>212)*ss(.5,3.5,cam)*ss(-22,-31,s+5*b)).astype(f32); mar=(ss(-.02,.06,h)*(1-man)*(r>212)*ss(0,2,cam)*(s<-60)).astype(f32)
    ro=ss(.35,-.15,cam).astype(f32)*(pad>-4); su=ss(2,-2,pad)
    c=np.empty(sh+(3,),f32); c[:]=(.050,.055,.022); g1=np.clip(.5+.42*b+.25*q,0,1); pasto=mx(f32([.052,.084,.018]),f32([.098,.128,.036]),g1); pasto=mx(pasto,f32([.190,.160,.075]),ss(.15,1.7,.8*w+.7*b+.5*q)*.72); pasto=mx(pasto,f32([.040,.062,.015]),ss(.5,1.5,-.7*w+.8*b-.4*q)*.6); pasto*=np.clip(1+.20*e+.14*q,.45,1.6)[...,None]; pasto=pasto*(1+.07*np.sign(np.sin(r*.75))*ss(-.6,.6,b))[...,None]; c=mx(c,pasto,np.clip(cesped,0,1)); c=mx(c,f32([.030,.050,.014]),np.clip(zan*cesped,0,1)*.8)
    piso=mx(f32([.014,.024,.008]),f32([.034,.046,.014]),np.clip(.5+.4*q,0,1)); c=mx(c,piso,man); ma=mx(f32([.085,.105,.028]),f32([.185,.175,.068]),np.clip(.5+.45*q+.25*e,0,1)); hueco=ss(-.05,-.75,.9*e+.75*q+.3*b+1.3*(h-.10)); ma=mx(ma,f32([.020,.022,.014]),hueco*.85); c=mx(c,ma,mar)
    con=mx(f32([.335,.300,.250]),f32([.235,.205,.168]),np.clip(.5+.35*q+.3*b,0,1)); c=mx(c,con,su); c=mx(c,mx(f32([.440,.410,.355]),f32([.330,.300,.255]),np.clip(.5+.4*q,0,1)),ro); c=mx(c,mx(f32([.47,.40,.30]),f32([.38,.31,.225]),np.clip(.5+.4*b,0,1))*(1-.45*ss(-8,2,s))[...,None],playa)
    ag=np.clip(agua+hueco*mar*.75*(h<.16),0,1); c=mx(c,f32([.010,.015,.014]),ag); hum=np.clip(ag+.5*mar,0,1)
    D.update(man=man,mar=mar*(1-hueco*.8),agua=ag,cam=cam,s=s,pad=pad,r=r.astype(f32)); FL.MAPA.update(s=s.astype(f32),veg=man,wat=ag,cam=cam); z=np.clip(h,-.1,1.2)*.8*(r>206)+.75*(r<=206)*ss(0,10,pad); z=GF(z.astype(f32),(3,3)); D['z']=z; return c,ag,hum,z
def suelo(c,root):
    al,ag,hum,z=mapa(); m4=np.dstack([ag,hum,D['man'],D['mar']]).astype(f32)
    def im(nm,a,cs): q=bpy.data.images.new(nm,N,N,alpha=True,float_buffer=True); q.colorspace_settings.name=cs; q.alpha_mode='CHANNEL_PACKED'; q.pixels.foreach_set(np.ascontiguousarray(a,f32).ravel()); q.update(); return q
    I=im('verde_col',np.dstack([al,np.ones((N,N),f32)]),'Linear Rec.709'); J=im('verde_dat',np.dstack([ag,hum,D['mar'],np.ones((N,N),f32)]),'Non-Color'); m,n,out=material('marisma'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; fu=n.vm('DOT_PRODUCT',g,(*F2,0)); fv=n.vm('DOT_PRODUCT',g,(*R2,0)); uv=n.xyz(n.m('DIVIDE',n.m('ADD',fv,VH),2*VH),n.m('DIVIDE',n.m('SUBTRACT',fu,U0),U1-U0),0)
    def tx(i): t=n.new('ShaderNodeTexImage'); t.image=i; t.interpolation='Cubic'; t.extension='EXTEND'; n.set(t.inputs[0],uv); return t.outputs[0]
    q=n.new('ShaderNodeSeparateColor'); n.set(q.inputs[0],tx(J)); w_,wet,ma=q.outputs[0],q.outputs[1],q.outputs[2]; f2=n.noise(g,2.6,5,.66); f4=n.noise(g,11.,4,.7); col=tx(I); k=n.m('ADD',.58,n.m('ADD',n.m('MULTIPLY',f2,.46),n.m('MULTIPLY',f4,.42))); col=n.vm('MULTIPLY',col,n.xyz(k,k,k)); rip=n.noise(n.vm('MULTIPLY',g,(1,1,1)),.8,5,.62,.4); hb=n.m('ADD',n.m('MULTIPLY',f2,.25),n.m('MULTIPLY',f4,.09)); w2=n.ss(w_,.35,.65)
    principled(n,out,Base_Color=col,Roughness=n.fmix(w2,.92,.035),IOR=1.34,Normal=n.bump(n.fmix(w2,hb,n.m('MULTIPLY',rip,.012)),1.))
    us=np.concatenate([np.linspace(-460,700,520),np.linspace(710,7500,120)]); vs=np.linspace(-1,1,420); vs=np.sign(vs)*np.abs(vs)**1.5*1480; gu,gv=np.meshgrid(us,vs,indexing='ij'); iu=np.clip(((gu-U0)/(U1-U0)*N).astype(int),0,N-1); iv=np.clip(((gv+VH)/(2*VH)*N).astype(int),0,N-1); zz=np.clip(z[iu,iv],-.02,1.)*np.clip(1-(np.abs(gv)-600)/60,0,1); zz=np.where(gu>FL.orilla(gv)-14,np.clip(-(gu-FL.orilla(gv))*.06,-.4,.8),zz)
    V=gu[...,None]*np.array([*F2,0])+gv[...,None]*np.array([*R2,0]); V[...,2]=zz; a,b=len(us),len(vs); i,k_=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); F=np.stack([i*b+k_,i*b+k_+1,(i+1)*b+k_+1,(i+1)*b+k_],-1).reshape(-1,4)[:,::-1]; mesh('marisma_m',V.reshape(-1,3),F,c,m,True,root)
    Q=Batch(); s_=60000.; Q.add([W3(-s_,-s_,-.35),W3(s_,-s_,-.35),W3(s_,s_,-.35),W3(-s_,s_,-.35)],[[0,1,2,3]]); m2,n2,o2=material('laguna_lejos'); g2=n2.new('ShaderNodeNewGeometry').outputs['Position']; principled(n2,o2,Base_Color=(.012,.018,.017),Roughness=.07,IOR=1.34,Normal=n2.bump(n2.noise(g2,.10,4,.6,.4),.35)); Q.out('laguna_l',c,m2,False,root)
    return np.dstack([ag,D['man'],hum,hum]).astype(f32),z
def preparar(c,quick):
    import sitio,extras as X
    B.U0,B.U1,B.VH,B.NU,B.NV=U0,U1,VH,N,N; B.suelo=_suelo
    B.matorral=lambda *a,**k:None; sitio.build([(0,-120,30,60,.6,.05)]); X.regrade(); X.cylinders(c); XM=X.mats(); B.rehacer(c,XM,quick=quick,plantas=False); FL.recorta(); FL.oceano(c); FL.antigua(c,None); return XM
def _suelo(c,r): m,h=suelo(c,r); B.MAPA=m; return m,h
# ------------------------------------------------ plantas
def hoja_mat(nm,a,b,tr=.42,seca=(.20,.15,.06)):
    """Hoja translucida: color entre a y b segun la planta y la copa; algunas mas secas."""
    m,n,out=material(nm); oi=n.new('ShaderNodeObjectInfo').outputs['Random']; g=n.new('ShaderNodeNewGeometry').outputs['Position']; k=n.m('ADD',n.m('MULTIPLY',oi,.55),n.m('MULTIPLY',n.noise(g,.9,4,.65),.60)); col=n.mix(n.ss(k,.25,.95),a,b); col=n.mix(n.m('MULTIPLY',n.ss(n.noise(g,.045,3,.6),.60,.74),.35),col,seca); d=n.new('ShaderNodeBsdfDiffuse',{0:col}); t=n.new('ShaderNodeBsdfTranslucent',{0:n.vm('MULTIPLY',col,(1.35,1.45,.75))}); gl=n.new('ShaderNodeBsdfGlossy',{0:(.5,.5,.5,1),1:.42}); x=n.new('ShaderNodeMixShader',{0:tr,1:d.outputs[0],2:t.outputs[0]}); y=n.new('ShaderNodeMixShader',{0:.045,1:x.outputs[0],2:gl.outputs[0]}); n.set(out.inputs[0],y.outputs[0]); return m
def protos(rapido=False):
    """Une cada planta escaneada en una malla con el pie en el origen y altura conocida."""
    pr=bpy.data.collections.get('prototipos') or coll('prototipos'); MG=hoja_mat('hoja_manglar',(.030,.052,.012),(.088,.118,.030)); MP=hoja_mat('hoja_marisma',(.085,.105,.026),(.215,.200,.075),.38,(.28,.21,.10)); TR=simple('corteza',(.085,.066,.048),.9,0,.01,6,.4); P={}
    for nm,ar,ob,mt in(('isla','island_tree_02','island_tree_02_LOD1',MG),('sa','searsia_lucida','searsia_lucida_a_LOD1',MG),('sb','searsia_lucida','searsia_lucida_b_LOD1',MG),('sc','searsia_lucida','searsia_lucida_c_LOD1',MG),('roo','wild_rooibos_bush',None,MP),('s4','shrub_04',None,MP)):
        f=f'cache/plantas/{ar}/m.blend'
        if not os.path.exists(f): continue
        with bpy.data.libraries.load(f) as(a,b): b.objects=[x for x in a.objects if (x==ob if ob else 'LOD' not in x or x.endswith('LOD1'))]
        L=[o for o in b.objects if o and o.type=='MESH']
        if not ob: L=sorted(L,key=lambda o:-len(o.data.polygons))[:3]
        for j,o in enumerate(L):
            me=o.data.copy(); k=[('leaf' in x.name or 'leaves' in x.name) if x else False for x in me.materials]; k=k if any(k) else [True]*len(k); co=np.empty(len(me.vertices)*3,f32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); co-=[(co[:,0].min()+co[:,0].max())/2,(co[:,1].min()+co[:,1].max())/2,np.percentile(co[:,2],1)]; H_=co[:,2].max(); co/=H_; me.vertices.foreach_set('co',co.ravel())
            for i in range(len(me.materials)): me.materials[i]=mt if k[i] else TR
            q=bpy.data.objects.new(f'pl_{nm}{j}',me); pr.objects.link(q); P.setdefault(nm,[]).append(q)
    rg=np.random.default_rng(21); P['junco']=[]
    for i in range(6):                                                    # macolla de pasto de marisma: hojas finas arqueadas, altura 1
        n=170; a=rg.uniform(0,TAU,n); b0=rg.normal(0,.20,(n,2)); d=np.stack([np.cos(a),np.sin(a)],1); H_=rg.uniform(.45,1.,n); le=rg.uniform(.15,.75,n)*H_; w=rg.uniform(.010,.022,n)[:,None]*np.stack([-np.sin(a),np.cos(a)],1); z=lambda f:(f*H_)[:,None]; m1=b0+d*(le*.30)[:,None]; m2=b0+d*(le)[:,None]
        V=np.stack([np.concatenate(q,1) for q in((b0-w,z(0.)-.05),(b0+w,z(0.)-.05),(m1+w*.85,z(.62)),(m1-w*.85,z(.62)),(m2,z(1.-.25*i/6)))],1).reshape(-1,3); b=np.arange(n)[:,None]*5; P['junco'].append(mesh(f'pl_junco{i}',V,[b+[0,1,2,3],b+[3,2,4]],pr,MP,False))
    print('protos',{k:[len(o.data.polygons) for o in v] for k,v in P.items()},flush=True); return P
def esparce(c,nm,ob,pos,alt,rng,ancho=1.):
    """Instancia ob (altura 1) sobre una cara por planta: posicion, altura y giro al azar."""
    n=len(pos); a=rng.uniform(0,TAU,n); s=alt/2; ca,sa=np.cos(a)*s,np.sin(a)*s; V=np.stack([np.stack([pos[:,0]+x*ca-y*sa,pos[:,1]+x*sa+y*ca,pos[:,2]],1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3); p=mesh('sem_'+nm,V,np.arange(n*4).reshape(-1,4),c,None,False); q=ob.copy(); c.objects.link(q); q.parent=p; q.matrix_world=Matrix.Identity(4); q.scale=(ancho,ancho,1.); p.instance_type='FACES'; p.use_instance_faces_scale=True; p.instance_faces_scale=1.; p.show_instancer_for_render=False; p.hide_render=False; q.hide_render=False; return p
def sembrar(c,pal,rapido=False,seed=4,P=None,ancho=None,palmas=True):
    rng=np.random.default_rng(seed); P=P or protos(rapido); hv=ancho or (lambda u:36+(u+640)*.24)
    def puntos(campo,dens,um,u0=-400.,u1=600.):
        n=int(dens*(u1-u0)*2*hv(u1)); u=rng.uniform(u0,u1,n); v=rng.uniform(-1,1,n)*hv(u1); k=np.abs(v)<hv(u); u,v=u[k],v[k]; iu=((u-U0)/(U1-U0)*N).astype(int).clip(0,N-1); iv=((v+VH)/(2*VH)*N).astype(int).clip(0,N-1); k=campo[iu,iv]>um+rng.uniform(0,.35,len(u)); u,v,iu,iv=u[k],v[k],iu[k],iv[k]; return np.stack([u*F2[0]+v*R2[0],u*F2[1]+v*R2[1],D['z'][iu,iv]-.08],1),u
    k=.25 if rapido else 1.; p,u=puntos(D['man'],.19*k,.45); al=rng.choice([2.3,3.1,4.2,5.6],len(p),p=(.30,.36,.25,.09))*rng.uniform(.8,1.2,len(p)); t=rng.integers(0,8,len(p)); T=[P['isla'][0],P['sa'][0],P['sb'][0],P['sc'][0],P['isla'][0],P['sa'][0],P['isla'][0],P['sb'][0]]
    for i in range(8): j=t==i; j.any() and esparce(c,f'man{i}',T[i],p[j],al[j]*(1.25 if T[i]!=P['isla'][0] else 1.),rng,1.15)
    q,u=puntos(D['mar'],2.2*k,.12); t=rng.integers(0,6,len(q)); print('juncos',len(q),flush=True)
    for i in range(6): j=t==i; j.any() and esparce(c,f'jun{i}',P['junco'][i],q[j],rng.uniform(.55,1.35,j.sum()),rng,1.25)
    q,u=puntos(D['mar'],.22*k,.35); t=rng.integers(0,4,len(q)); M_=(P.get('roo',[])+P.get('s4',[]))[:4]
    for i in range(4): j=t==i; j.any() and M_ and esparce(c,f'mar{i}',M_[i%len(M_)],q[j],rng.uniform(.40,1.30,j.sum())*rng.uniform(.7,1.,j.sum()),rng,1.35)
    o=p[::90] if palmas else []; [FL.planta(c,pal[rng.integers(4)],tuple(x),rng.uniform(.75,1.1),rng.uniform(0,TAU)) for x in o]; print('verde',len(p),len(q),len(o),flush=True)
def texas(c,XM,quick,seed=6):
    """Marisma de la base de Texas (toma de apertura): mismo mapa de canales, con pasto y matas escaneadas en vez de manchas."""
    B.PAL.update(sd=((.200,.165,.110),(.330,.280,.195)),md=((.058,.050,.033),(.112,.094,.060)),gr=((.026,.042,.012),(.082,.104,.030)),seco=(.150,.128,.056),ks=.55); B.matorral=lambda *a,**k:None; B.rehacer(c,XM,quick=quick,plantas=False); rng=np.random.default_rng(seed); P=protos(quick); M=B.MAPA; q=.25 if quick else 1.
    def puntos(u0,u1,dens,um,z=-.08):
        hw=.15*(u1+460)+12; n=int(dens*q*(u1-u0)*2*hw); u=rng.uniform(u0,u1,n); v=rng.uniform(-hw,hw,n); k=np.abs(v)<.15*(u+460)+12; u,v=u[k],v[k]; iu=((u-B.U0)/(B.U1-B.U0)*B.NU).astype(int).clip(0,B.NU-1); iv=((v+B.VH)/(2*B.VH)*B.NV).astype(int).clip(0,B.NV-1); k=(M[iu,iv,1]>um+rng.uniform(0,.30,len(u)))&(M[iu,iv,0]<.3)&(np.maximum(np.abs(u+4)-84,np.abs(v-6)-88)>0); return np.stack([u[k]*F2[0]+v[k]*R2[0],u[k]*F2[1]+v[k]*R2[1],np.full(k.sum(),z)],1),u[k]
    J=P['junco']; MM=(P.get('roo',[])+P.get('s4',[]))[:4]; T=[P['sa'][0],P['sb'][0],P['sc'][0],P['isla'][0]]; N_=[]
    for a,b,de,um,esc,L,nm in((-90,900,1.15,.09,(.55,1.25),J,'tj'),(900,3400,.055,.10,(1.3,2.6),J,'tk'),(-90,900,.12,.34,(.6,1.5),MM,'tm'),(-90,1100,.030,.40,(1.1,2.7),T,'tv'),(1100,4200,.0060,.30,(1.8,4.2),T,'tw')):
        p,u=puntos(a,b,de,um); t=rng.integers(0,len(L),len(p)); N_.append(len(p))
        for i in range(len(L)): j=t==i; j.any() and esparce(c,nm+str(i),L[i],p[j],rng.uniform(*esc,j.sum()),rng,1.3)
    print('texas',N_,flush=True)
def orillas(c,pr,rng,quick,d0,d,h,nf,na,nk):
    """Vegetacion de la laguna: juncos y matas de marisma cerca, manglar y palmas en las barras lejanas."""
    import extras as X
    P=pr['P']; q=.25 if quick else 1.; W_=lambda r,w,z=-.05:np.column_stack([(d0+r)[:,None]*F2+(10+w*(r*.056+6))[:,None]*R2,np.full(len(r),z)])
    def puntos(lo,hi,n,um,ex=.25):
        r=np.exp(rng.uniform(math.log(lo),math.log(hi),int(n))); w=rng.uniform(-1,1,int(n)); iu=np.searchsorted(d,r).clip(0,na-1); iv=((w+1)/2*(nk-1)).astype(int); k=h[iu,iv]>um+rng.uniform(0,ex,len(r)); return r[k],w[k],h[iu,iv][k]
    for lo,hi,n,hh,wd,nm,to in((90,520,90000*q,.70,.011,'a',.62),(520,1700,90000*q,1.0,.030,'b',.58)): r,w,_=puntos(lo,hi,n,.02,.20); X.meadow(c,None,rng,W_(r,w)[:,:2],hh,wd,11,'pasto_lag_'+nm,to)
    M_=(P.get('roo',[])+P.get('s4',[]))[:4]
    r,w,_=puntos(95,2600,60000*q,.04,.18); t=rng.integers(0,6,len(r)); p=W_(r,w)
    for i in range(6): j=t==i; j.any() and esparce(c,f'lagj{i}',P['junco'][i],p[j],rng.uniform(.5,1.25,j.sum()),rng,1.2)
    r,w,_=puntos(95,1500,5200*q,.10); t=rng.integers(0,len(M_),len(r)); p=W_(r,w)
    for i in range(len(M_)): j=t==i; j.any() and esparce(c,f'lagm{i}',M_[i],p[j],rng.uniform(.5,1.25,j.sum()),rng,1.3)
    r,w,hh=puntos(420,3840,30000*q,.17,.2); k=rng.random(len(r))<np.clip((r-300)/1200,.10,1.); r,w=r[k],w[k]; p=W_(r,w); T=[P['isla'][0],P['sa'][0],P['sb'][0],P['sc'][0]]; t=rng.integers(0,4,len(r)); al=rng.choice([2.2,3.2,4.6,6.2],len(r),p=(.28,.36,.26,.10))*rng.uniform(.8,1.2,len(r))*(1+.25*(r>2500))
    for i in range(4): j=t==i; j.any() and esparce(c,f'lagv{i}',T[i],p[j],al[j]*(1.2 if i else 1.),rng,1.2)
    for x in p[(r>1500)][::45]: FL.planta(c,pr['palma'][rng.integers(4)],tuple(x),rng.uniform(.95,1.45),rng.uniform(0,TAU))
    print('orillas',len(r),flush=True)
def luz(R,az=74.,el=9.5,e=12.,k=.80,col=(1,.69,.42),haz=26000.,hc=None):
    """Ilumina con el cielo fotografiado, girado para que su sol caiga az grados a la derecha de la vista; la bruma toma el color de su horizonte."""
    import stills,cielo_foto as CF
    a=math.atan2(F2[1],F2[0])-math.radians(az); E_=math.radians(el); R.sun((math.cos(E_)*math.cos(a),math.cos(E_)*math.sin(a),math.sin(E_)),e,.012,col); w=bpy.data.worlds.new('cielo_foto'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=Nodes(w.node_tree); mp=n.new('ShaderNodeMapping',{'Vector':n.new('ShaderNodeTexCoord').outputs['Generated']}); mp.inputs['Rotation'].default_value=(0,0,math.radians(-CF.SOL)-a); t=n.new('ShaderNodeTexEnvironment',{0:mp.outputs[0]}); t.image=bpy.data.images.load(CF.D+'luz.hdr'); t.image.colorspace_settings.name='Linear Rec.709'; n.new('ShaderNodeOutputWorld',{0:n.new('ShaderNodeBackground',{0:t.outputs[0],1:k})}); hc=CF.horizonte(az)*.62 if hc is None else hc; print('bruma',hc,flush=True); stills.haze(haz,tuple(float(v) for v in hc))
