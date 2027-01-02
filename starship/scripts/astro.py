"""Astronauta modelado desde cero: traje blanco moderno, casco con visor dorado, mochila. Sin parches ni logos."""
from util import *
def mats():
    M={}
    m,n,out=material('traje'); p=n.obj(); g=n.noise(p,2.2,5,.6); w=n.noise(n.vm('MULTIPLY',p,(1,1,1.9)),6.,3,.48,1.1); w2=n.noise(n.vm('MULTIPLY',p,(1,1,1.6)),15.,3,.5,.9); f=n.noise(p,420.,2,.5); x,y,z=n.sep(p)
    l=n.m('ADD',.70,n.m('MULTIPLY',n.m('SUBTRACT',g,.5),.14)); d=n.m('MULTIPLY',n.ss(z,.95,.05),n.ss(n.noise(p,7,5,.65),.28,.66)); c=n.mix(n.m('MULTIPLY',d,.80),n.new('ShaderNodeCombineColor',{0:l,1:n.m('MULTIPLY',l,.985),2:n.m('MULTIPLY',l,.95)}).outputs[0],(.19,.185,.18))
    h=n.m('ADD',n.m('MULTIPLY',w,1.),n.m('ADD',n.m('MULTIPLY',w2,.30),n.m('MULTIPLY',f,.02))); principled(n,out,Base_Color=c,Roughness=.86,Sheen_Weight=.15,Normal=n.bump(h,.034)); M['traje']=m
    m,n,out=material('visor'); principled(n,out,Base_Color=(.95,.60,.20),Metallic=1.,Roughness=.035); M['visor']=m
    M['duro']=simple('traje_duro',(.66,.655,.64),.38,0,.001,14,.10); M['gris']=simple('traje_gris',(.20,.205,.215),.62,0,.003,40,.15); M['suela']=simple('suela',(.055,.058,.062),.8,0,.004,30,.2); M['metal']=simple('traje_metal',(.55,.55,.56),.28,1.,.001,20,.1); return M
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
        u,w=ph if isinstance(ph,tuple) else (1.,0.); q.update(hom=[(.16,.24),(.16+2.19*u,.24+.18*u+.10*w*u)],cod=[.5,.5+.05*u+.26*w*u],inc=.0,cab=-.12*u,gir=.10*w*u)
    return q
