"""Parte 2: render de elementos -> cache/p2/. Uso: p2_r3d.py trabajo [paso] [resto] [--quick=.4]"""
import sys,os; sys.path.insert(0,'scripts'); import r3d as R; from r3d import *; import p2_plan as Q, hls, astro, luna, pbr, base_luna; from p2_plan import *; from util import *
R.OUT=OUT=os.path.abspath(os.environ.get('SALIDA') or ('cache/p2q' if R.QUICK else 'cache/p2'))+'/'; os.makedirs(OUT,exist_ok=True); qk=R.QUICK>0
_cam=R.cam
def cam(C):
    _cam(C); d=s.camera.data; d.shift_x=(C.W/2-C.cx)/C.W; d.shift_y=(C.cy-C.H/2)/C.W
    if getattr(C,'dof',None): d.dof.use_dof=True; d.dof.focus_distance=C.dof[0]; d.dof.aperture_fstop=d.lens/1000/C.dof[1]; d.dof.aperture_blades=9; d.dof.aperture_rotation=.35
    return C
R.cam=cam
def limpia():
    """Quita el cohete de la escena (los materiales y prototipos quedan)."""
    for o in list(O):
        if o.type in('MESH','EMPTY') and 'prototipos' not in [q.name for q in o.users_collection]: bpy.data.objects.remove(o)
K=lambda n:[o for o in O[n].children_recursive if o.type=='MESH']
def noche(): black((0,0,0)); R.sun(Q.SUN_L,5.2,.0093,(1,.985,.96))
def profundidad(nm,C,pts=None,pad=14):
    """Distancia a lo largo del eje de vista, sin antialias."""
    f=OUT+nm+'.exr'
    if os.path.exists(f) and not R.FORCE: return
    m,n,out=material('prof'); n.set(out.inputs[0],n.new('ShaderNodeEmission',{0:n.new('ShaderNodeCameraData').outputs['View Z Depth'],1:1.})); vl=bpy.context.view_layer; vl.material_override=m; C2=C.scaled(R.QUICK) if qk else C; R.cam(C2); setup(s,C2.W,C2.H,1); s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.max_bounces=0; s.render.use_border=False; s.render.film_transparent=True; s.render.filter_size=.01; pts is not None and R.borde(C2,pts,pad); i=s.render.image_settings; i.file_format='OPEN_EXR'; i.color_depth='32'; s.render.filepath=f; bpy.ops.render.render(write_still=True); vl.material_override=None; i.color_depth='16'; s.render.filter_size=1.3; print('EL',nm,flush=True)
def j_vastro():
    j_vista(True)
def j_vorb():
    """Prueba: tanquera de acero acoplada a la nave lunar blanca."""
    s2,m2=dos_naves(); R.space(down=tuple(Q.DN_S),k=1.0,hz=.24); entorno_foto(); R.sun(Q.SUN_S,5.2)
    for nm,C,t in(('vo6',Q.cam_s6(18.4),18.4),('vo7',Q.cam_s7(20.9),20.96),('vo8',Q.cam_s8(25.),25.)): pon2(s2,t); R.show(K('HLS')+K('SHIP2')); R.rnd(nm,C,14,True,thr=.05)
def j_vista(solo=False):
    """Prueba de modelos: nave lunar y astronauta en un fondo neutro."""
    limpia(); hls.build(M,c,jaula=12.); A=astro.mats()
    for i,(k,ph) in enumerate((('mira',0),('paso',.05),('senal',(1.,.3)))): o=astro.build(f'as{i}',c,A,k,ph,rojo=i==2); o.location=(100+i*1.3,0,0); o.rotation_euler[2]=(math.pi,math.pi*.62,0)[i]
    black((.012,.013,.016)); R.sun(nrm([-.8,-.5,.5]),5.); g=Batch(); g.box((0,0,-.05),(600,600,.1)); g.out('piso',c,simple('piso',(.14,.14,.135),.9)); R.show([o for o in O if o.type=='MESH'])
    pbr_luna(); R.rnd("v_astro",Cam((101.3,-7,1.3),(101.3,0,1.02),60,1400,1000),40,False)
    if solo: return
    R.rnd('v_hls',Cam((-20,-95,20),(0,0,27),50,1000,1700),32,False); R.rnd('v_hls2',Cam((-8,-26,26),(0,0,29),30,1000,1000),32,False)
