"""Extras v2: camionetas angulares de acero, hangar blanco, satelites planos articulados, dispensador, cilindros moviles, laguna y pasto."""
import sys; sys.path.insert(0,'scripts')
from util import *
import vehicle, sitio
from sitio import ZP

# ------------------------------------------------------------ materiales
def mats():
    M={}
    m,n,out=material('acero_camioneta'); p=n.obj(); a=n.noise(p,.7,4,.6); s=n.noise(n.vm('MULTIPLY',p,(2,2,90)),3,3,.6); d=n.noise(p,5,5,.65)
    c=n.mix(a,(.50,.50,.505),(.62,.615,.61)); c=n.mix(n.ss(n.m('ADD',d,n.m('MULTIPLY',n.ss(n.sep(p)[2],1.0,.3),.18)),.60,.85),c,(.34,.31,.27))
    principled(n,out,Base_Color=c,Metallic=1.,Roughness=n.m('ADD',.30,n.m('MULTIPLY',n.m('SUBTRACT',s,.5),.22)),Normal=n.bump(a,.004)); M['steel']=m
    M['negro']=simple('camioneta_negra',(.018,.018,.02),.42,.2,0,4,.1); M['vid']=simple('camioneta_vidrio',(.012,.015,.018),.05,0,0,3,.05)
    M['plast']=simple('camioneta_plastico',(.02,.02,.021),.7,0,.002,6,.15)
    for k,c,e in(('luz_d',(1,.97,.92),30.),('luz_t',(1,.04,.02),10.)):
        m,n,out=material('lampara_'+k); v=n.attr('luz','OBJECT'); n.set(out.inputs[0],n.new('ShaderNodeEmission',{0:(*c,1),1:n.m('MULTIPLY_ADD',v,e,.25)})); M[k]=m
    return M

def truck(name,c,parent,M,loc,az,wrap=False,lights=0.):
    """Camioneta angular (5.68 x 2.03 x 1.79 m). Frente hacia +X."""
    o=empty(name,c,parent,loc); o.rotation_euler=(0,0,az)
    S,K,G,W,Ld,Lt,Rm=(Batch() for _ in range(7))
    N=lambda y:(2.80,y*.90,.99); A=lambda y:(2.84,y*.86,.62); T=lambda y:(-2.72,y*.98,1.24); LR=lambda y:(-2.78,y*.93,.66); BF=lambda y:(1.05,y*1.01,1.10); Pp=lambda y:(.28,y*.64,1.79); C=lambda y:(1.80,y*.86,1.165)
    def q(B,*v,f=False): v=list(v); B.add(v[::-1] if f else v,[list(range(len(v)))])
    for s in(1,-1):
        f=s<0
        q(S,A(s),(2.62,s*.95,.46),(-2.62,s*.95,.46),LR(s),T(s),BF(s),N(s),f=not f)     # costado
        q(S,N(s),BF(s),C(s),f=f); q(S,C(s),BF(s),T(s),Pp(s),f=f)                       # hombro y vela
        # ventanas laterales: una por cara (delante y detras del pilar)
        L=lambda a,b,t:np.array(a)*(1-t)+np.array(b)*t
        def win(vs,k,e=.012):
            vs=[np.array(v,float) for v in vs]; c_=np.mean(vs,0); n_=np.cross(vs[1]-vs[0],vs[2]-vs[0]); n_=n_/np.linalg.norm(n_); n_=n_*np.sign(n_[1])*s; q(G,*[c_+(v-c_)*k+n_*e for v in vs],f=f)
        win([L(C(s),BF(s),.18),L(BF(s),Pp(s),.05),L(Pp(s),BF(s),.04),L(Pp(s),C(s),.06)],.90); win([L(BF(s),Pp(s),.05),L(BF(s),T(s),.40),L(Pp(s),T(s),.33),L(Pp(s),BF(s),.05)],.90)
        for x in(1.83,-1.80):       # arcos trapezoidales, llantas
            q(K,*[(x+a,s*(1.005 if z>.6 else .975),z) for a,z in((-.66,.44),(.66,.44),(.60,.72),(.34,1.0),(-.34,1.0),(-.60,.72))],f=not f)
            W.path([(x,s*.72,.44),(x,s*1.0,.44)],.44,28,caps=True); W.path([(x,s*.98,.44),(x,s*1.03,.44)],.40,28,caps=True)
            Rm.path([(x,s*1.03,.44),(x,s*1.045,.44)],.29,10,caps=True)
            for k in range(5): a=k/5*TAU; Rm.box((x+.15*math.cos(a),s*1.05,.44+.15*math.sin(a)),(.26,.02,.07),np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]))
        K.box((0,s*.94,.45),(2.3,.10,.10)); K.box((.98,s*1.10,1.20),(.16,.20,.13),bevel=.03)
        for x in(1.02,-.15,-1.12): K.box((x,s*.997,.83),(.012,.02,.62))
    q(S,N(1),C(1),C(-1),N(-1)); q(G,*[(a[0],a[1]*.97,a[2]+.012) for a in(C(1),Pp(1),Pp(-1),C(-1))]); q(S,*[(a[0],a[1],a[2]-.004) for a in(C(1),Pp(1),Pp(-1),C(-1))])
    q(K,*[(a[0],a[1]*.94,a[2]+.004) for a in(Pp(1),T(1),T(-1),Pp(-1))]); q(S,*[(a[0],a[1],a[2]) for a in(Pp(1),T(1),T(-1),Pp(-1))]); q(G,(.20,.60,1.792),(-.85,.66,1.60),(-.85,-.66,1.60),(.20,-.60,1.792))
    for x in np.linspace(-1.0,-2.62,16): z=1.79+(x-.28)/(T(1)[0]-.28)*(1.24-1.79); K.box((x,0,z+.012),(.03,1.62,.012))
    q(S,A(1),N(1),N(-1),A(-1),f=True); q(K,A(1),A(-1),(2.62,-.95,.40),(2.62,.95,.40)); K.box((2.70,0,.50),(.22,1.80,.24),bevel=.03)
    q(S,LR(1),T(1),T(-1),LR(-1)); K.box((-2.72,0,.53),(.20,1.84,.22),bevel=.03); K.box((0,0,.42),(5.0,1.6,.12))
    Ld.box((2.812,0,.965),(.03,1.74,.028)); [Ld.box((2.845,s*.72,.74),(.03,.24,.05)) for s in(1,-1)]; Lt.box((-2.745,0,1.20),(.03,1.86,.035))
    for nm,b,m in(('acero',S,M['negro'] if wrap else M['steel']),('osc',K,M['plast']),('vid',G,M['vid']),('llanta',W,sitio_mat('goma')),('aro',Rm,M['negro']),('luzd',Ld,M['luz_d']),('luzt',Lt,M['luz_t'])):
        x=b.out(f'{name}_{nm}',c,m,False,o); x['luz']=float(lights)
    return o
