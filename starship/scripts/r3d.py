"""Render de elementos v2 en EXR lineal -> cache/e2/. Uso: r3d.py trabajo [paso] [resto]"""
import sys,os,json,time; sys.path.insert(0,'scripts'); os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from util import *; import vehicle, sitio, stills, extras as X, plan as P
from look import setup
from sitio import ZP
OUT=os.path.abspath('cache/e2')+'/'; os.makedirs(OUT,exist_ok=True); FORCE='--force' in sys.argv; args=[a for a in sys.argv[1:] if not a.startswith('--')]; JOB=args[0]; STEP=int(args[1]) if len(args)>1 else 1; OFF=int(args[2]) if len(args)>2 else 0
QUICK=next((float(a[8:]) for a in sys.argv if a.startswith('--quick=')),0)
s=reset(); b,sh,M=vehicle.build(); SITE=JOB in('torre','fuego','ocaso','gancho','hangar','brazos','general','motores','capb','caps'); O=bpy.data.objects; c=coll('extras'); rng=np.random.default_rng(4)
NEWB=JOB in('based','baseg','brazos','brazosg','general','fuego','ocaso','capb','caps')
if NEWB:
    import base; P.LUCES=1. if JOB=='ocaso' else 0.; sitio.build([(0,-120,30,60,.6,.05)]); X.regrade(); X.cylinders(c); XM=X.mats(); base.rehacer(c,XM,quick=QUICK>0,plantas=JOB in('based','baseg','fuego','ocaso'))
elif SITE: sitio.build([(0,-120,380,40000 if QUICK else 120000,.6,.05)] if JOB=='hangar' else None if JOB in('capb','caps','brazos','gancho','general','motores') else [(0,-420,330,30000 if QUICK else 60000,.55,.018),(0,-120,620,30000 if QUICK else 110000,.6,.05)]); X.regrade(); X.cylinders(c); XM=X.mats()
if JOB=='gancho': import base; base.oscurecer()
if not SITE and not NEWB:
    for nd in bpy.data.materials['losetas'].node_tree.nodes:
        if nd.type=='MATH' and nd.operation=='MULTIPLY' and abs(nd.inputs[1].default_value-.008)<1e-6: nd.inputs[1].default_value=.0022
def sky(el,az,st=.12,dust=.7,cirrus=.75,cum=.0,gain=1.,sol=.55,cal=None):
    """Cielo fisico + cirros deshilachados."""
    w=bpy.data.worlds.new('cielo'); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=Nodes(w.node_tree)
    t=n.new('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING'); t.sun_elevation=math.radians(el); t.sun_rotation=math.radians(90-az); t.aerosol_density=dust; t.sun_intensity=sol; t.sun_size=math.radians(.6)
    d=n.new('ShaderNodeTexCoord').outputs['Generated']; x,y,z=n.sep(d); zz=n.m('ADD',n.m('MAXIMUM',z,.0),.06); p=n.xyz(n.m('DIVIDE',x,zz),n.m('DIVIDE',y,zz),0)
    a=math.radians(38); R=n.xyz(n.vm('DOT_PRODUCT',p,(math.cos(a),math.sin(a),0)),n.vm('DOT_PRODUCT',p,(-math.sin(a),math.cos(a),0)),0)
    wp=n.new('ShaderNodeTexNoise',{'Vector':n.vm('MULTIPLY',R,(.22,.5,1)),'Scale':1.,'Detail':4.}).outputs[1]; q=n.vm('ADD',n.vm('MULTIPLY',R,(.42,1.9,1)),n.vm('MULTIPLY',wp,(1.9,2.6,0)))
    ma=n.noise(n.vm('MULTIPLY',R,(.16,.24,1)),1.,3,.5); fi=n.noise(q,1.15,10,.66,.35); hi=n.noise(n.vm('MULTIPLY',q,(1.3,3.6,1)),2.3,8,.68)
    f=n.m('MULTIPLY',n.ss(n.m('ADD',n.m('MULTIPLY',fi,.72),n.m('MULTIPLY',hi,.28)),.42,.72),n.ss(ma,.36,.58)); f=n.m('MULTIPLY',f,cirrus)
    f=n.m('MULTIPLY',f,n.ss(z,.0,.10)); base=n.vm('MULTIPLY',t.outputs[0],(st,)*3); warm=max(0,min(1,(20-el)/20)) if cal is None else cal; cc=np.array([1.15,.56,.42]) if warm>1 else np.array([1.,1.,1.02])*(1-warm)+np.array([1.15,.62,.36])*warm
    k=st/.12*(.50+.55*min(1,el/30)); col=n.mix(f,base,tuple(cc*k))
    if cum>0:
        az_=math.radians(az)-a; so=(math.cos(az_)*.16,math.sin(az_)*.16,0); wq=n.vm('MULTIPLY',n.new('ShaderNodeTexNoise',{'Vector':n.vm('MULTIPLY',R,(.5,.8,1)),'Scale':1.,'Detail':5.}).outputs[1],(.9,1.1,0)); q2=n.vm('ADD',n.vm('MULTIPLY',R,(.30,.52,1)),wq); c0=n.noise(q2,1.,10,.60); c1=n.noise(n.vm('ADD',q2,so),1.,10,.60)
        m2=n.m('MULTIPLY',n.ss(n.m('ADD',c0,n.m('MULTIPLY',n.m('SUBTRACT',ma,.5),.55)),.585-.15*cum,.70-.13*cum),n.ss(z,.004,.05)); li=n.ss(n.m('SUBTRACT',c0,c1),-.05,.07)
        lit=np.array([1.12,1.10,1.08])*(1-warm)+np.array([1.55,.74,.42])*warm; som=np.array([.50,.57,.70])*(1-warm)+np.array([.44,.36,.42])*warm; lit=np.array([1.50,.66,.50]) if warm>1 else lit; som=np.array([.40,.30,.42]) if warm>1 else som; col=n.mix(n.m('MULTIPLY',m2,.95),col,n.mix(li,tuple(som*k),tuple(lit*k)))
    0; n.new('ShaderNodeOutputWorld',{0:n.new('ShaderNodeBackground',{0:col,1:gain})}); return w