def pbr_luna():
    """Capas escaneadas sobre suelo, rocas, nave lunar y trajes."""
    A=pbr.aplicar; A('regolito','regolito',.5,.55,.0,.0035,'pos',1.3,16.); A('regolito','macro',3.1,.45,.0,.012,'pos',7.3,70.); A('roca','roca',1.1,.75,.0,.035,'pos',.31)
    A('blanco_hls','chapa',4.6,.30,.5,.004); A('blanco_hls','manchas',2.3,.5,.9,.0008); [(A(m_,'manchas',.9,.5,.7,.0005),A(m_,'chapa',1.9,.35,.5,.001)) for m_ in('eq_blanco','eq_gris','eq_azul','eq_metal')]; A('solar_hls','manchas',1.7,.3,.6,.0003); [A(m_,'tela',.16,.45,.3,.0009,'rest') for m_ in('traje','traje_guante','traje_refuerzo','traje_rojo')]; A('traje_duro','manchas',.55,.6,.8,.0006); A('traje_duro','tela',.22,.4,.3,.0009); A('mli','manchas',.8,.5,.6,.004)
def luna_set(C,az,jaula=None,hw=.70,claro=(),nr=8000,el=-math.pi/2,r0=1.1,equipo=True):
    """Suelo, rocas y nave lunar para la camara C (az: rumbo de la vista)."""
    limpia(); noche(); equipo and luna.rodadas([(30,-9),(24,-14),(15,-15.5),(9.6,-20.5)]); z0=float(np.mean(luna.altura(7.45*np.cos(np.arange(6)*math.pi/3),7.45*np.sin(np.arange(6)*math.pi/3)))); sm=luna.suelo_mat(); luna.malla(c,C,sm,az,hw,*((750,2.) if qk else (1900,.75)),r0=r0); luna.rocas(c,luna.roca_mat(),C.c[0],C.c[1],1800 if qk else nr,claro=claro); h=hls.build(M,c,el,jaula); h.location.z+=z0; equipo and base_luna.montar(c); pbr_luna(); return h
def ast(nm,A,kind,x,y,rum,ph=0.,rojo=False):
    """rum: rumbo (0 = +Y)."""
    o=astro.build(nm,c,A,kind,ph,rojo=rojo); o.location=(x,y,float(luna.altura(np.array([x]),np.array([y]))[0])); o.rotation_euler[2]=rum; return o
TODO=lambda:[o for o in O if o.type=='MESH' and 'prototipos' not in [q.name for q in o.users_collection]]
def parche(nm,C,pts,spp=24):
    """Recorte opaco con astronauta y su sombra."""
    R.rnd(nm,C,spp,False,pts,pad=14,bounces=3)
def cerca(x,y,rx=1.,sh=9.):
    z=float(luna.altura(np.array([x]),np.array([y]))[0]); return np.array([(x+a,y+b,z+d) for a in(-rx,rx) for b in(-.8,.8) for d in(-.15,2.15)]+[(x+sh,y+sh*.33,z),(x+sh,y-.2,z)])
def j_vsuelo():
    """Recorte a resolucion final del suelo cercano de S11, con astronautas."""
    C=Q.cam_l2(1.15); luna.huellas([(-9.3,-43),(-7.3,-38.6),(-5.9,-36.9)],.6,1); luna_set(C,math.atan2(41.5,9.1),9.5,claro=((-7.5,-41.5,1.6),(-5.75,-36.7,.7),(-3.,-31,.6))); A=astro.mats(); ast('A1',A,'senal',-5.75,-36.7,2.45,(1.,.2),rojo=True); pbr_luna(); R.show(TODO()); q=Q.G3; pt=np.array([(-7.2+a,-38.9+b_,-.3) for a in(-.9,1.6) for b_ in(-.4,1.2)]+[(-5.75,-36.7,2.2),(-5.,-36.7,2.2)]); R.rnd('vs',C,20,False,pt,bounces=3)