def sitio_mat(k): return bpy.data.materials[k]

# ------------------------------------------------------------ hangar (blanco, sin marcas)
def hangar(c,parent,loc,az,L=118.,D=52.,Hh=31.):
    """Cara larga hacia -Y local; esquina visible en (0,0)."""
    o=empty('HANGAR',c,parent,loc); o.rotation_euler=(0,0,az); W,K,G,P,Lm=(Batch() for _ in range(5))
    m,n,out=material('panel_hangar'); p=n.obj(); x,y,z=n.sep(p); u=n.m('ADD',x,y)
    str_=n.noise(n.vm('MULTIPLY',p,(1.6,1.6,.05)),1.,5,.62); big=n.noise(p,.09,5,.6); rib=n.m('SINE',n.m('MULTIPLY',u,TAU/.30))
    col=n.mix(n.ss(str_,.46,.78),(.70,.71,.71),(.52,.525,.52)); col=n.mix(n.m('MULTIPLY',n.ss(n.m('ADD',z,n.m('MULTIPLY',big,5)),4.2,1.6),.4),col,(.40,.37,.31)); col=n.mix(n.m('MULTIPLY',n.ss(big,.4,.7),.18),col,(.60,.62,.65))
    principled(n,out,Base_Color=col,Roughness=.46,Normal=n.bump(rib,.018)); pan=m
    W.box((L/2,D/2,Hh/2),(L,D,Hh)); ob=W.out('hangar_muros',c,pan,False,o)
    J=Batch()                                          # juntas verticales, cornisa, zocalo
    for xx in np.linspace(0,L,14): J.box((xx,-.02,Hh/2),(.10,.10,Hh))
    for yy in np.linspace(0,D,7): J.box((-.02,yy,Hh/2),(.10,.10,Hh))
    J.box((L/2,-.12,Hh+.1),(L+.5,.35,.75),bevel=.04); J.box((-.12,D/2,Hh+.1),(.35,D+.5,.75),bevel=.04); J.box((L/2,-.05,.35),(L,.16,.7)); J.box((-.05,D/2,.35),(.16,D,.7))
    J.out('hangar_juntas',c,sitio_mat('carro_blue') if False else sitio_mat('galvanizado'),False,o)
    # porton grande en la cara corta, puertas, anexo bajo, bajantes, luces
    for k in range(7): K.box((-.08,D/2-18+k*6,12.6),(.10,.22,25.2))
    P.box((-.06,D/2,12.6),(.10,37,25.2)); K.box((-.10,D/2,25.4),(.4,38.4,.5)); K.box((-.10,D/2-18.8,12.7),(.4,.5,25.6)); K.box((-.10,D/2+18.8,12.7),(.4,.5,25.6))
    P.box((30,-.05,5.2),(8.6,.12,10.4)); [K.box((30+s*4.45,-.08,5.2),(.3,.22,10.6)) for s in(-1,1)]; K.box((30,-.08,10.6),(9.2,.22,.35)); [K.box((30,-.12,z),(8.5,.05,.06)) for z in np.arange(1.3,10,1.3)]
    for xx in(17,58): P.box((xx,-.05,1.2),(1.3,.12,2.4)); K.box((xx,-.07,2.5),(1.6,.2,.12))
    A=Batch(); A.box((L*.79,-4.5,3.2),(L*.40,9,6.4)); A.out('hangar_anexo',c,pan,False,o)
    for xx in np.linspace(L*.60,L*.98,9): K.box((xx,-9.03,3.2),(.12,.1,6.4))
    K.box((L*.79,-9.1,6.5),(L*.405,.3,.5)); [P.box((xx,-9.04,2.2),(3.4,.1,4.2)) for xx in np.linspace(L*.625,L*.955,8)]
    for xx in np.linspace(9,L-9,6): K.path([(xx,-.2,.4),(xx,-.2,Hh-.4)],.10,10); K.box((xx+4,-.35,14.5),(.9,.6,.35),bevel=.05); Lm.box((xx+4,-.45,14.3),(.7,.4,.05))
    for xx in(6,14,27.5,33,40,46): G.path([(xx,-2.2,0),(xx,-2.2,1.15)],.13,14,caps=True)
    P.out('hangar_puertas',c,sitio_mat('pintura_blanca'),False,o); K.out('hangar_osc',c,sitio_mat('torre_oscuro'),False,o); G.out('hangar_bolardos',c,sitio_mat('carro_yellow'),True,o); Lm.out('hangar_luz',c,sitio_mat('lampara'),False,o)
    return o