def black(v=(0,0,0)):
    w=bpy.data.worlds.new('neg'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*v,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.
def space(down=(0,0,-1),k=1.,hz=.31):
    """Entorno para reflejos en el espacio: disco terrestre en direccion down, limbo azul, negro arriba."""
    w=bpy.data.worlds.new('esp'); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=Nodes(w.node_tree); d=n.new('ShaderNodeTexCoord').outputs['Generated']; h=n.vm('DOT_PRODUCT',d,tuple(down))
    cl=n.noise(d,3.2,9,.62,.6); land=n.noise(d,1.4,6,.6); g=n.mix(n.ss(land,.52,.60),(.035,.075,.17),(.13,.12,.085)); g=n.mix(n.ss(cl,.48,.66),g,(.62,.66,.72)); g=n.mix(n.ss(h,hz+.22,hz+.01),g,(.32,.52,.88)); f=n.ss(h,hz-.03,hz+.03)
    n.new('ShaderNodeOutputWorld',{0:n.new('ShaderNodeBackground',{0:n.mix(f,(.0006,.0007,.001),n.vm('MULTIPLY',g,(k,)*3)),1:1.})})
SUNL=[None]
def sun(v,e,ang=.009,col=(1,1,1)):
    if SUNL[0]: bpy.data.objects.remove(SUNL[0])
    L=bpy.data.lights.new('sol','SUN'); L.energy=e; L.angle=ang; L.color=col; o=bpy.data.objects.new('sol',L); s.collection.objects.link(o); o.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler(); SUNL[0]=o
FL=[]
def fire(z,x=0,y=0,power=1.,length=34,r=2.2,n=4,col=(1,.70,.46)):
    """Luz del chorro: cadena de esferas decrecientes bajo los motores."""
    while FL: bpy.data.objects.remove(FL.pop())
    if power<=0: return
    for k in range(n):
        L=bpy.data.lights.new('fuego','POINT'); L.energy=power*4e6/n*(1.25-.5*k/n); L.shadow_soft_size=r; L.color=col; o=bpy.data.objects.new('fuego',L); s.collection.objects.link(o); o.location=(x,y,z-2-(k+.4)*length/n); o.visible_camera=False; o.visible_glossy=True; FL.append(o)
def cam(C):
    d=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',d); s.collection.objects.link(o); m=np.eye(4); m[:3,0]=C.r; m[:3,1]=C.u; m[:3,2]=-C.f; m[:3,3]=C.c; o.matrix_world=Matrix(m.tolist()); d.sensor_width=36; d.sensor_fit='HORIZONTAL'; d.lens=C.F/C.W*36; d.clip_start=.05; d.clip_end=2e5; s.camera=o; return C
kids=lambda *n:[o for k in n for o in O[k].children_recursive if o.type=='MESH']
def show(vis,hold=(),shadow=()):
    """vis: visibles; hold: recorte; shadow: solo sombras y rebotes."""
    v={o.name for o in vis}; h={o.name for o in hold}; k={o.name for o in shadow}
    for o in O:
        if o.type!='MESH' or 'prototipos' in [q.name for q in o.users_collection]: continue
        o.hide_render=not(o.name in v or o.name in h or o.name in k) or o.name=='carro_cil_viejo'; o.is_holdout=o.name in h; o.visible_camera=o.name not in k or o.name in h
def borde(C,pts,pad=10):
    W,H=C.W,C.H; q=C.pr(pts); x0,x1=q[:,0].min()-pad,q[:,0].max()+pad; y0,y1=q[:,1].min()-pad,q[:,1].max()+pad; cl=lambda v:float(min(1,max(0,v)))
    s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_max_x=cl(x0/W),cl(x1/W); s.render.border_min_y,s.render.border_max_y=cl(1-y1/H),cl(1-y0/H)
def rnd(nm,C,spp=24,alpha=True,pts=None,pad=10,thr=.02,bounces=5):
    f=OUT+nm+'.exr'
    if os.path.exists(f) and not FORCE: return
    W,H=C.W,C.H
    if QUICK: C=C.scaled(QUICK); spp=max(8,int(spp*.5)); W,H=C.W,C.H
    cam(C); setup(s,W,H,spp); s.render.film_transparent=alpha; s.cycles.adaptive_threshold=thr; s.cycles.max_bounces=bounces; s.render.use_persistent_data=True; s.render.filter_size=1.3
    i=s.render.image_settings; i.file_format='OPEN_EXR'; i.color_mode='RGBA'; i.color_depth='16'; i.exr_codec='ZIP'
    s.render.use_border=False
    if pts is not None: borde(C,pts,pad)
    t=time.time(); s.render.filepath=f+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(f+'.tmp.exr',f); print('EL',nm,round(time.time()-t,1),flush=True)
def box(o,R,z0,z1): 
    bpy.context.view_layer.update(); return np.array([list(o.matrix_world@Vector((x,y,z))) for x in(-R,R) for y in(-R,R) for z in(z0,z1)])
def eng(pre): return [list(q.matrix_world.translation) for q in sorted([q for q in O if q.name.startswith(pre) and q.type=='EMPTY'],key=lambda q:q.name)]
def glow(on,g):
    for o in O:
        if '_motor' in o.name and o.type=='MESH': o['glow']=0.
    vehicle.set_engines(on,g); [o.data.update() for o in O if '_motor' in o.name and o.type=='MESH']
def pose(o,p,tilt=0,roll=0,yaw=0,zc=0.): 
    """tilt alrededor de Y (grados), con pivote a zc sobre la base."""
    o.matrix_world=Matrix.Translation((p[0],p[1],p[2]+zc))@Matrix.Rotation(math.radians(yaw),4,'X')@Matrix.Rotation(math.radians(tilt),4,'Y')@Matrix.Rotation(math.radians(roll),4,'Z')@Matrix.Translation((0,0,-zc)); bpy.context.view_layer.update()
SQ=.75
frames=lambda a,b_,st=1:[f for i,f in enumerate(range(round(a*30),round(b_*30)+1,st)) if i%STEP==OFF]
def day(): sky(*P.SUN_D,dust=.34,cirrus=.55,cum=.55 if NEWB else 0.); stills.haze(19000.,(1.10,1.22,1.27))
def dorada():
    e_,a_=map(math.radians,P.SUN_G); sun((math.cos(e_)*math.cos(a_),math.cos(e_)*math.sin(a_),math.sin(e_)),8.5,.010,(1,.62,.34)); sky(*P.SUN_G,st=.125,dust=1.,cirrus=1.25 if JOB=='gancho' else .85,cum=.22 if JOB=='gancho' else 1.05,sol=2.4,cal=.82); stills.haze(17000.,(.98,.74,.58))
def trucks_near(lights=0.):
    r=nrm_(np.array([.809,.588,0])); q=np.array([math.cos(P.AZT),math.sin(P.AZT),0])*104; out=[]
    for i,k in enumerate((-13.6,-10.2,-6.4,-3.0,.6,4.1,8.6,12.2)): p=q+r*k; out.append(X.truck(f'CTN{i}',c,None,XM,(p[0],p[1],.12),P.AZT+math.radians((70,68,73,250,69,71,66,252)[i]),i in(2,6),lights))
    g=Batch(); a=P.AZT+math.pi/2; g.box(tuple(q+np.array([0,0,.02])),(44,15,.14),rotz(a)); g.out('estac',c,bpy.data.materials['asfalto']); return out
nrm_=lambda v:v/np.linalg.norm(v)
def trucks_fore(lights=0.,d=(238,252,226,262)):
    """Camionetas en primer plano, a unos 240 m de la camara."""
    f=nrm_(np.array([-P.CT[0],-P.CT[1],0])); r=np.array([f[1],-f[0],0]); out=[]
    for i,(dd,l,a) in enumerate(((236,-7.6,25),(243,-1.4,28),(231,5.9,205),(250,9.9,22))): p=np.array(P.CT)+f*dd+r*l; out.append(X.truck(f'CTF{i}',c,None,XM,(p[0],p[1],.10),math.atan2(f[1],f[0])+math.radians(a+55),i==1,lights))
    return out
def fore_grass():
    f=nrm_(np.array([-P.CT[0],-P.CT[1],0])); r=np.array([f[1],-f[0],0]); n=2500 if QUICK else 26000; d=rng.uniform(150,420,n); l=rng.uniform(-1,1,n)*d*.095; p=np.array(P.CT)[None]+f*d[:,None]+r*l[:,None]; X.meadow(c,None,rng,p[:,:2],.38,.02,10,'pradera_t',.38)
ENV=lambda:kids('ENTORNO')+[o for o in O if o.type=='MESH' and (o.name.startswith(('CTN','CTF','CTB','estac','pradera','HANGAR','hangar','laguna','muro')))]
TOR=lambda:kids('TORRE')+kids('PLATAFORMA'); ARMS=lambda:kids('ARM_I','ARM_D')+[o for o in O if o.name.startswith('CIL_')]; CAR=lambda:[o for o in kids('CARRO') if o not in ARMS()]
AF=lambda:kids('ARM_I')+[o for o in O if o.name.startswith('CIL_I')]; AN=lambda:kids('ARM_D')+[o for o in O if o.name.startswith('CIL_D')]
KB,KS=(lambda:kids('BOOSTER')),(lambda:kids('SHIP'))
CP=lambda:np.array([(x,y,z) for x in(-20,13) for y in(-17,17) for z in(P.CZ-9,P.CZ+4)])

def j_hangar():
    sky(*P.SUN_H,cirrus=1.,dust=.35); stills.haze(9000.,(.42,.56,.80))
    me=O['terreno'].data; co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); k=np.clip((np.hypot(co[:,0]-P.HC[0],co[:,1]-P.HC[1])-330)/200,0,1); co[:,2]*=k; me.vertices.foreach_set('co',co.ravel()); me.update()
    a=math.atan2(P.HF[1],P.HF[0]); th=math.radians(33); q=P.hpos(58,-43); X.hangar(c,None,tuple(q),a-th); CC=P.cam_h()
    # laguna, orilla, pasto alto, camino con barreras, estacionamiento
    m,n,out=material('laguna'); g=n.new('ShaderNodeNewGeometry').outputs['Position']; h=n.m('ADD',n.noise(g,1.3,4,.6,.5),n.m('MULTIPLY',n.noise(n.vm('MULTIPLY',g,(1,1,1)),5.5,3,.6),.25)); principled(n,out,Base_Color=(.020,.026,.018),Roughness=.03,IOR=1.33,Normal=n.bump(h,.022))
    def bank(fw,l): return 14.5+2.2*np.sin(l*.21+.6)+1.1*np.sin(l*.55)+.9*np.sin(l*1.3)
    ls=np.linspace(-40,40,220); V=[];F=[]
    for i,l in enumerate(ls): V+=[P.hpos(-6,l,.06),P.hpos(bank(0,l)+.8,l,.06)]
    mesh('laguna',V,np.array([[2*i,2*i+2,2*i+3,2*i+1] for i in range(len(ls)-1)]),c,m)
    N=30000 if QUICK else 110000; l=rng.uniform(-1,1,N); fw=14.2+(rng.random(N)**1.5)*34; l=l*(fw*.95+6); ok=fw>bank(0,l)+rng.normal(.3,.35,N); near=1-np.clip((fw-bank(0,l))/3.5,0,1); hh=.30+.75*near*(rng.random(N)**.6)
    P0=np.stack([P.hpos(a_,b_)[:2] for a_,b_ in zip(fw[ok],l[ok])]); hh=hh[ok]; q1=hh>.6; X.meadow(c,None,rng,P0[~q1],.34,.010,11,'pradera_a',.30); X.meadow(c,None,rng,P0[q1],.86,.012,10,'pradera_b',.60)
    N=8000 if QUICK else 40000; fw=48+rng.random(N)**1.4*420; l=rng.uniform(-1,1,N)*(fw*.75+5); X.meadow(c,None,rng,np.stack([P.hpos(a_,b_)[:2] for a_,b_ in zip(fw,l) if not(40<a_<57) and not(53<a_<76)]),.30,.028,10,'pradera_c',.35)
    g=Batch(); R3=np.stack([P.HF,P.HR,[0,0,1.]],1)
    def pl(f0,f1,l0,l1,z,mt,nm): bb=Batch(); bb.add([P.hpos(f0,l0,z),P.hpos(f0,l1,z),P.hpos(f1,l1,z),P.hpos(f1,l0,z)],[[0,1,2,3]]); bb.out(nm,c,bpy.data.materials[mt])
    pl(43,53,-160,260,.10,'asfalto','hangar_via'); pl(56,74,3.5,120,.09,'asfalto','hangar_estac'); pl(53,72,-160,3.5,.07,'hormigon','hangar_losa')
    for k in range(64):
        x=-100+k*4.05; bb=P.hpos(40.6,x,.45); g.box(tuple(bb),(.45,3.9,.95),R3,bevel=.12)
    g.out('hangar_barrera',c,bpy.data.materials['hormigon'])
    for i in range(10): p=P.hpos(63+.3*math.sin(i*3),7.5+i*3.5,.12); X.truck(f'CTN{i}',c,None,XM,tuple(p),a+math.pi+math.radians(28+2*math.sin(i*5)),i in(2,5,9),0.)
    for i,(f_,l_,z_) in enumerate(((55,5.5,9.5),(76,30,9.5),(98,22,11),(120,62,11))): bb=Batch(); q=P.hpos(f_,l_); bb.path([q,q+[0,0,z_]],.10,12,r2=.06); bb.box(tuple(q+[0,0,z_]),(.9,.35,.16),bevel=.03); bb.out(f'hangar_poste{i}',c,bpy.data.materials['galvanizado'])
    b.location.z=ZP; sh.location.z=ZP+72.3; vehicle.set_wear(b,frost=.35,soot=.05); vehicle.set_wear(sh,frost=.3); X.pose_arms(ZP+118,34)
    mv=X.truck('CTM',c,None,XM,tuple(P.hpos(49.5,0,.12)),math.atan2(P.HR[1],P.HR[0])+math.pi,False,.6); mk=[o for o in mv.children]
    allv=ENV()+TOR()+CAR()+ARMS()+KB()+KS(); allv=[o for o in allv]; allv=[o for o in allv if o.name!='hangar_luz']; show(allv); rnd('hangar',CC,28,False,bounces=6)
    # camioneta que cruza el camino (sprite)
    env=[o for o in ENV() if o not in mk]; mv.location=P.hpos(49.5,6,.12); show(mk,(),[o for o in env if o.name.startswith(('hangar_via','hangar_losa','hangar_muros'))]); rnd('hangar_auto',CC,40,True,np.array([P.hpos(49.5+a_,6+b_,z) for a_ in(-2,2) for b_ in(-4,4) for z in(0,2.2)]))
    # mascara de agua
