"""Equipo junto a la nave lunar: vehiculo abierto de cuatro ruedas, paneles solares, antena, cajas y cables. Modelado desde cero, sin logos."""
from util import *; import luna
nr=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def mats():
    M={}; M['blanco']=simple('eq_blanco',(.62,.615,.60),.45,0,.0008,9,.18); M['gris']=simple('eq_gris',(.16,.165,.17),.5,.6,.0008,12,.2); M['metal']=simple('eq_metal',(.55,.55,.55),.30,1.,.0006,16,.2); M['goma']=simple('eq_malla',(.30,.29,.27),.55,.85,.004,60,.3); M['oro']=simple('mli',(.50,.33,.11),.32,1.,.02,26,.2); M['azul']=simple('eq_azul',(.05,.10,.22),.5,0,.001,14,.2)
    m,n,out=material('eq_solar'); p=n.obj(); x,y,z=n.sep(p); f=lambda v,k,w:n.m('LESS_THAN',n.m('ABSOLUTE',n.m('SUBTRACT',n.m('FRACT',n.m('DIVIDE',v,k)),.5)),.5-w); q=n.m('MULTIPLY',f(x,.16,.035),f(z,.16,.035)); principled(n,out,Base_Color=n.mix(q,(.25,.25,.26),(.010,.018,.055)),Roughness=.16,Coat_Weight=.8,Coat_Roughness=.05); M['solar']=m; return M
def coloca(o,x,y,rum): o.location=(x,y,float(luna.altura(np.array([x]),np.array([y]))[0])); o.rotation_euler[2]=rum; return o
def rover(c,M,x,y,rum):
    """Vehiculo de 3.1 m, frente hacia +Y local."""
    r=empty('ROVER',c); W,G,S,T,O_,A=(Batch() for _ in range(6)); rx=lambda a:np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
    G.box((0,0,.62),(1.25,2.9,.10),bevel=.03); [S.beam((s*.60,-1.45,.66),(s*.60,1.45,.66),.07,.09) for s in(-1,1)]; [S.beam((-.62,y_,.66),(.62,y_,.66),.06,.06) for y_ in(-1.4,-.5,.5,1.4)]
    for s in(-1,1):
        for y_ in(-1.15,1.15):
            c0=np.array([s*.98,y_,.42]); th=np.arange(40)/40*TAU; pr=[(.30,-.125),(.395,-.120),(.415,-.06),(.42,0),(.415,.06),(.395,.120),(.30,.125),(.285,0)]; U,F=revolve(pr+[pr[0]],40); U=np.stack([U[:,2],U[:,0],U[:,1]],1); T.add(U+c0,F)
            for a in th[::2]: d=np.array([0,math.cos(a),math.sin(a)]); e=np.array([0,-math.sin(a),math.cos(a)]); T.beam(c0+d*.424+np.array([-.11,0,0])+e*.02,c0+d*.424+np.array([.11,0,0])-e*.02,.035,.012)
            for a in np.arange(7)/7*TAU+.2: d=np.array([0,math.cos(a),math.sin(a)]); S.beam(c0+d*.07,c0+d*.31,.05,.02)
            S.path([c0-[.07,0,0],c0+[.07,0,0]],.085,20,caps=True); S.tube(c0-np.array([s*.06,0,0]),(s*.55,y_*.92,.66),.035,10); S.tube(c0+np.array([-s*.05,0,.10]),(s*.55,y_*.80,.80),.022,8)
            a=np.linspace(.35,math.pi-.35,14); R_=.52; q=[(s*.98+k*.19,y_+R_*math.cos(t),.42+R_*math.sin(t)) for t in a for k in(-1,1)]; W.add(q,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(13)])
    for s in(-1,1): x0=s*.36; W.box((x0,-.25,.92),(.50,.50,.07),bevel=.025); W.box((x0,-.50,1.25),(.50,.07,.62),rx(-.16),bevel=.025); [S.tube((x0+k*.22,-.45,.66),(x0+k*.22,-.45,.90),.018,8) for k in(-1,1)]; S.path([(x0-.20,.02,.92),(x0-.20,.35,.80),(x0+.20,.35,.80),(x0+.20,.02,.92)],.016,8)
    W.box((0,.55,.98),(.34,.10,.34),rx(.3),bevel=.02); G.box((0,.60,1.16),(.40,.06,.20),rx(.5),bevel=.015); S.tube((0,.1,.68),(0,.18,1.05),.018,8); G.box((0,.19,1.09),(.10,.05,.05),bevel=.01)
    S.tube((.48,1.30,.68),(.48,1.30,2.05),.022,10); G.box((.48,1.32,2.10),(.16,.20,.13),bevel=.02); A.path([(.48,1.42,2.10),(.48,1.45,2.10)],.045,16,caps=True)
    S.tube((-.48,1.30,.68),(-.48,1.30,2.15),.020,10); D=np.array([-.48,1.30,2.2]); ax=nr([.15,.45,.9]); pr=[(.02,0),(.20,.03),(.36,.10),(.47,.18),(.465,.19),(.34,.115),(.02,.02)]; U,F=revolve(pr,36); b=nr(np.cross(ax,[1,0,0])); e=np.cross(b,ax); O_.add(D+U[:,:1]*e+U[:,1:2]*b+U[:,2:3]*ax,F); S.tube(D+ax*.02,D+ax*.36,.010,6)
    W.box((0,-1.02,.94),(1.10,.62,.44),bevel=.03); [G.box((k*.30,-1.02,1.20),(.38,.46,.10),bevel=.02) for k in(-1,1)]; O_.box((0,-1.36,.92),(1.0,.05,.34),bevel=.01); [S.tube((k*.55,-1.38,.7),(k*.55,-1.38,1.5),.014,8) for k in(-1,1)]; G.box((.0,1.47,.78),(.9,.06,.16),bevel=.02); [A.path([(k*.34,1.50,.80),(k*.34,1.515,.80)],.055,18,caps=True) for k in(-1,1)]
    for B,n,m,s in((W,'bl','blanco',0),(G,'gr','gris',0),(S,'me','metal',1),(T,'ru','goma',1),(O_,'or','oro',1),(A,'op','azul',1)): B.out('rover_'+n,c,M[m],bool(s),r)
    return coloca(r,x,y,rum)
