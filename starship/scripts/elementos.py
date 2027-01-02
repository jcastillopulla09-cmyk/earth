"""Elementos 3D para la version de prueba: PNG con alfa + proyecciones 2D (cache/el/*.png, *.json)."""
import sys,os,json,time; sys.path.insert(0,'scripts')
from util import *; import vehicle, sitio, stills
from look import camera, setup
from sitio import ZP
from bpy_extras.object_utils import world_to_camera_view as w2c
os.makedirs('cache/el',exist_ok=True)
FAR=stills.FAR
s,b,sh=stills.compose([(0,-420,330,60000,.55,.018),FAR]); O=bpy.data.objects
s.render.use_persistent_data=True; s.render.image_settings.color_mode='RGBA'
ALL=[o for o in O if o.type=='MESH']
kids=lambda n:[o for o in O[n].children_recursive if o.type=='MESH']
G={'b':kids('BOOSTER'),'s':kids('SHIP'),'torre':kids('TORRE'),'mesa':kids('PLATAFORMA'),'env':kids('ENTORNO'),'an':kids('ARM_D'),'af':kids('ARM_I')}
G['car']=[o for o in kids('CARRO') if o not in G['an'] and o not in G['af']]
def show(*k):
    v={o.name for g in k for o in G[g]}
    for o in ALL: o.hide_render=o.name not in v
def sol(el,az,st=.12): stills.sky(s,el,az,st)
SUN=[None]
def space(sun_dir,power=5.5,earth=(.10,.18,.34),amb=.004,side=0.):
    """Negro del espacio: sol duro + rebote azul de la Tierra desde abajo."""
    w=bpy.data.worlds.new('esp'); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=Nodes(w.node_tree)
    z=n.sep(n.new('ShaderNodeTexCoord').outputs['Generated'])[2]
    x=n.sep(n.new('ShaderNodeTexCoord').outputs['Generated'])[0]; c=n.mix(n.ss(z,.10,-.30),(amb,amb,amb*1.3),earth); c=n.mix(n.m('MULTIPLY',n.ss(n.m('ABSOLUTE',n.m('ADD',x,.45)),.55,.0),side),c,(.55,.62,.74)); n.new('ShaderNodeOutputWorld',{0:n.new('ShaderNodeBackground',{0:c,1:1.})})
    if SUN[0]: bpy.data.objects.remove(SUN[0])
    L=bpy.data.lights.new('sol','SUN'); L.energy=power; L.angle=.009; o=bpy.data.objects.new('sol',L); s.collection.objects.link(o); o.rotation_euler=Vector(sun_dir).to_track_quat('Z','Y').to_euler(); SUN[0]=o
def nosun():
    if SUN[0]: bpy.data.objects.remove(SUN[0]); SUN[0]=None
def shot(nm,w,h,spp=24,alpha=True,pts=None,e=0,crop=None):
    if os.path.exists(f'cache/el/{nm}.png') and '--force' not in sys.argv: return
    setup(s,w,h,spp,e); s.render.film_transparent=alpha; s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5
    s.render.use_border=bool(crop); s.render.use_crop_to_border=False
    if crop: s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=crop
    s.render.filepath=os.path.abspath(f'cache/el/{nm}.png'); t=time.time(); bpy.context.view_layer.update()
    P={k:[ (lambda q:[q.x*w,(1-q.y)*h,q.z])(w2c(s,s.camera,Vector(p))) for p in v] for k,v in (pts or {}).items()}
    json.dump(P,open(f'cache/el/{nm}.json','w')); bpy.ops.render.render(write_still=True); print('EL',nm,round(time.time()-t,1),flush=True)
def crop_of(P,w,h,pad): 
    q=[w2c(s,s.camera,Vector(p)) for p in P]; x=[a.x for a in q]; y=[a.y for a in q]
    c=lambda v:max(0,min(1,v)); return (c(min(x)-pad/w),c(min(y)-pad/h),c(max(x)+pad/w),c(max(y)+pad/h))
eng=lambda pre,root:[list(root.matrix_world@o.location) for o in sorted([o for o in O if o.name.startswith(pre) and o.type=='EMPTY'],key=lambda o:o.name)]
BOX=lambda r,z0,z1,R=11:[(x,y,z) for x in(-R,R) for y in(-R,R) for z in(z0,z1)]
def cam(c,t,l): 
    return camera(s,c,t,l)
def wear(root,**k): vehicle.set_wear(root,**k)
def engines(on,g):
    for o in O:
        if '_motor' in o.name and o.type=='MESH': o['glow']=0.
    vehicle.set_engines(on,g)
def haze_on(): stills.haze(16000.)
SB=ZP+61.8; BB=ZP+38; CZ=BB+60.81            # bases de las etapas capturadas y altura del carro
def capcam(): return cam((235,-330,ZP+72),(-3,0,ZP+70),112)
W,H=1350,2400