def _base(pre,luz):
    luz(); C=P.cam_t(); X.pose_arms(P.CZ,0); T=TOR(); show(ENV(),(),T); rnd(pre+'_env',C,24,False); show(T,ENV()); rnd(pre+'_tor',C,18,True,np.array([(x,y,z) for x in(-32,16) for y in(-16,16) for z in(-3,165)])); show(CAR(),(),T+kids('ENTORNO')); rnd(pre+'_car',C,20,True,CP())
def j_based(): _base('t',day)
def j_baseg(): _base('h',dorada)
def _brazos(pre,luz):
    luz(); C=P.cam_t(); T=TOR()+kids('ENTORNO')
    for a in P.ANG: X.pose_arms(P.CZ,a); show(AF(),(),T+CAR()); rnd(f'{pre}_af_{a}',C,12,True,CP()); show(AN(),(),T+CAR()); rnd(f'{pre}_an_{a}',C,12,True,CP())
def j_brazos(): _brazos('t',day)
def j_brazosg(): _brazos('h',dorada)
def j_general():
    day(); C=P.cam_t(); X.pose_arms(ZP+118,34); show(CAR()+ARMS(),(),TOR()+kids('ENTORNO')); rnd('g_car',C,24,True,np.array([(x,y,z) for x in(-26,16) for y in(-22,22) for z in(ZP+106,ZP+124)]))
    b.location.z=ZP; sh.location.z=ZP+72.3; vehicle.set_wear(b,frost=.4,soot=.08); vehicle.set_wear(sh,frost=.35); bx=box(b,9,-1,125); show(KB()+KS(),(),kids('ENTORNO')+TOR()); rnd('g_coh',C,20,True,bx)
    black(); 
    for k,z in enumerate((10,45)): b.location.z=ZP+k*30; sh.location.z=ZP+72.3+k*30; bx=box(b,9,-1,125); fire(b.location.z,power=9.,length=60,r=4,col=(1,.62,.36)); show(KB()+KS(),(),kids('ENTORNO')); rnd(f'g_coh_f{k}',C.scaled(.5),14,True,bx)