def paneles(c,M,x,y,rum,k=1.):
    """Mastil con dos alas de paneles solares verticales."""
    r=empty('PANEL',c); P,S,W=(Batch() for _ in range(3)); S.tube((0,0,0),(0,0,4.6*k),.05,12); [S.tube((0,0,1.0),(1.0*math.cos(a),1.0*math.sin(a),.02),.03,8) for a in np.arange(3)/3*TAU+.4]; [S.rev([(.001,.03),(.16,.03),(.18,0)],20,(1.0*math.cos(a),1.0*math.sin(a),0)) for a in np.arange(3)/3*TAU+.4]
    for s in(-1,1):
        for j in range(3): P.box((s*.75,0,1.55+j*1.18),(1.28,.03,1.12)); W.box((s*.75,.025,1.55+j*1.18),(1.34,.02,1.16),bevel=.005)
        S.beam((s*.08,.04,1.0),(s*.08,.04,4.5),.04)
    W.box((0,.12,.75),(.45,.35,.5),bevel=.03); P.out('panel_p',c,M['solar'],False,r); S.out('panel_s',c,M['metal'],True,r); W.out('panel_w',c,M['blanco'],False,r); return coloca(r,x,y,rum)
def antena(c,M,x,y,rum):
    r=empty('ANTENA',c); S,O_,W=(Batch() for _ in range(3)); [S.tube((0,0,1.5),(.75*math.cos(a),.75*math.sin(a),.02),.025,8) for a in np.arange(3)/3*TAU]; S.tube((0,0,1.4),(0,0,1.95),.05,12); ax=nr([.1,-.55,.83]); b=nr(np.cross(ax,[1,0,0])); e=np.cross(b,ax); U,F=revolve([(.02,0),(.35,.05),(.62,.17),(.80,.31),(.79,.325),(.60,.19),(.02,.02)],44); O_.add(np.array([0,0,2.05])+U[:,:1]*e+U[:,1:2]*b+U[:,2:3]*ax,F); f=np.array([0,0,2.05])+ax*.62
    for a in np.arange(3)/3*TAU: S.tube(np.array([0,0,2.05])+ax*.20+e*.65*math.cos(a)+b*.65*math.sin(a),f,.010,6)
    W.box(f,(.10,.10,.12),bevel=.02); W.box((.0,.18,1.1),(.34,.24,.30),bevel=.02); S.out('ant_s',c,M['metal'],True,r); O_.out('ant_d',c,M['blanco'],True,r); W.out('ant_w',c,M['gris'],False,r); return coloca(r,x,y,rum)
def cajas(c,M,x,y,rum,seed=0):
    g=np.random.default_rng(seed); r=empty(f'CAJAS{seed}',c); W,G,S,O_=(Batch() for _ in range(4))
    for px,py,z,s in((0,0,.40,(1.2,.8,.72)),(1.25,.25,.34,(.9,.7,.60)),(.25,.05,1.05,(.8,.6,.50)),(-1.2,.3,.28,(.75,.75,.50))):
        a=rotz(g.normal(0,.18)); (W if g.random()<.7 else O_).box((px,py,z),s,a,bevel=.035); [G.box(np.array([px,py,z])+a@np.array([k*s[0]*.28,0,0]),(.05,s[1]+.03,s[2]+.03),a,bevel=.006) for k in(-1,1)]; [S.path([np.array([px,py,z])+a@np.array([k*.12,-s[1]/2-.04,.05]) for k in(-1,1)],.014,8)]; [G.box(np.array([px,py,z-s[2]/2-.03])+a@np.array([i*s[0]*.4,j*s[1]*.35,0]),(.10,.10,.08),a) for i in(-1,1) for j in(-1,1)]
    W.out(f'caj_w{seed}',c,M['blanco'],False,r); G.out(f'caj_g{seed}',c,M['gris'],False,r); S.out(f'caj_s{seed}',c,M['metal'],True,r); O_.out(f'caj_o{seed}',c,M['azul'],False,r); return coloca(r,x,y,rum)
def cable(c,M,P,r=.018):
    B=Batch(); P=np.asarray(P,float); t=np.linspace(0,1,len(P)); u=np.linspace(0,1,90); x=np.interp(u,t,P[:,0])+.25*np.sin(u*17)*np.sin(u*math.pi); y=np.interp(u,t,P[:,1])+.22*np.sin(u*13+1)*np.sin(u*math.pi); z=luna.altura(x,y)+r*.6; B.path(np.stack([x,y,z],1),r,8); return B.out('cable_eq',c,M['gris'],True)
def montar(c):
    """Base completa alrededor de la nave (en el origen)."""
    M=mats(); rover(c,M,9.6,-20.5,2.30); paneles(c,M,-13.5,-9.,-.35); paneles(c,M,-17.5,-5.,-.35); antena(c,M,14.5,-9.5,.5); cajas(c,M,5.4,-12.2,.3,1); cajas(c,M,-7.8,-11.5,-.5,2); cable(c,M,[(-13.3,-8.8),(-10,-8),(-7.2,-3.5)]); cable(c,M,[(14.3,-9.3),(10,-7.),(7.3,-2.2)])
