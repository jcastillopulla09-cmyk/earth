"""Astronauta modelado desde cero: traje blanco moderno, casco con visor dorado, mochila. Sin parches ni logos."""
from util import *
def mats():
    M={}
    def tela(nm,base,suc=.80,rel=.0012):
        m,n,out=material(nm); at=n.new('ShaderNodeAttribute',attribute_name='rest',attribute_type='GEOMETRY'); p=at.outputs['Vector']; x,y,z=n.sep(p); g=n.noise(p,3.2,5,.6); f=n.noise(p,26.,4,.6); l=n.m('ADD',1.,n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',g,.5),.20),n.m('MULTIPLY',n.m('SUBTRACT',f,.5),.10)))
        cst=n.m('MAXIMUM',*[n.ss(n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',v,k)),.5)),.5-.0035/k,.5-.0012/k) for v,k in((z,.232),(n.m('ARCTAN2',y,x),1.57))])      # costuras
        d=n.m('MULTIPLY',n.ss(z,.78,.02),n.ss(n.noise(p,8,6,.68),.26,.64)); hu=n.ss(n.new('ShaderNodeNewGeometry').outputs['Pointiness'],.47,.40); c=n.mix(1,base,n.new('ShaderNodeCombineColor',{0:l,1:l,2:l}).outputs[0],'MULTIPLY'); zr=n.ss(n.attr('z_ref'),-.0012,.0012); zj=n.ss(n.attr('z_rojo'),-.0012,.0012); c=n.mix(zr,c,n.mix(1,(.105,.108,.115),n.new('ShaderNodeCombineColor',{0:l,1:l,2:l}).outputs[0],'MULTIPLY')) if nm=='traje' else c; c=n.mix(zj,c,(.42,.022,.018)) if nm=='traje' else c; c=n.mix(n.m('MULTIPLY',hu,.45),c,(.30,.29,.27)); c=n.mix(n.m('MULTIPLY',d,suc),c,(.155,.150,.143)); c=n.mix(n.m('MULTIPLY',cst,.35),c,(.22,.215,.205))
        h=n.m('ADD',n.m('MULTIPLY',n.noise(n.vm('MULTIPLY',p,(1,1,2.1)),22.,4,.55,1.4),.0045),n.m('MULTIPLY',cst,-.0016)); principled(n,out,Base_Color=c,Roughness=.84,Sheen_Weight=.22,Normal=n.bump(h,1.)); return m
    M['traje']=tela('traje',(.72,.705,.67)); M['guante']=tela('traje_guante',(.60,.59,.565),.5); M['refuerzo']=tela('traje_refuerzo',(.105,.108,.115),.45); M['rojo']=tela('traje_rojo',(.40,.022,.018),.5); M['bota']=simple('traje_bota',(.50,.49,.47),.78,0,.0006,40,.30)
    m,n,out=material('visor'); principled(n,out,Base_Color=(.93,.66,.30),Metallic=1.,Roughness=.045); M['visor']=m
    M['duro']=simple('traje_duro',(.66,.655,.64),.38,0,.001,14,.10); M['gris']=simple('traje_gris',(.20,.205,.215),.62,0,.003,40,.15); M['suela']=simple('suela',(.30,.33,.37),.8,0,.004,30,.2); M['metal']=simple('traje_metal',(.55,.55,.56),.28,1.,.001,20,.1); return M
def nr(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def caps(B,a,b,r0,r1,n=20):
    """Capsula conica cerrada."""
    a,b=np.asarray(a,float),np.asarray(b,float); d=nr(b-a); L=np.linalg.norm(b-a); up=np.array([0,1.,0]) if abs(d[1])<.9 else np.array([1.,0,0]); u=nr(np.cross(up,d)); w=np.cross(d,u); pr=[(r0*math.sin(t),-r0*math.cos(t)) for t in np.linspace(.02,math.pi/2,7)]+[(r1*math.cos(t),L+r1*math.sin(t)) for t in np.linspace(0,math.pi/2-.02,7)]; V,F=revolve(pr,n); B.add(a+V[:,:1]*u+V[:,1:2]*w+V[:,2:3]*d,F)
def elip(B,c,s,R=None,n=28):
    V,F=revolve([(math.sin(t),-math.cos(t)) for t in np.linspace(.01,math.pi-.01,18)],n); V=V*np.asarray(s); V=V if R is None else V@np.asarray(R).T; B.add(V+np.asarray(c),F)
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def pose(kind='pie',ph=0.):
    """Mira hacia +Y. Devuelve articulaciones. ph: fase del paso lunar 0..1."""
    q=dict(cad=[(.02,.06),(-.10,.10)],rod=[.10,.14],hom=[(.18,.20),(.22,.20)],cod=[.55,.62],inc=.06,z=0.,cab=0.,gir=0.)   # cadera (flexion, abduccion), rodilla, hombro, codo, inclinacion del torso
    if kind=='mira': q.update(hom=[(.10,.26),(.06,.24)],cod=[.38,.42],inc=-.04,cab=-.30)
    if kind=='paso':
        s=math.sin(2*math.pi*ph); c=math.cos(2*math.pi*ph); q.update(cad=[(.38*s+.10,.05),(-.38*s+.10,.05)],rod=[.22+.48*max(0,c),.22+.48*max(0,-c)],hom=[(-.34*s+.20,.24),(.34*s+.20,.24)],cod=[.62,.62],inc=.15,z=.035*abs(c)+.01)
    if kind=='senal':
        u,w=ph if isinstance(ph,tuple) else (1.,0.); q.update(tw=(0,1.35*u),hom=[(.16,.24),(.16+2.19*u,.24+.18*u+.10*w*u)],cod=[.5,.5+.05*u+.26*w*u],inc=.0,cab=-.12*u,gir=.10*w*u)
    return q
def bota(B,Su,to,Rp,s,alto=.155):
    """Bota lunar por secciones, con cana ancha y suela clara con tacos."""
    Y=np.array([-.118,-.112,-.090,-.050,0.,.05,.095,.135,.170,.196,.206]); An=np.array([.030,.050,.062,.066,.065,.066,.070,.071,.064,.046,.022]); Al=np.array([.060,.110,.150,.165,.160,.135,.108,.092,.078,.060,.040]); n=28; th=np.arange(n)/n*TAU; V=[]; z0=-.088
    for y,a,h in zip(Y,An,Al): c,d=np.cos(th),np.sin(th); x=np.sign(c)*abs(c)**.72*a; z=np.where(d>0,np.abs(d)**.80*h,-np.abs(d)**.30*.018); V.append(np.stack([x+s*.012*(y>.05)*(y-.05)/.15,np.full(n,y),z0+.02+z],-1))
    V=np.array(V); F=[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(len(Y)-1) for k in range(n)]; B.add(to+V.reshape(-1,3)@Rp.T,F)
    for i,g in((0,1),(len(Y)-1,0)): q=V[i]; c=q.mean(0); B.add(to+np.concatenate([q,[c]])@Rp.T,[[k,(k+1)%n,n] if g==0 else [(k+1)%n,k,n] for k in range(n)])
    o=np.array([[x,y] for y,x in zip(Y,An+.006)]+[[-x,y] for y,x in zip(Y[::-1],An[::-1]+.006)]); o[:,0]+=s*.012*np.clip((o[:,1]-.05)/.15,0,1); m=len(o); W=np.concatenate([np.c_[o*[1,1.02],np.full(m,z)] for z in(z0+.022,z0-.012,z0-.030)]); W[2*m:,:2]*=.97; Su.add(to+W@Rp.T,[[i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k][::-1] for i in range(2) for k in range(m)]); Su.add(to+np.concatenate([W[2*m:],[W[2*m:].mean(0)]])@Rp.T,[[k,(k+1)%m,m] for k in range(m)])
def build(name,c,M,kind='pie',ph=0.,vox=.011,rojo=False):
    """Astronauta sobre malla humana real, de pie en z=0 mirando a +Y (unos 1.95 m con casco)."""
    import humano as HU
    q=pose(kind,ph); root=empty(name,c); S,G,H,So,Me,Gl,Rj=(Batch() for _ in range(7)); P,F,zf,V0,X=HU.cuerpo(q); T=X['T']; hip=X['pel']; ZT=1.085; tr=lambda p:hip+T@(np.asarray(p,float)*[1,1,ZT]); K=HU.K
    # zonas de color por cara en coordenadas de reposo
    x,y,z=V0.T; ax=abs(x); J=HU.J; hom=HU.base()['C'][:,0]; ej=HU.nr(J['mun']-J['hom']); sa=(np.stack([ax,y,z],-1)-J['hom'])@ej; N0=HU.normales(V0,F); nx=N0[:,0]*np.sign(x); ny=N0[:,1]; mn=lambda *a_:np.minimum.reduce(a_); br=(hom-.6)*.3; pi=(.3-hom)*.3; bd=lambda v,a_,b_:np.minimum(v-a_,b_-v); esq=(J['cod']-J['hom'])@ej
    ref=np.maximum(mn(pi,.095-abs(z-J['rod'][2]-.01),(ny-.35)*.10),mn(br,.085-abs(sa-esq),(-ny-.25)*.10)); roj=np.maximum.reduce([mn(pi,bd(z,.215*K,.370*K),(nx-.93)*.35),mn(br,bd(sa,.350,.450),(nx-.86)*.25),mn(br,bd(sa,.108,.140)),mn(pi,bd(z,.655*K,.685*K))]) if rojo else np.full(len(x),-1.); mat=np.where(zf==1,1,0)
    vivo=zf!=2; u,inv=np.unique(F[vivo],return_inverse=True); o=mesh(name+'_traje',P[u],inv.reshape(-1,4),c,M['traje'],True,root,sharp=None); [o.data.materials.append(M[k]) for k in('guante',)]; o.data.polygons.foreach_set('material_index',mat[vivo].astype(np.int32)); at=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',V0[u].astype(np.float32).ravel()); [o.data.attributes.new(k_,'FLOAT','POINT').data.foreach_set('value',v_[u].astype(np.float32)) for k_,v_ in(('z_ref',ref),('z_rojo',roj))]; m=o.modifiers.new('s','SUBSURF'); m.levels=0; m.render_levels=1
    for i,s in enumerate((-1,1)):
        A=X[s]; to=A['tob']; bota(Gl,So,to,A['Rp'],s); sh_=-A['e2']; Gl.path([to+sh_*.02,to+sh_*.075,to+sh_*.085],.083,30,r2=.092); G.path([to+sh_*.088,to+sh_*.100],.094,30)
        w=A['mun']; d2=A['d2']; Me.path([w-d2*.030,w-d2*.026,w+d2*.002,w+d2*.006],.050,30,caps=True); Gl.path([w+d2*.004,w+d2*.030],.047,26,r2=.043);
        H.box(A['cad']+A['Rr']@np.array([s*.128,.045,-.20]),(.030,.11,.14),A['Rr']@rotz(s*.30),bevel=.013)                                            # bolsillo
    # cuello y casco
    Hc=tr((0,.015,.73)); Rh=T@rx(-q['cab'])@rotz(q['gir']); Me.rev([(.150,-.03),(.168,-.02),(.172,.0),(.168,.02),(.150,.03)],40,tuple(tr((0,.01,.575))))
    Hs=Batch(); elip(Hs,Hc,(.172,.185,.180),Rh,40); V_=Batch(); th=np.linspace(-1.22,1.22,30); ph_=np.linspace(-.62,.66,18); VV=[Hc+Rh@np.array([.178*math.sin(a)*math.cos(b),.196*math.cos(a)*math.cos(b),.186*math.sin(b)]) for b in ph_ for a in th]; V_.add(VV,[[i*30+k,i*30+k+1,(i+1)*30+k+1,(i+1)*30+k] for i in range(17) for k in range(29)])
    rim=[Hc+Rh@np.array([.183*math.sin(a)*math.cos(b),.199*math.cos(a)*math.cos(b),.190*math.sin(b)]) for a,b in [(x,-.62) for x in th]+[(1.22,y) for y in ph_]+[(x,.66) for x in th[::-1]]+[(-1.22,y) for y in ph_[::-1]]]; H.path(rim,.013,8,closed=True)
    for s in(-1,1): H.box(Hc+Rh@np.array([s*.178,.02,.085]),(.055,.10,.06),Rh,bevel=.015); Me.path([Hc+Rh@np.array([s*.178,.07,.085]),Hc+Rh@np.array([s*.178,.078,.085])],.020,14,caps=True)
    # mochila y pecho
    bx=lambda p,s_,B=H,b=.03:B.box(tr(p),s_,T,bevel=b); bx((0,-.275,.40),(.50,.215,.66),b=.055); bx((0,-.255,.765),(.40,.17,.10),b=.035); bx((0,-.392,.42),(.38,.03,.44),b=.012); bx((0,-.290,.055),(.42,.17,.10),b=.03)
    for s in(-1,1): bx((s*.262,-.27,.42),(.03,.14,.40),G,.01); Me.path([tr((s*.12,-.400,.20)),tr((s*.12,-.412,.20))],.030,16,caps=True); G.path([tr(p) for p in((s*.20,-.18,.60),(s*.255,-.05,.56),(s*.22,.12,.47),(s*.12,.195,.37))],.0125,12)
    bx((0,.205,.33),(.25,.10,.17),G,.02); bx((0,.262,.36),(.18,.02,.07),H,.006); [Me.path([tr((x,.255,.285)),tr((x,.275,.285))],.013,12,caps=True) for x in(-.07,-.025,.025,.07)]
    [Rj.box(tr(p),s_,T,bevel=.004) for p,s_ in(((0,-.409,.44),(.035,.006,.42)),((.13,.262,.255),(.10,.006,.022)),((0,-.255,.818),(.05,.172,.008)))] if rojo else None
    S.out(name+'_cinta',c,M['refuerzo'],True,root); Rj.out(name+'_rojo',c,M['rojo'],True,root)
    Gl.out(name+'_bota',c,M['bota'],True,root); G.out(name+'_gris',c,M['refuerzo'],True,root); hd=H.out(name+'_duro',c,M['duro'],True,root); rm=hd.modifiers.new('r','REMESH'); rm.mode='VOXEL'; rm.voxel_size=.0065; rm.use_smooth_shade=True; sm=hd.modifiers.new('s','SMOOTH'); sm.iterations=6; sm.factor=.5; Hs.out(name+'_casco',c,M['duro'],True,root); V_.out(name+'_visor',c,M['visor'],True,root); So.out(name+'_suela',c,M['suela'],True,root,sharp=50); Me.out(name+'_metal',c,M['metal'],True,root)
    zmin=float(np.concatenate(So.V)[:,2].min()); k=empty(name+'_raiz',c); root.parent=k; root.location=(0,0,-zmin+q['z']); return k