def j_fuego():
    black(); C=P.cam_t(.5); X.pose_arms(P.CZ,8)
    for z in(12,40,65,95,135): fire(z,x=0,power=1.,length=min(36,z-2),r=2.5); show(ENV()+TOR()+CAR()+ARMS()); rnd(f'f_{z}',C,20,False,thr=.04)
def j_ocaso():
    e_,a_=map(math.radians,P.SUN_T); sun((math.cos(e_)*math.cos(a_),math.cos(e_)*math.sin(a_),math.sin(e_)),1.6,.014,(1,.40,.20)); sky(*P.SUN_T,st=.070,dust=1.3,cirrus=.85,cum=1.05,sol=1.,cal=1.05); stills.haze(15000.,(.24,.135,.125)); C=P.cam_t(); X.pose_arms(P.CZ,0); sh.location.z=P.SB; vehicle.set_wear(sh,soot=.22,heat=.22)
    show(ENV()+TOR()+CAR()+ARMS()+KS()); rnd('t_ocaso',C,22,False)
def cap(j):
    (day if j=='b' else dorada)(); C=P.cam_t(); B=j=='b'; o=b if B else sh; T=(P.booster_d2,P.ship_g2)[not B]; t0,t1=((20.7,25.4),(40.5,43.2))[not B]; vehicle.set_wear(b,soot=.7); vehicle.set_wear(sh,soot=.22,heat=.22); K=KB() if B else KS(); H=72.6 if B else 52.3; env=kids('ENTORNO')+TOR()
    X.pose_arms(P.CZ,0); names=[f'B_motor_{i:02d}' for i in(range(1,14))] if B else [f'S_motor_{i}' for i in(1,2,3)]
    for f in frames(t0,t1,2):
        t=f/30; p=T(t); pose(o,p['p'],p['tilt'],p['roll'],zc=30); on=p['q']>0; n=names if not B else (names if p['q']>1.75 else names[:3] if p['q']>.8 else names[:2]); glow(n if on else [],6. if on else 0); fire(p['p'][2],p['p'][0],p['p'][1],(.55 if B and p['q']>1.75 else .30) if on else 0,length=30,r=1.8)
        show(K,(),env); rnd(f'cap{j}_{f:04d}',C.scaled(SQ),12,True,box(o,9,-2,H),thr=.03)