def build(name,c,M,kind='pie',ph=0.,vox=.011):
    """Devuelve un vacio con el astronauta de pie en z=0 mirando a +Y (unos 1.95 m con casco)."""
    q=pose(kind,ph); root=empty(name,c); S,G,H,So,Me,Gl=(Batch() for _ in range(6)); hip=np.array([0,0,.96]); T=rx(-q['inc']); tr=lambda p:hip+T@np.asarray(p,float); lo=1e9; pies=[]
    for i,s in enumerate((-1,1)):
        fl,ab=q['cad'][i]; kn=q['rod'][i]; h=hip+np.array([s*.118,0,-.02]); d1=rx(fl)@ry(s*-ab)@np.array([0,0,-1.]); k=h+d1*.43; d2=rx(fl-kn)@ry(s*-ab*.6)@np.array([0,0,-1.]); a=k+d2*.40; pies.append((a,fl-kn)); lo=min(lo,a[2])
        caps(S,h,k,.128,.108); caps(S,k,a,.106,.098); elip(S,k,(.118,.120,.105)); [caps(S,h+d1*t-np.array([.0,0,0]),h+d1*(t+.01),.131-.02*t,.131-.02*t) for t in(.10,.20,.30)]; [caps(S,k+d2*t,k+d2*(t+.01),.112,.112) for t in(.10,.20)]
        elip(G,k+np.array([0,.055,0])@rx(0),(.082,.075,.10))
        R=rx((fl-kn)*(.12 if fl-kn>-.25 else .55)); cb=a+np.array([0,.045,-.075]); S.box(cb+np.array([0,-.01,.05]),(.165,.20,.17),R,bevel=.06); Gl.box(cb+R@np.array([0,.015,-.01]),(.155,.315,.12),R,bevel=.055); So.box(cb+R@np.array([0,.018,-.075]),(.165,.335,.045),R,bevel=.018)
    elip(S,tr((0,0,.04)),(.205,.165,.16),T); elip(S,tr((0,.01,.22)),(.215,.175,.20),T); elip(S,tr((0,.0,.42)),(.235,.175,.17),T); H.box(tr((0,.03,.37)),(.40,.30,.34),T,bevel=.11)
    for i,s in enumerate((-1,1)):
        fl,ab=q['hom'][i]; e_=q['cod'][i]; sh=tr((s*.235,0,.47)); d1=T@rx(fl)@ry(s*-ab)@np.array([0,0,-1.]); el=sh+d1*.285; d2=T@rx(fl+e_)@ry(s*(-ab*.25+.10))@np.array([0,0,-1.]); w=el+d2*.255
        elip(S,sh,(.125,.125,.125)); caps(S,sh,el,.098,.084); caps(S,el,w,.084,.070); elip(S,el,(.094,.094,.094)); [caps(S,sh+d1*t,sh+d1*(t+.01),.101,.101) for t in(.09,.17)]; [caps(S,el+d2*t,el+d2*(t+.01),.088-.05*t,.088-.05*t) for t in(.08,.15)]
        Me.path([w-d2*.012,w+d2*.022],.078,26,caps=True); sd=nr(np.cross(d2,[0,0,1.])) if abs(d2[2])<.95 else np.array([0,1.,0]); pl=w+d2*.075; elip(Gl,pl,(.052,.052,.060)); up=nr(np.cross(sd,d2))
        for j in range(4): o=sd*(j-1.5)*.026; k1=pl+d2*.045+o; k2=k1+d2*.040+up*.008; caps(Gl,pl+o*.9,k1,.018,.017,10); caps(Gl,k1,k2+d2*.012+up*.02,.017,.015,10)
        caps(Gl,pl+sd*.040,pl+sd*.062+d2*.040+up*.022,.019,.016,10)
    # cuello y casco
    Hc=tr((0,.015,.73)); Rh=T@rx(-q['cab'])@rotz(q['gir']); Me.rev([(.150,-.03),(.168,-.02),(.172,.0),(.168,.02),(.150,.03)],40,tuple(tr((0,.01,.575))))
    Hs=Batch(); elip(Hs,Hc,(.172,.185,.180),Rh,40); V_=Batch(); th=np.linspace(-1.22,1.22,30); ph_=np.linspace(-.62,.66,18); VV=[Hc+Rh@np.array([.178*math.sin(a)*math.cos(b),.196*math.cos(a)*math.cos(b),.186*math.sin(b)]) for b in ph_ for a in th]; V_.add(VV,[[i*30+k,i*30+k+1,(i+1)*30+k+1,(i+1)*30+k] for i in range(17) for k in range(29)])
    rim=[Hc+Rh@np.array([.183*math.sin(a)*math.cos(b),.199*math.cos(a)*math.cos(b),.190*math.sin(b)]) for a,b in [(x,-.62) for x in th]+[(1.22,y) for y in ph_]+[(x,.66) for x in th[::-1]]+[(-1.22,y) for y in ph_[::-1]]]; H.path(rim,.013,8,closed=True)
    for s in(-1,1): H.box(Hc+Rh@np.array([s*.178,.02,.085]),(.055,.10,.06),Rh,bevel=.015); Me.path([Hc+Rh@np.array([s*.178,.07,.085]),Hc+Rh@np.array([s*.178,.078,.085])],.020,14,caps=True)
    # mochila y pecho
    bx=lambda p,s_,B=H,b=.03:B.box(tr(p),s_,T,bevel=b); bx((0,-.275,.40),(.50,.215,.66),b=.055); bx((0,-.255,.765),(.40,.17,.10),b=.035); bx((0,-.392,.42),(.38,.03,.44),b=.012); bx((0,-.290,.055),(.42,.17,.10),b=.03)
    for s in(-1,1): bx((s*.262,-.27,.42),(.03,.14,.40),G,.01); Me.path([tr((s*.12,-.400,.20)),tr((s*.12,-.412,.20))],.030,16,caps=True); G.path([tr(p) for p in((s*.20,-.18,.60),(s*.255,-.05,.56),(s*.22,.12,.47),(s*.12,.195,.37))],.018,10)
    bx((0,.205,.33),(.25,.10,.17),G,.02); bx((0,.262,.36),(.18,.02,.07),H,.006); [Me.path([tr((x,.255,.285)),tr((x,.275,.285))],.013,12,caps=True) for x in(-.07,-.025,.025,.07)]
    G.path([tr(p) for p in((0,-.40,.62),(.03,-.43,.50),(.0,-.43,.34),(-.05,-.41,.22))],.012,8); S.rev([(.19,-.03),(.215,0),(.19,.03)],40,tuple(tr((0,.0,.0))))
    o=S.out(name+'_traje',c,M['traje'],True,root); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; m=o.modifiers.new('s','SMOOTH'); m.iterations=7; m.factor=.5
    gl=Gl.out(name+'_guante',c,M['gris'],True,root); m=gl.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.006; m.use_smooth_shade=True; m=gl.modifiers.new('s','SMOOTH'); m.iterations=4
    G.out(name+'_gris',c,M['gris'],True,root); H.out(name+'_duro',c,M['duro'],True,root); Hs.out(name+'_casco',c,M['duro'],True,root); V_.out(name+'_visor',c,M['visor'],True,root); So.out(name+'_suela',c,M['suela'],True,root); Me.out(name+'_metal',c,M['metal'],True,root)
    zmin=min(float((np.concatenate(So.V)[:,2]).min()),1e9); k=empty(name+'_raiz',c); root.parent=k; root.location=(0,0,-zmin+q['z']); return k
