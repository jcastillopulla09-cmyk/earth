"""Nave lunar: casco blanco sin aletas ni losetas, patas, propulsores de aterrizaje, ascensor, banda solar. Sin logos."""
from util import *; import vehicle as V
R=V.R; PATA=2.9                                       # altura del casco sobre el suelo
def mats(M):
    m,n,out=material('blanco_hls'); p=n.obj(); x,y,z=n.sep(p); th=n.m('ARCTAN2',y,x); s=n.m('MULTIPLY',th,R)
    ring=n.m('DIVIDE',z,V.RING); fr=n.m('FRACT',ring); dw=n.m('MULTIPLY',n.m('SUBTRACT',.5,n.m('ABSOLUTE',n.m('SUBTRACT',fr,.5))),V.RING); weld=n.ss(dw,.010,.035,1,0)
    pan=n.m('ADD',n.m('MULTIPLY',n.m('DIVIDE',th,TAU),10),n.m('MULTIPLY',n.white(n.xyz(n.m('FLOOR',ring),3,0)),1)); fp=n.m('FRACT',pan); dv=n.m('MULTIPLY',n.m('SUBTRACT',.5,n.m('ABSOLUTE',n.m('SUBTRACT',fp,.5))),TAU*R/10); vw=n.ss(dv,.006,.022,1,0); w=n.m('MAXIMUM',weld,n.m('MULTIPLY',vw,.7))
    pid=n.white(n.xyz(n.m('FLOOR',ring),n.m('FLOOR',pan),5)); g=n.noise(p,.5,6,.62); st=n.noise(n.xyz(n.m('MULTIPLY',s,2.2),0,n.m('MULTIPLY',z,.10)),1,5,.62)
    l=n.m('ADD',.72,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',pid,.5),.07),n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',g,.5),.16),n.m('MULTIPLY',n.m('SUBTRACT',st,.5),.20))))
    c=n.new('ShaderNodeCombineColor',{0:l,1:n.m('MULTIPLY',l,.985),2:n.m('MULTIPLY',l,.955)}).outputs[0]; c=n.mix(n.m('MULTIPLY',w,.50),c,(.33,.32,.31))
    pol=n.m('MULTIPLY',n.ss(z,9,0),n.ss(n.noise(p,.9,6,.66),.30,.72)); c=n.mix(n.m('MULTIPLY',pol,.75),c,(.25,.24,.23))     # polvo lunar abajo
    principled(n,out,Base_Color=c,Roughness=n.m('ADD',.42,n.m('MULTIPLY',n.m('SUBTRACT',g,.5),.25)),Normal=n.bump(n.m('ADD',n.m('MULTIPLY',w,-1),n.m('MULTIPLY',g,.5)),.006)); M['blanco']=m
    m,n,out=material('solar_hls'); p=n.obj(); x,y,z=n.sep(p); s=n.m('MULTIPLY',n.m('ARCTAN2',y,x),R); f=lambda v,k,w_:n.m('LESS_THAN',n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',v,k)),.5)),.5-w_)
    q=n.m('MULTIPLY',f(s,.32,.030),f(z,.32,.030)); big=n.m('MULTIPLY',f(s,2.356,.012),f(z,2.0,.014)); c=n.mix(n.m('MULTIPLY',q,big),(.050,.051,.055),(.0045,.0052,.0095)); principled(n,out,Base_Color=c,Roughness=.20,Coat_Weight=.7,Coat_Roughness=.05,Normal=n.bump(q,.003)); M['solar']=m
    m,n,out=material('luz_hls'); n.set(out.inputs[0],n.new('ShaderNodeEmission',{0:(1,.90,.74),1:26.})); M['luz']=m
    m,n,out=material('ventana_hls'); b_=principled(n,out,Base_Color=(.012,.014,.018),Roughness=.05,Coat_Weight=1.); oi=n.new('ShaderNodeObjectInfo'); n.set(b_.inputs['Emission Color'],(1.,.80,.56)); n.set(b_.inputs['Emission Strength'],n.m('ADD',.24,n.m('MULTIPLY',n.ss(n.noise(n.obj(),.8,2,.5),.34,.66),.40))); M['vent']=m
    M['oro']=simple('mli',(.50,.33,.11),.32,1.,.02,26,.2)
def build(M,c,az_el=-math.pi/2,jaula=None,orbita=False):
    """az_el: lado del ascensor. jaula: altura del piso de la jaula sobre el suelo."""
    mats(M); root=empty('HLS',c,None,(0,0,0. if orbita else PATA)); z=np.concatenate([np.arange(0,V.BARREL,.12),V.BARREL+V.NOSE_L*(1-(1-np.linspace(0,1,150))**1.35)]); z[-1]=V.H_SHIP-.001
    V.hull('hls_casco',(z,np.maximum(V.ship_r(z),.002)),c,M['blanco'],root,31,.0030,420)
    S,D,W,L,G,P_,Vn=(Batch() for _ in range(7)); r=lambda q:float(V.ship_r(q)); Z=lambda a,q,h=0.,l=0.:rotz(a)@np.array([r(q)+h,l,q])
    # banda solar, aros
    zs=np.linspace(31.9,41.0,31); n_=168; VV=np.array([[(r(q)+.045)*math.cos(t),(r(q)+.045)*math.sin(t),q] for q in zs for t in np.arange(n_)/n_*TAU]); P_.add(VV,[[i*n_+k,i*n_+(k+1)%n_,(i+1)*n_+(k+1)%n_,(i+1)*n_+k] for i in range(30) for k in range(n_)])
    for q in(31.8,41.1): S.path([((r(q)+.05)*math.cos(t),(r(q)+.05)*math.sin(t),q) for t in np.arange(120)/120*TAU],.055,8,closed=True)
    # anillo de propulsores de aterrizaje (toberas inclinadas hacia fuera)
    for k in range(18):
        a=k/18*TAU+.17; g=rotz(a); q=29.9; W.box(g@np.array([R+.02,0,q+.1]),(.34,1.02,1.25),g,bevel=.10); ax=nrm(g@np.array([.42,0,-.91]))
        for l in(-.24,.24): b=g@np.array([R+.10,l,q+.05]); D.path([b,b+ax*.18,b+ax*.52],.055,16,r2=.15)
    # faldon, motores
    B=Batch(); B.rev([(R-.05,.02),(R+.03,0),(R+.03,.24),(R-.02,.28)],160); B.rev([(R-.05,.02),(4.38,.1),(4.34,3.7)],100,flip=True); B.rev([(4.36,3.6),(3,3.5),(.001,3.45)],90,flip=True); B.out('hls_faldon',c,M['gun'],True,root)
    vac=V.raptor_meshes(bpy.data.collections['prototipos'],(M['next'],M['nint'],M['pow'],M['dark']),True)
    for j in range(3):
        a=math.pi/2+j/3*TAU; V.place_engine(f'H_motor_{j+1}',M['_sl'],c,root,(.98*math.cos(a),.98*math.sin(a),1.05),a); a+=math.pi/3; V.place_engine(f'H_motor_vac_{j+4}',vac,c,root,(2.85*math.cos(a),2.85*math.sin(a),.22),a)
    # seis patas: pierna principal, dos riostras, amortiguador y plato
    for k in range(0 if orbita else 6):
        a=az_el+math.pi/6+k*math.pi/3; g=rotz(a); q=lambda x,y,zz:g@np.array([x,y,zz]); f=q(7.45,0,-PATA+.30)
        W.beam(q(R-.15,0,5.0),q(6.55,0,-.9),.62,.46,bevel=.07); S.tube(q(6.50,0,-.80),f,.17,20); G.tube(q(6.60,0,-1.0),q(6.78,0,-1.34),.25,20)
        for l in(-1,1): S.tube(q(R-.1,l*1.15,1.0),q(6.50,l*.16,-.85),.10,14); S.tube(q(R-.05,l*.95,3.7),q(5.75,l*.2,1.0),.065,12)
        D.box(q(R+.06,0,5.05),(.34,1.0,.6),g,bevel=.08); G.rev([(.001,.14),(.34,.14),(.62,.05),(.90,-.10),(.96,-.20),(.93,-.27),(.001,-.27)],40,tuple(f-np.array([0,0,.02])))
    # esclusa: dos portones, balcon, rieles y ascensor
    g=rotz(az_el); q=lambda x,y,zz:g@np.array([x,y,zz]); zb=24.6
    for l in(-1.35,1.35):
        xs=np.linspace(l-1.05,l+1.05,12); pt=lambda y,zz,h:q(math.sqrt(R*R-y*y)+h,y,zz); D.add(np.concatenate([[pt(y,zb+.05,.02) for y in xs],[pt(y,zb+2.75,.02) for y in xs]]),[[i,i+1,i+13,i+12] for i in range(11)])
        W.path([pt(y,zb+.02,.03) for y in xs]+[pt(y,zb+2.78,.03) for y in xs[::-1]],.07,8,closed=True); L.box(pt(l,zb+3.05,.10),(.10,.9,.10),g)
    S.box(q(R+.85,0,zb-.10),(1.9,5.2,.10),g,bevel=.02)
    for y in np.linspace(-2.55,2.55,8): S.tube(q(R+1.78,y,zb),q(R+1.78,y,zb+1.15),.022,8)
    for h in(.55,1.15): S.tube(q(R+1.78,-2.55,zb+h),q(R+1.78,2.55,zb+h),.022,8); [S.tube(q(R,s_*2.55,zb+h),q(R+1.78,s_*2.55,zb+h),.022,8) for s_ in(-1,1)]
    for s_ in(-1,1):
        S.beam(q(R+.16,s_*.95,.9 if orbita else -PATA+.4),q(R+.16,s_*.95,zb+4.2),.10,.16); S.tube(q(R+.1,s_*2.2,zb-.1),q(R+.02,s_*2.2,zb-1.9),.04,8); S.tube(q(R+1.7,s_*2.2,zb-.1),q(R+.02,s_*2.2,zb-1.9),.04,8)
        for zz in np.arange(1.2 if orbita else -1.6,zb,1.83): S.box(q(R+.06,s_*.95,zz),(.18,.26,.12),g)
        W.beam(q(R-.2,s_*.95,zb+4.2),q(R+1.5,s_*.95,zb+4.2),.12,.20,bevel=.02)
    W.tube(q(R+1.1,-.95,zb+4.2),q(R+1.1,.95,zb+4.2),.16,18,caps=True)
    zj=(jaula if jaula is not None else .35)-(0. if orbita else PATA)
    S.box(q(R+1.05,0,zj),(1.65,2.1,.12),g,bevel=.02); S.box(q(R+1.05,0,zj+2.45),(1.65,2.1,.10),g,bevel=.02)
    for x in(R+.26,R+1.84):
        for y in(-1.02,1.02): S.beam(q(x,y,zj),q(x,y,zj+2.45),.07)
    for h in(.35,.7,1.1): [S.tube(q(x,-1.02,zj+h),q(x,1.02,zj+h),.018,8) for x in(R+1.84,)]; [S.tube(q(R+.26,y,zj+h),q(R+1.84,y,zj+h),.018,8) for y in(-1.02,1.02)]
    L.box(q(R+1.05,0,zj+2.36),(.9,.5,.05),g); [D.tube(q(R+1.05,y,zj+2.5),q(R+1.1,y,zb+4.1),.014,6) for y in(-.5,.5)]
    # ventanas grandes, RCS, antenas, escudo del puerto
    for zq,n2,hh in((39.0,9,.95),(37.1,5,.80)):
        for k in range(n2): a=az_el+(k-(n2-1)/2)*.235; ax=np.array([(r(zq+.5)-r(zq-.5)),0,1.]); ax/=np.linalg.norm(ax); g2=rotz(a); R3=np.stack([g2@np.cross([0,1,0],ax),g2@np.array([0,1,0]),g2@ax],1); Vn.box(Z(a,zq,.075),(.06,.72,hh),R3,bevel=.03); D.box(Z(a,zq,.045),(.06,.90,hh+.18),R3,bevel=.03)
    for k in range(4):
        a=az_el+.6+k*TAU/4; g2=rotz(a)
        for zq in(7.5,37.3): W.box(Z(a,zq,.10),(.34,.62,.62),g2,bevel=.08); [D.path([Z(a,zq,.22)+g2@np.array(o_)*.18,Z(a,zq,.22)+g2@np.array(o_)*.36],.045,12,r2=.10) for o_ in((1,0,0),(0,1.5,0),(0,-1.5,0),(.3,0,1.4),(.3,0,-1.4))]
    S.tube(Z(az_el+2.,40.,0),Z(az_el+2.,40.,1.5),.04,8); G.rev([(.02,0),(.45,.10),(.75,.30),(.74,.32),(.42,.13),(.02,.03)],32,tuple(Z(az_el+2.,40.,1.5)))
    W.rev([(.001,51.98-.0),(.55,51.90),(.78,51.5),(.80,51.3)],48); rng=np.random.default_rng(3)
    for k in range(90): a=rng.uniform(0,TAU); zq=rng.uniform(1,30); s_=rng.uniform(.08,.34,2); (W if rng.random()<.6 else S).box(Z(a,zq,.012),(.06,s_[0],s_[1]),rotz(a),bevel=.01)
    for s_ in(-1,1): a=az_el+s_*.62; L.box(Z(a,8.6,.16),(.16,.42,.20),rotz(a)); W.box(Z(a,8.78,.10),(.34,.52,.10),rotz(a))
    for B_,nm,mt in((S,'met','gun'),(D,'osc','dark'),(W,'bla','blanco'),(L,'luz','luz'),(G,'mli','oro'),(P_,'sol','solar'),(Vn,'ven','vent')): B_.out('hls_'+nm,c,M[mt],nm in('met','osc','bla','mli','sol'),root)
    return root
def nrm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