def j_capb(): cap('b')
def j_caps(): cap('s')
def j_gancho():
    dorada(); C=P.cam_a(); vehicle.set_wear(sh,soot=.22,heat=.22); X.pose_arms(P.CZ,9)
    if OFF==0:
        show(kids('ENTORNO')+TOR()+CAR()); rnd('a_fon',C,18,False)
        for a in(6,7,8,9,10): X.pose_arms(P.CZ,a); show(AF(),(),TOR()+CAR()); rnd(f'a_af_{a}',C,12,True); show(AN(),(),TOR()+CAR()); rnd(f'a_an_{a}',C,12,True)
    names=[f'S_motor_{i}' for i in(1,2,3)]
    for f in frames(0,4.05,2):
        z,ti,ro=P.ship_a(f/30); pose(sh,(0,0,z),ti,ro,zc=25); glow(names,7.); fire(z,0,0,.2,length=26,r=1.5); show(KS(),(),kids('ENTORNO')+TOR()); rnd(f'a_nav_{f:04d}',C.scaled(.85),12,True,box(sh,9,-2,52.4),thr=.03)
    if OFF==0:
        black(); C2=C.scaled(.5)
        for z in(80,95,112): fire(z,power=.5,length=26,r=1.6); X.pose_arms(P.CZ,8); show(TOR()+CAR()+ARMS()); rnd(f'a_f_{z}',C2,18,True,thr=.04)