def g_capturas():
    capcam(); sol(27,-125); sitio.pose_arms(CZ,0)
    show('env','torre','mesa','car'); shot('cap_dia',W,H,28,False,{'eje':[(0,0,z) for z in(0,ZP,BB,SB,CZ)]})
    b.location.z=BB; wear(b,soot=.7); show('b'); bpy.context.view_layer.update()
    shot('cap_booster',W,H,40,True,{'base':[(0,0,BB)],'top':[(0,0,BB+72.3)],'eng':eng('B_motor',b)},crop=crop_of(BOX(b,BB-2,BB+73),W,H,8))
    sh.location.z=SB; wear(sh,soot=.22,heat=.22); show('s'); bpy.context.view_layer.update()
    shot('cap_ship',W,H,40,True,{'base':[(0,0,SB)],'top':[(0,0,SB+52.1)],'eng':eng('S_motor',sh)},crop=crop_of(BOX(sh,SB-2,SB+53),W,H,8))
    for a in (0,1.5,4,8,13,19,26):
        sitio.pose_arms(CZ,a)
        for k in('an','af'):
            show(k); shot(f'cap_{k}_{a}',W,H,24,True,crop=crop_of([(-12,-16,CZ-6),(12,16,CZ+3),(12,-16,CZ-6),(-12,16,CZ+3)],W,H,6))
def g_ocaso():
    capcam(); sol(4.2,117.5); sitio.pose_arms(CZ,0); sh.location.z=SB; wear(sh,soot=.22,heat=.22)
    show('env','torre','mesa','car','an','af','s'); shot('cap_ocaso',W,H,40,False,{'eje':[(0,0,z) for z in(0,ZP,SB,SB+52)]},e=.35)
def g_general():
    b.location.z=ZP; sh.location.z=ZP+72.3; wear(b,soot=.1,frost=.4); wear(sh,soot=.05,frost=.35); sitio.pose_arms(ZP+118,34)
    cam((440,-1000,7),(0,0,95),250); sol(27,-125); bpy.context.view_layer.update()
    show('env','torre','mesa','car','an','af'); shot('gen_fondo',1080,1920,28,False,{'eje':[(0,0,z) for z in(0,ZP,ZP+124.4)]})
    show('b','s'); shot('gen_cohete',1620,2880,24,True,{'base':[(0,0,ZP)],'top':[(0,0,ZP+124.4)]},crop=crop_of(BOX(b,ZP-1,ZP+126),1620,2880,8))
def g_ascenso():
    z=760; b.location.z=z; sh.location.z=z+72.3; cam((440,-1000,7),(0,0,z+52),470); sol(27,-125); show('b','s'); bpy.context.view_layer.update()
    shot('asc_cohete',1080,1920,32,True,{'base':[(0,0,z)],'top':[(0,0,z+124.4)],'eng':eng('B_motor',b),'down':[(0,0,z-60)]})
    b.location.z=560; wear(b,soot=.6); show('b'); cam((440,-1000,7),(0,0,560+30),620); bpy.context.view_layer.update()
    shot('caida_booster',1080,1920,32,True,{'base':[(0,0,560)],'top':[(0,0,560+72.3)],'eng':eng('B_motor',b),'down':[(0,0,500)]})
def g_motores():
    b.location.z=ZP; sh.location.z=ZP+72.3; q=stills.SH['motores']; wear(b,soot=.12); cam(q['c'],q['t'],q['l']); sol(16,-62); show('b','s'); bpy.context.view_layer.update()
    shot('mot_frio',1080,1920,28,False,{'eng':eng('B_motor',b)},e=.7)
    L=bpy.data.lights.new('fuego','AREA'); L.energy=60000; L.size=9; L.color=(1,.62,.42); o=bpy.data.objects.new('fuego',L); s.collection.objects.link(o); o.location=(0,0,ZP-4); o.rotation_euler=(math.pi,0,0); o.visible_camera=False
    engines([f'B_motor_{i:02d}' for i in range(1,34)],14.); shot('mot_calor',1080,1920,28,False,e=.2); bpy.data.objects.remove(o); engines([],0)
def g_espacio():
    space((-.75,-.55,.35),7.,(.42,.62,.95),.02,.75); z=0; b.location.z=0; sh.location.z=72.3; wear(b,soot=.15); wear(sh); cam((330,-820,30),(0,0,60),245); bpy.context.view_layer.update()
    show('b'); shot('sep_booster',1080,1920,32,True,{'base':[(0,0,0)],'top':[(0,0,72.3)],'eng':eng('B_motor',b)})
    show('s'); shot('sep_ship',1080,1920,32,True,{'base':[(0,0,72.3)],'top':[(0,0,124.4)],'eng':eng('S_motor',sh)})
    sh.location.z=0; space((-.75,-.25,.55),6.,(.30,.46,.72),.01,.35); cam((-70,-46,44),(0,0,27),44); show('s'); bpy.context.view_layer.update()
    shot('orb_ship',1920,1920,32,True,{'path':[(-4.5-d,0,34.6) for d in np.linspace(0,70,36)],'base':[(0,0,0)],'top':[(0,0,52.1)]})
    # satelite plano
    c=coll('sat'); B=Batch(); B.box((-12,0,34.6),(6.4,3.0,.22),bevel=.03); 
    for y in(-1,0,1): B.box((-12,y,34.74),(6.0,.8,.06),bevel=.01)
    B.box((-12,0,34.45),(2.2,1.6,.16),bevel=.03); o=B.out('SAT',c,bpy.data.materials['galvanizado']); ALL.append(o); G['sat']=[o]; show('sat'); shot('orb_sat',1920,1920,32,True,{'c':[(-12,0,34.6)]}); nosun()