def j_vsitio():
    """Compara emplazamientos: misma nave, camaras de S2 y S11."""
    C=Q.cam_l1(1.15); luna_set(C,math.pi/2,24.9); R.show(TODO()); R.rnd('v1',C,24,False,bounces=3); C=Q.cam_l2(1.15); luna_set(C,math.atan2(41.5,9.1),9.5); R.show(TODO()); R.rnd('v2',C,24,False,bounces=3)
def j_luna1():
    C=Q.cam_l1(1.15); luna.huellas([(.5,-64.5),(-.1,-61.4),(-.95,-57.4)],.62,1); luna.huellas([(2.6,-64),(2.2,-55),(1.9,-47.)],.66,2); luna.huellas([(-2.2,-44),(-.6,-30),(.2,-8)],.64,3)
    luna_set(C,math.pi/2,24.9,claro=((-.95,-57.4,.7),(0,-62.,1.2),(-.3,-60,.5),(1.9,-46,.5))); A=astro.mats(); ast('A1',A,'mira',-.95,-57.3,.05); a1=K('A1_raiz'); base=[o for o in TODO() if o not in a1]; R.show(base,(),a1); R.rnd('l1',C,44,False,bounces=4); R.show(base); profundidad('l1_z',C); R.show(a1,(),base); R.rnd('l1_a',C,40,True,np.array([(-.95+a,-57.3+b_,z) for a in(-.6,.6) for b_ in(-.5,.5) for z in(-.6,2.4)]),bounces=4); R.show(base,(),a1)
    for f in range(0,76,38 if qk else 2):
        d,ph=Q.paso(f/30,0,.95); o=ast('W',A,'paso',1.9-.10*d,-47.+d,.10,ph); R.show([q for q in TODO() if q not in a1],(),a1); parche(f'l1w_{f:04d}',C,cerca(1.9-.1*d,-47+d)); [bpy.data.objects.remove(q) for q in list(o.children_recursive)+[o]]
def j_luna0():
    C=Q.cam_l0(1.1); luna_set(C,math.pi/2-.19,24.9,hw=.30,r0=28.,equipo=False); h=O['HLS']; R.show([o for o in TODO() if o.name.startswith('luna')]); R.rnd('l0',C,40,False,bounces=3); profundidad('l0_z',C); z0=h.location.z
    sl=[o for o in TODO() if o.name.startswith('luna')]
    for u in(0.,8.,25.,60.): h.location.z=z0+u; bpy.context.view_layer.update(); R.show(K('HLS'),(),sl); pt=np.array([(x,y,z) for x in(-8,8) for y in(-8,8) for z in(z0+u-3.2,z0+u+52.5)]); C2=Q.cam_l0(1.1) if u<30 else Cam(Q.CL0,(-2,0,23.+45),86,round(W*1.1),round(H*1.1)); R.rnd(f'l0h_{int(u):02d}',C2,36,True,pt)
def j_luna2():
    C=Q.cam_l2(1.15); luna.huellas([(-9.3,-43),(-7.3,-38.6),(-5.9,-36.9)],.6,1); luna.huellas([(-10,-34),(-2,-27),(.5,-9.5)],.62,2); luna.huellas([(-4.,-40),(-1.2,-33),(0,-22),(.3,-9)],.66,3); luna.huellas([(-5.2,-36.4),(-3,-31),(-.3,-10)],.62,4)
    luna_set(C,math.atan2(41.5,9.1),9.5,claro=((-7.5,-41.5,1.6),(-5.75,-36.7,.7),(-3.,-31,.6))); A=astro.mats(); base=TODO()
    if R.OFF==0: R.show(base); R.rnd('l2',C,48,False,bounces=4); profundidad('l2_z',C)
    for i,f in enumerate(range(1080,1308,113 if qk else 2)):
        if i%R.STEP!=R.OFF or os.path.exists(OUT+f'l2w_{f:04d}.exr'): continue
        x,y,ph=Q.camina2(f/30); os_=[ast('W',A,'paso',x,y,-.17,ph),ast('A1',A,'senal',-5.75,-36.7,2.45,Q.saludo(f/30),rojo=True)]; R.show(TODO()); pt=np.concatenate([cerca(-5.75,-36.7,1.1,14.),cerca(x,y),cerca(-3.4,-32.5)]); pt[:8,2]+=(pt[:8,2]>pt[:8,2].mean())*.45; parche(f'l2w_{f:04d}',C,pt,26); profundidad(f'l2wz_{f:04d}',C,pt); [bpy.data.objects.remove(q) for o in os_ for q in list(o.children_recursive)+[o]]