def j_motores():
    q=stills.SH['motores']; C=P.Cam(q['c'],q['t'],34,1240,2204); sky(24,-70,dust=.8); b.location.z=ZP; sh.location.z=ZP+72.3; vehicle.set_wear(b,soot=.12,frost=.3); show(KB()+KS(),(),kids('ENTORNO')); rnd('m_frio',C,44,True); show(kids('ENTORNO')); rnd('m_fondo',C,24,False)
    black(); L=bpy.data.lights.new('f','AREA'); L.energy=26000; L.size=8.6; L.shape='DISK'; L.color=(1,.66,.44); o=bpy.data.objects.new('f',L); s.collection.objects.link(o); o.location=(0,0,ZP-3.4); o.rotation_euler=(math.pi,0,0); o.visible_camera=False
    for k,r in enumerate(((1,4),(4,14),(14,34))): glow([f'B_motor_{i:02d}' for i in range(*r)],9.); L.size=(2.4,5.5,8.8)[k]; L.energy=26000*(.18,.42,1.)[k]; show(KB()); rnd(f'm_cal{k}',C,14,True)
def j_ascenso():
    sky(*P.SUN_D); vehicle.set_wear(b,frost=.25,soot=.12); vehicle.set_wear(sh,frost=.2)
    for f in frames(10.8,13.05,2):
        p=P.asc(f/30); pose(b,(0,0,p['z']),p['tilt'],p['roll'],zc=40); sh.matrix_world=b.matrix_world@Matrix.Translation((0,0,72.3)); glow([f'B_motor_{i:02d}' for i in range(1,34)],8.); fire(p['z'],-p['tilt']*.6,0,7.,length=60,r=4,col=(1,.62,.36)); show(KB()+KS()); rnd(f'asc_{f:04d}',P.cam_b3(f/30).scaled(.85),12,True,box(b,9,-2,126),thr=.03)