def g_plasma():
    sh.location.z=0; wear(sh,heat=.25); show('s'); cam((-2.6,7.0,21.5),(1.0,6.0,6.2),19)
    space((-.7,.3,.6),1.6,(.03,.05,.10),.012); shot('pla_frio',1080,1920,40,True,e=.3)
    space((.9,.25,-.12),7.,(.10,.03,.09),.03); SUN[0].data.color=(1,.42,.36); SUN[0].data.angle=.9; shot('pla_calor',1080,1920,40,True,{'hinge':[(0,4.6,.6),(0,4.6,13),(0,7.9,.6),(0,7.9,8)]}); nosun()
def g_giro(par,step=1,solo=None,R=1080,sp=16):
    """Panza -> vertical: 46 poses reales con alerones en movimiento."""
    sol(30,-125); wear(sh,soot=.14,heat=.12); show('s'); cam((150,-690,-590),(0,0,0),470); bpy.context.view_layer.update(); base={n:O[n].matrix_basis.copy() for n in('ALERON_TRAS_I','ALERON_TRAS_D','ALERON_DEL_I','ALERON_DEL_D')}
    N=46
    for i in range(N):
        if (i%2!=par) if solo is None else (i not in solo): continue
        u=i/(N-1); a=math.radians(90)*(1-u*u*(3-2*u)); a+=math.radians(7)*math.sin(u*math.pi*1.0)*-(u>.5)
        # panza (+X) hacia el suelo: rotar alrededor de Y para que +X apunte a -Z
        R_=Matrix.Rotation(a,4,'Y'); R0=Matrix.Rotation(math.radians(18)*(1),4,'Z')
        sh.matrix_world=R_@Matrix.Translation((0,0,-24))
        for n,m in base.items():
            sd=1 if n.endswith('I') else -1; f=(28 if 'DEL' in n else 34)+10*math.sin(i*.55+(0 if 'DEL' in n else 1.6)+sd*.5); f=f*(1-.55*u)
            O[n].matrix_basis=m@Matrix.Rotation(-sd*-math.radians(f),4,'Z')
        bpy.context.view_layer.update()
        shot(f'giro_{i:02d}',R,R,sp,True,{'base':[list(sh.matrix_world@Vector((0,0,0)))],'top':[list(sh.matrix_world@Vector((0,0,52.1)))],'eng':eng('S_motor',sh)})
GZ,GL=ZP+89,104
def g_gancho(par):
    cam((48,-88,4),(-1.2,0,GZ),GL); sol(32,-100); sitio.pose_arms(CZ,9); wear(sh,soot=.22,heat=.22)
    if par==0: show('env','torre','mesa','car','af'); shot('gan_fondo',1080,1920,28,False)
    else: show('an'); shot('gan_brazo',1080,1920,24,True)
    show('s')
    for i in range(0,41):
        if i%2!=par: continue
        u=i/40; z=SB+3.5+26*(1-u)**1.5; sh.location.z=z; sh.rotation_euler.z=0; bpy.context.view_layer.update()
        shot(f'gan_{i:02d}',1080,1920,14,True,{'base':[(0,0,z)],'top':[(0,0,z+52.1)],'eng':eng('S_motor',sh)},crop=crop_of(BOX(sh,z-1,z+53,8),1080,1920,10))
def g_nave():
    capcam(); sol(27,-125); sh.location.z=SB; wear(sh,soot=.22,heat=.22); show('s'); bpy.context.view_layer.update()
    shot('cap_ship_v2',W,H,28,True,{'base':[(0,0,SB)],'top':[(0,0,SB+52.1)],'eng':eng('S_motor',sh)})
JOBS={'a':[lambda:g_giro(0)],'b':[lambda:g_giro(1)],'0':[lambda:g_capturas(),lambda:g_general(),lambda:g_motores(),lambda:g_gancho(0),lambda:g_giro(0)],'1':[lambda:g_ascenso(),lambda:g_espacio(),lambda:g_plasma(),lambda:g_ocaso(),lambda:g_gancho(1),lambda:g_giro(1)]}
if __name__=='__main__':
    haze_on()
    for j in JOBS[sys.argv[1]]:
        sh.matrix_world=Matrix(); b.matrix_world=Matrix()
        try: j()
        except Exception as e:
            import traceback; traceback.print_exc()
    print('FIN',flush=True)