def j_luna3():
    os.environ['SITIO']='2'; luna._DEM=None; luna.GIRO=-12.; luna.SUAVE=1.7; luna.FINO=(3600.,5700.,5.); C=Q.cam_l3(1.1)   # ladera real que cae hacia donde asoma la Tierra, toda dentro del mapa
    luna_set(C,math.atan2(560,70),14.,hw=.16,r0=60.); A=astro.mats(); ast('A1',A,'mira',-14.5,-22,-.5); ast('A2',A,'pie',-18.5,-20,-1.1); R.show(TODO()); R.rnd('l3',C,48,True,bounces=4); profundidad('l3_z',C)
def dos_naves():
    """Nave lunar blanca (receptora, en el origen) y Starship tanquera de acero y losetas."""
    import acople as AC; AC.mats(M); [bpy.data.objects.remove(o) for o in list(O['BOOSTER'].children_recursive)+[O['BOOSTER']]]; sh.matrix_world=Matrix(); vehicle.set_wear(sh,soot=.03); s2=AC.copia(sh,c); [bpy.data.objects.remove(o) for o in list(sh.children_recursive)+[sh]]
    h=hls.build(M,c,-math.pi/2+.35,17.,True); AC.equipo('AC1',M,c,h,False); m2=AC.equipo('AC2',M,c,s2,True); pbr_naves(); bpy.context.view_layer.update(); return s2,m2
def pbr_naves():
    """Chapa cepillada, manchas y roces escaneados sobre aceros, pintura, losetas y mecanismos."""
    A=pbr.aplicar; L=[m.name for m in bpy.data.materials]
    for m in L:
        if m.startswith('inox') or m in('acero','acero_tps','casco') or (m.startswith('acero') and m not in('acero_rejilla',)): A(m,'manchas',3.1,.35,1.1,.0010); A(m,'cepillado',1.4,.45,.35,.0005)
    A('losetas','mate',.9,.50,.5,.0012); A('losetas','manchas',5.2,.6,.7,.0006); A('blanco_hls','chapa',4.6,.30,.5,.004); A('blanco_hls','manchas',2.3,.5,.9,.0008); A('solar_hls','manchas',1.7,.3,.6,.0003)
    for m,e in(('acople_caja',1.1),('acople_tapa',.8),('acople_cono',.6),('acople_negro',.7)): A(m,'chapa',e*2.2,.45,.6,.0016); A(m,'manchas',e,.45,.9,.0005)
    for m in('acople_mli','mli'): A(m,'manchas',.7,.5,.6,.006)
    for m in('raptor_cabezal','negro_mecanico','acero_oscuro','placa_motores','tobera_ext'): A(m,'mate',.5,.5,.6,.0012)
def pon2(s2,t): q=Q.nave2(t); s2.matrix_world=Matrix.Translation((q['x'],q['y'],q['z']+25))@Matrix.Rotation(math.radians(q['rx']),4,'X')@Matrix.Rotation(math.radians(q['ry']),4,'Y')@Matrix.Translation((0,0,-25))@Matrix.Rotation(math.pi,4,'Z'); bpy.context.view_layer.update()
def con_dof(C,p,ap):
    """Enfoca el punto p con un diafragma de ap metros."""
    C.dof=(float((np.asarray(p,float)-C.c)@C.f),ap); return C