def j_separa():
    vehicle.set_wear(b,soot=.18); vehicle.set_wear(sh); names=[f'S_motor_{i}' for i in(1,2,3)]+[f'S_motor_vac_{i}' for i in(4,5,6)]
    fs=list(range(420,464))+list(range(390,420,2))+list(range(464,513,2)); a_=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].isdigit() else 0
    if os.environ.get('FR'): fs=[int(x) for x in os.environ['FR'].split(',')]
    for f in (fs[::-1] if a_ else fs):
        t=f/30; p=P.sep(t); C=P.cam_c(t); near=420<=f<464; space(down=tuple(P.DN_C),k=1.1,hz=.14); sun(P.SUN_C,6.); hs=p['hs']; d=p['d']
        b.matrix_world=Matrix.Translation((0,0,-d*.55+36))@Matrix.Rotation(math.radians(p['flip']),4,'Y')@Matrix.Rotation(math.radians(p['flip']*.16),4,'X')@Matrix.Translation((0,0,-36))@Matrix.Rotation(math.radians(74),4,'Z'); sh.matrix_world=Matrix.Translation((0,0,72.3+d*.45))@Matrix.Rotation(math.radians(74),4,'Z'); bpy.context.view_layer.update()
        glow(names if hs>-.30 else [],2.); fk=1+.13*math.sin(t*83)+.10*math.sin(t*47+1); I=float(P.ss(-.32,-.10,hs))*fk*(.055 if near else .16)*math.exp(-max(0,hs)*.55); gap=2.6+d
        fire(72.3+d*.45+2.35,0,0,I,length=min(16,gap*1.05),r=1.1 if near else 2.2,n=3,col=(1.,.87,.80))
        S_=C.scaled(.9) if near else C.scaled(SQ); show(KB()); rnd(f'sepb_{f:04d}',S_,14 if near else 12,True,box(b,9,-2,74),thr=.03); show(KS()); rnd(f'seps_{f:04d}',S_,14 if near else 12,True,box(sh,9,-2,53),thr=.03)
def j_caida():
    sky(*P.SUN_D); vehicle.set_wear(b,soot=.62); fr={k:O[f'ALETA_{k+1}'].matrix_basis.copy() for k in range(3)}
    for f in frames(17,20.75,2):
        t=f/30; p=P.fall(t); pose(b,(0,0,p['z']),p['tilt'],p['yaw'],p['tilt']*.6,zc=36)
        for k in range(3): O[f'ALETA_{k+1}'].matrix_basis=fr[k]@Matrix.Rotation(math.radians(p['fin'][k]),4,'X')
        on=t>19.75; glow([f'B_motor_{i:02d}' for i in range(1,14)] if on else [],7.); fire(p['z'],0,0,1.3*float(P.ss(19.75,20.0,t)),length=36,r=2.4); show(KB()); rnd(f'cai_{f:04d}',P.cam_d1(t).scaled(.8),12,True,box(b,10,-2,74),thr=.03)