# ------------------------------------------------------------ satelite plano
def sat_mats():
    M={}
    m,n,out=material('sat_celdas'); p=n.obj(); x,y,z=n.sep(p)
    g=lambda v,s,w:n.m('LESS_THAN',n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',v,s)),.5)),.5-w); ce=n.m('MULTIPLY',g(x,.158,.035),g(y,.082,.05)); r=n.white(n.xyz(n.m('FLOOR',n.m('DIVIDE',x,.158)),n.m('FLOOR',n.m('DIVIDE',y,.082)),0))
    principled(n,out,Base_Color=n.mix(ce,(.35,.35,.36),n.mix(r,(.012,.016,.045),(.022,.030,.085))),Roughness=.16,Metallic=.3,Coat_Weight=.6,Coat_Roughness=.05); M['cel']=m
    m,n,out=material('sat_antena'); p=n.obj(); x,y,z=n.sep(p); ce=n.m('MULTIPLY',g_(n,x,.55,.012),g_(n,y,.55,.012)); f=n.noise(p,3,4,.6); principled(n,out,Base_Color=n.mix(ce,(.05,.05,.055),n.mix(f,(.50,.50,.49),(.62,.62,.60))),Roughness=.42,Normal=n.bump(ce,.004)); M['ant']=m
    M['alu']=simple('sat_aluminio',(.66,.66,.67),.46,.75,.002,6,.10)
    m,n,out=material('sat_mli'); p=n.obj(); h=n.noise(p,14,5,.65,1.5); principled(n,out,Base_Color=n.mix(h,(.62,.42,.16),(.85,.66,.32)),Metallic=1.,Roughness=.22,Normal=n.bump(h,.02)); M['mli']=m
    M['osc']=simple('sat_oscuro',(.03,.03,.033),.45,.3,.001,9,.15); m,n,out=material('sat_lente'); principled(n,out,Base_Color=(.02,.03,.06),Roughness=.03,Coat_Weight=1.); M['len']=m
    return M
def g_(n,v,s,w): return n.m('LESS_THAN',n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',v,s)),.5)),.5-w)
SX,SY,ST,PX=3.0,5.4,.20,1.62
def sat_protos(c):
    """Cuerpo y panel solar (2 hojas). Sale por -X; antenas hacia -Z."""
    M=sat_mats(); hx,hy=SX/2,SY/2; B,A,Ml,O_,Le,Al=(Batch() for _ in range(6))
    for s in(-1,1): Al.box((0,s*(hy-.05),0),(SX,.10,ST),bevel=.012); Al.box((s*(hx-.05),0,0),(.10,SY-.2,ST),bevel=.012)
    for y in(-1.35,0,1.35): Al.box((0,y,.02),(SX-.2,.06,ST*.7))
    Al.box((0,0,.02),(SX-.2,SY-.2,.02))
    for ix in(-1,1):
        for y in(-1.95,-.65,.65,1.95): A.box((ix*.70,y,-.085),(1.30,1.22,.05),bevel=.012)
    for x,y,sx,sy,h,b in((-1.0,2.1,.55,.7,.10,Ml),(-.95,1.0,.6,.8,.12,O_),(-1.05,-.2,.42,.9,.09,Al),(-1.0,-1.3,.6,.7,.13,Ml),(-1.05,-2.2,.45,.5,.10,O_)): b.box((x,y,.09),(sx,sy,h),bevel=.02)
    for y in(-2.35,2.35): O_.path([(1.2,y,.08),(1.2,y,.17)],.15,24,caps=True); O_.box((1.2,y,.21),(.17,.20,.14),bevel=.02); Le.path([(1.27,y,.21),(1.30,y,.21)],.065,20,caps=True)
    O_.path([(-1.5,0,-.02),(-1.56,0,-.02)],.10,24,caps=True); Al.path([(-1.56,.0,-.02),(-1.60,0,-.02)],.12,24)          # propulsor
    for y in np.linspace(-2.2,2.2,7): O_.path([(-1.3+.05*math.sin(y*9),y,.10),(-1.3,y+.5,.10)],.012,6)
    body=empty('SAT0',c); P={}
    for k,b,m,sm in(('alu',Al,'alu',0),('ant',A,'ant',0),('mli',Ml,'mli',0),('osc',O_,'osc',0),('len',Le,'len',1)): b.out('sat_'+k,c,M[m],bool(sm),body)
    pans=[]
    for k in range(2):
        b,f=Batch(),Batch(); b.box((PX/2,0,0),(PX,SY-.25,.022)); 
        for y in(-(SY-.22)/2,(SY-.22)/2,0): f.box((PX/2,y,0),(PX+.05,.045,.045))
        for x in(.02,PX-.02): f.box((x,0,0),(.045,SY-.22,.045))
        pans.append((b.out(f'sat_pan{k}',c,M['cel'],False,None),f.out(f'sat_marco{k}',c,M['alu'],False,None)))
    return body,pans
def clone_sat(i,c,body,pans):
    r=empty(f'SATI_{i}',c)
    for o in body.children: q=bpy.data.objects.new(o.name+f'_{i}',o.data); c.objects.link(q); q.parent=r
    h0=empty(f'SATH0_{i}',c,r,(SX/2-.02,0,.155)); h1=empty(f'SATH1_{i}',c,h0,(PX+.02,0,.0))
    for k,h in((0,h0),(1,h1)):
        for o in pans[k]: q=bpy.data.objects.new(o.name+f'_{i}',o.data); c.objects.link(q); q.parent=h
    return r
def pose_sat(i,mat,u):
    """u: despliegue del panel 0..1 (hoja 1 gira sobre el borde del cuerpo; hoja 2 sobre la 1)."""
    O=bpy.data.objects; O[f'SATI_{i}'].matrix_world=mat
    a=min(1,u*1.6); b=max(0,min(1,(u-.35)/.65)); s=lambda x:x*x*(3-2*x)
    O[f'SATH0_{i}'].rotation_euler=(0,math.pi*(1-s(a)),0); O[f'SATH1_{i}'].rotation_euler=(0,-math.pi*(1-s(b)),0); O[f'SATH1_{i}'].location.z=.035*(1-s(b))

# ------------------------------------------------------------ dispensador en la nave
ZD,HW,HH=34.6,2.98,.40
def dispenser(ship,c):
    """Abre la ranura real en el casco, agrega bahia interior, rieles, rodillos, lamparas y compuerta que sube por el exterior."""
    import bmesh
    R=vehicle.R; h=bpy.data.objects['ship_casco']; me=h.data; bm=bmesh.new(); bm.from_mesh(me)
    kill=[f for f in bm.faces if (lambda q:q.x<0 and abs(q.y)<HW and abs(q.z-ZD)<HH)(f.calc_center_median())]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(me); bm.free(); print('ranura caras',len(kill))
    d=bpy.data.objects['ship_detalles_n'].data; bm=bmesh.new(); bm.from_mesh(d)                      # parche negro anterior
    kill=[f for f in bm.faces if (lambda q:q.x<-R*.7 and abs(q.y)<HW+.05 and abs(q.z-ZD)<HH+.05)(f.calc_center_median()) and f.calc_area()>.1]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(d); bm.free(); print('parche',len(kill))
    m=sitio_mat; B,D,G,L,Ro=(Batch() for _ in range(5)); x0=-math.sqrt(R*R-HW*HW)+.02
    B.box((x0/2-.2,HW+.06,ZD),(abs(x0)-.3,.08,2*HH+.3)); B.box((x0/2-.2,-HW-.06,ZD),(abs(x0)-.3,.08,2*HH+.3))
    D.box((x0/2-.2,0,ZD+HH+.05),(abs(x0)-.3,2*HW,.05)); D.box((x0/2-.2,0,ZD-HH-.05),(abs(x0)-.3,2*HW,.05)); D.box((-.2,0,ZD),(.1,2*HW,1))
    for s in(-1,1):
        G.box((x0/2-.6,s*(HW-.10),ZD-.17),(abs(x0)+.2,.10,.07),bevel=.01); G.box((x0/2-.6,s*(HW-.10),ZD+.24),(abs(x0)+.2,.10,.07),bevel=.01)
        for x in np.linspace(x0-.25,-1.2,9): Ro.path([(x,s*(HW-.22),ZD-.12),(x,s*(HW-.06),ZD-.12)],.055,14,caps=True)
        L.box((x0+.5,s*(HW-.02),ZD+HH-.08),(.5,.03,.05))
        P=lambda y,z,e=0:np.array([-math.sqrt(R*R-y*y)-e,y,z])
        G.path([P(s*(HW+.12),z,.05) for z in np.linspace(ZD-HH-.1,ZD+3*HH+.35,8)],.045,10)            # guias de la compuerta
    for y in np.linspace(-HW,HW,40): B.box(P(y,ZD+HH+.02,-.10),(.22,.16,.05)); B.box(P(y,ZD-HH-.02,-.10),(.22,.16,.05))
    B.out('bahia_est',c,m('galvanizado'),False,ship); D.out('bahia_osc',c,m('negro_mecanico'),False,ship); G.out('bahia_riel',c,m('riel_apoyo'),False,ship); Ro.out('bahia_rod',c,m('tuberia_inox'),True,ship); L.out('bahia_luz',c,m('lampara'),False,ship)
    dr=empty('COMPUERTA',c,ship); C_,F=Batch(),Batch(); ys=np.linspace(-HW-.05,HW+.05,40); V=np.concatenate([[P(y,ZD-HH-.02,.05) for y in ys],[P(y,ZD+HH+.02,.05) for y in ys],[P(y,ZD-HH-.02,.02) for y in ys],[P(y,ZD+HH+.02,.02) for y in ys]]); k=40
    C_.add(V,[[i,i+1,i+k+1,i+k] for i in range(k-1)]+[[i+2*k+1,i+2*k,i+3*k,i+3*k+1] for i in range(k-1)]+[[i+1,i,i+2*k,i+2*k+1] for i in range(k-1)]+[[i+k,i+k+1,i+3*k+1,i+3*k] for i in range(k-1)])
    for y in np.linspace(-HW+.3,HW-.3,8): F.box(P(y,ZD,.07),(.05,.08,2*HH-.1),bevel=.01)
    for z in(-HH+.08,HH-.08): F.path([P(y,ZD+z,.07) for y in ys],.03,8)
    C_.out('compuerta_piel',c,m('acero_piezas'),True,dr); F.out('compuerta_ner',c,m('galvanizado'),False,dr); return dr

# ------------------------------------------------------------ cilindros hidraulicos que siguen a los brazos
def cylinders(c):
    o=bpy.data.objects['carro_cil']; o.hide_render=True; o.name='carro_cil_viejo'; m=sitio_mat
    for s,nm in((1,'I'),(-1,'D')):
        for k,(r,mt) in enumerate(((.24,'torre_pintura'),(.13,'tuberia_inox'))):
            b=Batch(); b.path([(0,0,0),(1,0,0)],r,20,caps=True)
            if k==0: b.path([(.90,0,0),(1,0,0)],r*1.22,20,caps=True); b.path([(0,0,0),(.06,0,0)],r*1.15,20,caps=True)
            b.out(f'CIL_{nm}_{k}',c,m(mt),True,bpy.data.objects['CARRO'])
def pose_cyl():
    O=bpy.data.objects; bpy.context.view_layer.update(); car=O['CARRO']; xf=sitio.TX+sitio.TW/2+1.
    for s,nm in((1,'I'),(-1,'D')):
        a=Vector((xf+1.0,s*1.2,-2.2)); arm=O['ARM_'+nm]; b=car.matrix_world.inverted()@(arm.matrix_world@Vector((4.6,s*-.25,-2.2))); d=b-a; Ln=d.length; q=d.to_track_quat('X','Z').to_matrix().to_4x4()
        O[f'CIL_{nm}_0'].matrix_local=Matrix.Translation(a)@q@Matrix.Diagonal((3.4,1,1,1)); O[f'CIL_{nm}_1'].matrix_local=Matrix.Translation(a+d.normalized()*(3.2))@q@Matrix.Diagonal((max(.1,Ln-3.2),1,1,1))
def pose_arms(z,deg): sitio.pose_arms(z,deg); pose_cyl()

# ------------------------------------------------------------ terreno mas verde, losetas menos moteadas
def regrade():
    t=bpy.data.materials['terreno'].node_tree
    for nd in t.nodes:
        if nd.type=='MIX' and nd.data_type=='RGBA':
            a=tuple(round(v,3) for v in nd.inputs[6].default_value[:3])
            if a==(.06,.066,.026): nd.inputs[6].default_value=(.040,.062,.018,1); nd.inputs[7].default_value=(.105,.128,.040,1)
    for nd in bpy.data.materials['pasto'].node_tree.nodes if 'pasto' in bpy.data.materials else []:
        if nd.type=='VALTORGB':
            for e,c in zip(nd.color_ramp.elements,((.035,.058,.014),(.075,.112,.028),(.145,.165,.055),(.26,.23,.11))): e.color=(*c,1)
    t=bpy.data.materials['losetas'].node_tree
    for nd in t.nodes:
        if nd.type=='MATH' and nd.operation=='MULTIPLY' and abs(nd.inputs[1].default_value-.008)<1e-6: nd.inputs[1].default_value=.0022
        if nd.type=='MATH' and nd.operation=='MULTIPLY' and abs(nd.inputs[1].default_value-.75)<1e-6 and nd.inputs[0].links: nd.inputs[1].default_value=.34
def seaweed(): pass
def meadow(c,parent,rng,P,h,wd,k=12,name='pradera',tone=.35):
    """Pasto denso: P (m,2) puntos base; cada mata k hojas de 2 tramos."""
    m=len(P); a=rng.random((m,k))*TAU; H=h*rng.uniform(.5,1.3,(m,k))*rng.uniform(.65,1.25,(m,1)); le=rng.uniform(.10,.55,(m,k))*H; b0=P[:,None]+rng.normal(0,.07+wd*2,(m,k,2)); d=np.stack([np.cos(a),np.sin(a)],-1); s=np.stack([-np.sin(a),np.cos(a)],-1)*wd
    z=lambda f:np.broadcast_to(np.float32(f),(m,k))[...,None]; mid=b0+d*(le*.35)[...,None]; tip=b0+d*le[...,None]+np.array([.12,.03])*H[...,None]
    V=np.stack([np.concatenate([b0-s,z(-.05)],-1),np.concatenate([b0+s,z(-.05)],-1),np.concatenate([mid+s*.75,(H*.6)[...,None]],-1),np.concatenate([mid-s*.75,(H*.6)[...,None]],-1),np.concatenate([tip,H[...,None]],-1)],2).reshape(-1,3); base=np.arange(m*k)[:,None]*5
    t=np.repeat(np.clip(rng.normal(tone,.18,(m,1))+rng.normal(0,.12,(m,k)),0,1).ravel(),5); return mesh(name,V,[base+[0,1,2,3],base+[3,2,4]],c,bpy.data.materials['pasto'],False,parent,{'tono':t})