def entorno_foto(k=1.05):
    """Reemplaza la Tierra generica de los reflejos por la foto real que se ve de fondo."""
    f=os.path.abspath('cache/tierra/entorno.hdr')
    if not os.path.exists(f) or os.environ.get('SIN_FOTO'): return
    n=Nodes(s.world.node_tree); q=[v for v in s.world.node_tree.nodes if v.type=='BACKGROUND'][0]; e=n.new('ShaderNodeTexEnvironment',{0:n.new('ShaderNodeTexCoord').outputs['Generated']}); e.image=bpy.data.images.load(f); e.image.colorspace_settings.name='Linear Rec.709'; s.world.node_tree.links.new(e.outputs[0],q.inputs[0]); q.inputs[1].default_value=k
def orb(nm,cam,a,b,st,sc,spp,thr=.02):
    s2,m2=dos_naves(); R.space(down=tuple(Q.DN_S),k=1.0,hz=.24); entorno_foto(); R.sun(Q.SUN_S,5.2); fs=list(range(round(a*30),round(b*30)+1,max(1,round((b-a)*30)//2) if qk else st))
    if os.environ.get('SOLO'): fs=[int(v) for v in os.environ['SOLO'].split(',')]
    for f in fs: t=f/30; pon2(s2,t); R.show(K('HLS')+K('SHIP2')); R.rnd(f'{nm}_{f:04d}',cam(t).scaled(sc),spp,True,thr=thr)
def j_s6(): os.environ['SIN_FOTO']='1'; orb('s6',Q.cam_s6,15.9,19.7,2,1.,34)
def j_s7(): orb('s7',lambda t:con_dof(Q.cam_s7(t),(-5.55,-.9,11.9),.085),19.3,22.3,2,1.,24,.03)
def j_s7a(): orb('s7',lambda t:con_dof(Q.cam_s7(t),(-5.55,-.9,11.9),.085),19.3,22.3,4,1.,24,.03)      # primero uno de cada 4; s7 rellena los intermedios
def j_s8(): orb('s8',Q.cam_s8,21.9,28.7,3,1.,32)
def pbr_sitio():
    """Capas escaneadas sobre la plataforma, la torre y el cohete."""
    A=pbr.aplicar; A('hormigon','piso',7.3,.75,.5,.010,'pos',23.,900.); A('asfalto','piso',5.1,.55,.4,.008,'pos',17.,900.); A('pintura_blanca','manchas',6.3,.55,.8,.002,'pos',19.); A('pintura_blanca','chapa',9.,.35,.4,.004,'pos')
    for m_ in('torre_pintura','galvanizado','torre_oscuro','acero_oxido','tuberia_inox'): A(m_,'manchas',2.7,.65,.8,.002,'pos',7.1)
    A('torre_pintura','chapa',4.1,.40,.4,.004,'pos')
    for m_ in('acero_booster','acero_ship','acero_piezas'): A(m_,'manchas',5.3,.45,.6,.001,'obj',13.)
def j_florida():
    import florida as FL,verde as V; V.preparar(c,qk); pr=FL.mata_protos(c); V.sembrar(c,pr['palma'],qk,palmas=False); V.luz(R); X.pose_arms(ZP+118,34); b.location.z=ZP; sh.location.z=ZP+72.3; vehicle.set_wear(b,frost=.24); vehicle.set_wear(sh,frost=.22); C=Q.cam_fl(-.02,1.14); T1=R.TOR()+R.CAR()+R.ARMS()+R.KB()+R.KS(); T2=[o for o in TODO() if o.name.startswith('antA_')]; T3=[o for o in TODO() if o.name.startswith('antB_')]; al=T1+T2+T3; rs=[o for o in TODO() if o not in al]; pbr_sitio(); R.show(rs,(),al); R.rnd('fl',C,40,True,bounces=4)
    bx=lambda u,v,r_,z:np.array([FL.W3(u+a,v+b_,zz) for a in(-r_,r_) for b_ in(-r_,r_) for zz in(-2,z)])
    for nm,V_,pt,sp in(('fl_t1',T1,bx(0,-3,32,166),40),('fl_t2',T2,bx(196,-84,40,113),28),('fl_t3',T3,bx(118,57,16,90),28)): R.show(V_,rs,[o for o in al if o not in V_]); R.rnd(nm,C,sp,True,pt,bounces=4)
def j_inicio():
    """Fondo de la toma de apertura: misma camara y mismo sol que la torre ya renderizada, con cielo fotografiado y marisma con plantas."""
    import verde as V,cielo_foto as CF; sitio.build([(0,-120,30,60,.6,.05)]); X.regrade(); X.cylinders(c); XM=X.mats(); V.texas(c,XM,qk); V.luz(R,az=113.5,el=11.,e=10.,k=.80,col=(1,.70,.44),haz=17000.,hc=CF.horizonte(100.)*.62); X.pose_arms(P.CZ,0); C=P.cam_t(); T=R.TOR(); no=T+R.CAR()+R.ARMS()+R.KB()+R.KS(); rs=[o for o in TODO() if o not in no]; pbr_sitio(); R.show(rs,(),T)
    px=lambda x,y:C.c+300*(C.f+C.r*((x-C.cx)/C.F)-C.u*((y-C.cy)/C.F)); R.rnd('ini',C,34,True,np.array([px(x,y) for x in(330,1870) for y in(1500,3330)]),bounces=4)
def j_laguna():
    import florida as FL; rg=np.random.default_rng(14); import verde as V; V.preparar(c,qk); pr=FL.mata_protos(c); pr['P']=V.protos(qk); V.sembrar(c,pr['palma'],qk,P=pr['P'],ancho=lambda u:205+0*u); FL.laguna(c,pr,rg,qk); V.luz(R,haz=24000.); X.pose_arms(ZP+118,34); b.location.z=ZP; sh.location.z=ZP+72.3; vehicle.set_wear(b,frost=.24); vehicle.set_wear(sh,frost=.2); C=Q.cam_lg(1.12); coh=R.KB()+R.KS(); T=R.TOR()+R.CAR()+R.ARMS(); rs=[o for o in TODO() if o not in coh]; pbr_sitio(); R.show(rs); R.rnd('lg',C,40,True,bounces=4); R.show(T); R.rnd('lg_tor',C,28,True,np.array([(x,y,z) for x in(-34,16) for y in(-20,20) for z in(-3,166)])); R.show(coh,(),T); R.rnd('lg_coh',C,32,True,R.box(b,9,-1,125)); es=lambda o:o.name.startswith(('barras','pasto_lag','sem_lag')) or bool(o.parent and o.parent.name.startswith('sem_lag')); fr=[o for o in rs if es(o)]; print('delante',len(fr),flush=True); R.show(fr); R.rnd('lg_fr',C,40,True,bounces=4)      # vegetacion por delante de la torre y del humo
    m,n,o=material('negro_e'); n.set(o.inputs[0],n.new('ShaderNodeEmission',{0:(0,0,0,1),1:1.})); w,n,o=material('blanco_e'); n.set(o.inputs[0],n.new('ShaderNodeEmission',{0:(1,1,1,1),1:1.}))
    for q in rs:
        for sl in q.material_slots: sl.material=w if q.name.startswith('agua_lag') else m
    black(); R.show(rs); R.rnd('lg_agua',C,12,False,bounces=0)
def j_luna9():
    limpia(); h=hls.build(M,c,-math.pi/2,40.); w=bpy.data.worlds.new('luna_abajo'); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=Nodes(w.node_tree); d=n.vm('DOT_PRODUCT',n.new('ShaderNodeTexCoord').outputs['Generated'],tuple(Q.DN_9)); n.new('ShaderNodeOutputWorld',{0:n.new('ShaderNodeBackground',{0:n.mix(n.ss(d,.02,.10),(.0004,.0004,.0006),(.155,.148,.138)),1:1.})}); R.sun(Q.SUN_9,5.2,.0093,(1,.985,.96)); R.show(K('HLS'))
    for f in range(837,958,60 if qk else 8): R.rnd(f'l9_{f:04d}',Q.hls9(f/30),24,True,np.array([(x,y,z) for x in(-9,9) for y in(-9,9) for z in(-4,54)]),bounces=4)
if __name__=='__main__':
    t0=time.time(); globals()['j_'+R.JOB](); print('FIN',R.JOB,round(time.time()-t0),flush=True)