def j_orbita():
    sitio.mats()
    X.dispenser(sh,c); body,pans=X.sat_protos(c); pr=[o.name for o in body.children]+[o.name for p in pans for o in p]; [X.clone_sat(i,c,body,pans) for i in range(P.NSAT)]; sh.matrix_world=Matrix(); vehicle.set_wear(sh,soot=.05); K=KS(); S=[[o for o in O[f'SATI_{i}'].children_recursive if o.type=='MESH'] for i in range(P.NSAT)]; m0=O['COMPUERTA'].location.copy()
    for f in frames(26.8,32.1):
        t=f/30; C=P.cam_e(t); space(down=tuple(P.DN_E),k=1.0,hz=.24); sun(P.SUN_E,5.4); O['COMPUERTA'].location.z=.93*float(P.ss(26.9,27.55,t)); v=list(K)
        for i in range(P.NSAT):
            q=P.sat(i,t)
            if q['on']: X.pose_sat(i,Matrix.Translation(q['p'])@Euler_(q['rot']),q['u']); v+=S[i]
        show(v); rnd(f'orb_{f:04d}',C.scaled(.8),11,True,thr=.03)
def Euler_(d): from mathutils import Euler; return Euler([math.radians(x) for x in d]).to_matrix().to_4x4()
def j_plasma():
    vehicle.set_wear(sh,heat=.3); sh.matrix_world=Matrix(); m0=O['ALERON_TRAS_I'].matrix_basis.copy(); C=P.cam_f(); show(KS())
    for f in frames(31.8,36.2,3):
        t=f/30; O['ALERON_TRAS_I'].matrix_basis=m0@Matrix.Rotation(math.radians(P.flap_f(t)),4,'Z'); bpy.context.view_layer.update()
        space(down=(.75,.35,-.55),k=.55); sun((-.7,.3,.6),1.5); rnd(f'pf_{f:04d}',C.scaled(.8),11,True,thr=.04)
        black((.020,.006,.018)); sun((.93,.22,-.10),6.,.9,(1,.40,.34)); rnd(f'pc_{f:04d}',C.scaled(.8),10,True,thr=.04)
def j_volteo():
    sky(13.,-118,st=.115,dust=1.,cirrus=.6,cum=.5,sol=1.4,cal=.6); vehicle.set_wear(sh,soot=.14,heat=.14); base={n:O[n].matrix_basis.copy() for n in('ALERON_TRAS_I','ALERON_TRAS_D','ALERON_DEL_I','ALERON_DEL_D')}; names=[f'S_motor_{i}' for i in(1,2,3)]
    for f in frames(35.8,40.55):
        t=f/30; p=P.belly(t); sh.matrix_world=Matrix.Rotation(math.radians(p['bank']),4,'X')@Matrix.Rotation(math.radians(p['ang']),4,'Y')@Matrix.Translation((0,0,-24))
        for n,m in base.items():
            sd=1 if n.endswith('I') else -1; q=p['f']['DEL' if 'DEL' in n else 'TRAS'][sd<0]*(1-.55*p['u']); O[n].matrix_basis=m@Matrix.Rotation(sd*math.radians(q),4,'Z')
        bpy.context.view_layer.update(); e=np.mean(eng('S_motor_')[:3],0); ax=np.array(sh.matrix_world.to_3x3()@Vector((0,0,-1))); on=t>38.55; glow(names if on else [],7.)
        while FL: bpy.data.objects.remove(FL.pop())
        if on:
            for k in range(3): L=bpy.data.lights.new('fuego','POINT'); L.energy=4.5e5*float(P.ss(38.55,38.85,t)); L.shadow_soft_size=1.6; L.color=(1,.74,.55); o=bpy.data.objects.new('fuego',L); s.collection.objects.link(o); o.location=e+ax*(4+7*k); o.visible_camera=False; FL.append(o)
        show(KS()); rnd(f'vol_{f:04d}',P.cam_g1(t).scaled(.8),12,True,box(sh,9,-2,53),thr=.03)
def j_cielos():
    import copy
    for nm,C,a in(('b3',P.cam_b3(12.),P.SUN_D[1]),('d1',P.cam_d1(18.8),P.SUN_D[1]),('g1',P.cam_g1(38.),-118)):
        if os.environ.get('SOLO') and os.environ['SOLO']!=nm: continue
        for z in('',): 
            sky(*((13.,a) if nm=='g1' else (P.SUN_D[0],a)),st=.115 if nm=='g1' else .12,dust=1. if nm=='g1' else .30,cirrus=.6,cum=.35 if nm=='g1' else 0.); show([]); q=C.scaled(1.); q.F=C.F/1.4; q.W,q.H=1440,2560; q.cx,q.cy=720,1280; rnd('sk_'+nm,q,10,False)
if __name__=='__main__':
    t0=time.time(); globals()['j_'+JOB](); print('FIN',JOB,round(time.time()-t0),flush=True)
