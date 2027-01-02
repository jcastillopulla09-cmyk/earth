"""Segunda Starship y equipo de acople en sotavento (-X): cuatro carenados con sonda o embudo, sensores, placas de trasvase y luces."""
from util import *; import vehicle as V
R=V.R; ZA=(11.6,27.4); YA=1.75; HUE=.98                 # alturas, separacion lateral y vuelo del carenado sobre el casco
def nr(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def mats(M):
    M['caja']=simple('acople_caja',(.42,.415,.405),.34,.92,.006,5,.22); M['tapa']=simple('acople_tapa',(.27,.27,.272),.44,.85,.004,8,.25); M['cable']=simple('acople_cable',(.060,.060,.064),.55,.0,.002,30,.2); M['negro']=simple('acople_negro',(.018,.019,.021),.62,.1,.002,16,.2); M['cono']=simple('acople_cono',(.40,.39,.37),.30,1.,.003,9,.14)
    M['mli2']=simple('acople_mli',(.52,.36,.13),.30,1.,.03,18,.2); M['junta']=simple('acople_junta',(.32,.045,.02),.55,0,.001,20,.15)
    for nm,c_,e in(('lamp',(1,.94,.84),60.),('rojo',(1,.05,.02),18.),('verde',(.08,1,.25),9.),('ambar',(1,.45,.06),12.)): m,n,out=material('acople_'+nm); n.set(out.inputs[0],n.new('ShaderNodeEmission',{0:c_,1:e})); M[nm]=m
    m,n,out=material('acople_lente'); principled(n,out,Base_Color=(.01,.012,.03),Roughness=.03,Coat_Weight=1.,Coat_Tint=(.5,.4,1.)); M['lente']=m
    m,n,out=material('escarcha_ac'); p=n.obj(); a=n.noise(p,6,7,.7); principled(n,out,Base_Color=(.86,.89,.93),Roughness=.7,Subsurface_Weight=.2,Normal=n.bump(a,.03)); M['hielo']=m
def copia(root,c,nombre='SHIP2'):
    """Copia enlazada de la nave (comparte mallas)."""
    mp={}; r=None
    for o in [root,*root.children_recursive]: q=o.copy(); c.objects.link(q); mp[o]=q
    for o,q in mp.items():
        if o.parent in mp: q.parent=mp[o.parent]; q.matrix_parent_inverse=o.matrix_parent_inverse.copy()
    mp[root].name=nombre; return mp[root]
def equipo(nm,M,c,root,sonda):
    """sonda=True: brazos retractiles; False: embudos receptores. Devuelve el vacio que mueve las sondas."""
    C_,N_,K,L,Rj,Gr,Am,Ln,G,J,S_,Ic,Tp,Cb=(Batch() for _ in range(14)); mov=empty(nm+'_sondas',c,root); xf=-(R+HUE)          # cara de los carenados
    for z in ZA:
        for sy in(-1,1):
            y=sy*YA; xs=-math.sqrt(R*R-(abs(y)+.55)**2)+.05
            # carenado: tronco de piramide entre casco y cara
            q=np.array([[xs,y-.70,z-1.05],[xs,y+.70,z-1.05],[xs,y+.70,z+1.05],[xs,y-.70,z+1.05],[xf+.16,y-.55,z-.70],[xf+.16,y+.55,z-.70],[xf+.16,y+.55,z+.70],[xf+.16,y-.55,z+.70]]); C_.add(q,[[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
            for a_,b_ in((4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)): C_.tube(q[a_],q[b_],.022,8)
            f2=np.array([[xf+.16,y-.55,z-.70],[xf+.16,y+.55,z-.70],[xf+.16,y+.55,z+.70],[xf+.16,y-.55,z+.70],[xf,y-.50,z-.56],[xf,y+.50,z-.56],[xf,y+.50,z+.56],[xf,y-.50,z+.56]]); Tp.add(f2,[[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
            for ia,ib,ic,id_ in((0,3,7,4),(1,2,6,5),(3,2,6,7),(0,1,5,4)):      # tapas, costillas y tornillos en las cuatro caras
                e0,e1,e2,e3=q[ia],q[ib],q[ic],q[id_]; U_=lambda u,v:(e0*(1-u)+e1*u)*(1-v)+(e3*(1-u)+e2*u)*v; n_=nr(np.cross(e1-e0,e3-e0)); n_=n_ if n_@(U_(.5,.5)-np.array([xs,y,z]))>0 else -n_
                a_,b_=(.14,.48) if ia!=1 else (.30,.86); w4=[U_(a_,.20),U_(b_,.20),U_(b_,.80),U_(a_,.80)]; Tp.add([w+n_*.022 for w in w4]+list(w4),[[0,1,2,3],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
                for u,v in [(a_+.03+k*(b_-a_-.06)/4,w) for k in range(5) for w in(.235,.765)]: p_=U_(u,v); G.path([p_+n_*.015,p_+n_*.036],.013,8,caps=True)
                for u in(.60,.72,.84) if ia!=1 else (.1,.2): C_.beam(U_(u,.06)+n_*.012,U_(u,.94)+n_*.012,.035,.045)
                for k in range(13): p_=U_(.03+.94*k/12,.045); G.path([p_-n_*.005,p_+n_*.020],.012,8,caps=True); p_=U_(.03+.94*k/12,.955); G.path([p_-n_*.005,p_+n_*.020],.012,8,caps=True)
            bs=np.array([[xs+.02,y-.86,z-1.24],[xs+.02,y+.86,z-1.24],[xs+.02,y+.86,z+1.24],[xs+.02,y-.86,z+1.24],[xs-.15,y-.72,z-1.07],[xs-.15,y+.72,z-1.07],[xs-.15,y+.72,z+1.07],[xs-.15,y-.72,z+1.07]]); S_.add(bs,[[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
            cir=lambda r_,x,n=56:[(x,y+r_*math.cos(t),z+r_*math.sin(t)) for t in np.arange(n)/n*TAU]
            def rev(B,pr,n=56,flip=False):
                U,F=revolve(pr,n); U=np.stack([-U[:,2],U[:,0],U[:,1]],1); B.add(U+np.array([0,y,z]),F[:,::-1] if not flip else F)
            X=R+HUE
            rev(N_,[(.43,X-.02),(.43,X+.005),(.66,X+.004),(.72,X-.03)]); C_.path(cir(.44,-X-.01),.030,10,closed=True)
            if not sonda:
                rev(K,[(.43,X),(.33,X-.24),(.155,X-.60),(.145,X-.78)],flip=True); rev(N_,[(.145,X-.76),(.001,X-.77)],flip=True); G.path(cir(.158,-X+.58),.018,8,closed=True)
                for k in range(3): a=k*TAU/3+.5; K.tube((-X+.02,y+.40*math.cos(a),z+.40*math.sin(a)),(-X+.58,y+.17*math.cos(a),z+.17*math.sin(a)),.014,8)
                for k in range(8): a=k*TAU/8+.2; G.box((-X-.015,y+.56*math.cos(a),z+.56*math.sin(a)),(.05,.07,.07),np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]),bevel=.01)
            else:
                rev(N_,[(.43,X-.01),(.40,X-.35),(.26,X-.36)],flip=True); P_=Batch(); Q_=Batch(); T_=Batch()
                def rv(B,pr,n=40): U,F=revolve(pr,n); U=np.stack([-U[:,2],U[:,0],U[:,1]],1); B.add(U+np.array([0,y,z]),F[:,::-1])
                rv(P_,[(.17,X-.9),(.17,X+.02),(.185,X+.03),(.185,X+.07),(.10,X+.08),(.095,X+.50),(.115,X+.52),(.115,X+.56),(.075,X+.60)]); rv(Q_,[(.075,X+.60),(.135,X+.63),(.135,X+.70),(.060,X+.83),(.001,X+.85)]); [T_.tube((-X-.06,y+.14*math.cos(a),z+.14*math.sin(a)),(-X-.54,y+.105*math.cos(a+.5),z+.105*math.sin(a+.5)),.010,6) for a in np.arange(6)/6*TAU]
                P_.out(f'{nm}_bra_{z}_{sy}',c,M['cono'],True,mov); Q_.out(f'{nm}_pun_{z}_{sy}',c,M['gun'],True,mov); T_.out(f'{nm}_cab_{z}_{sy}',c,M['mli2'],True,mov)
            # sensores opticos bajo cada carenado
            b=np.array([-R-.42,y*.96,z-1.30]); N_.box(b,(.42,.62,.34),bevel=.035); [Ln.path([b+[-.20,d,.03],b+[-.225,d,.03]],.065,22,caps=True) for d in(-.17,.17)]; Gr.box(b+[-.215,0,-.07],(.02,.05,.03)); Rj.box(b+[-.215,0,.11],(.02,.05,.03)); G.path([b+[-.21,-.17+.085*math.cos(t),.03+.085*math.sin(t)] for t in np.arange(24)/24*TAU],.010,6,closed=True); G.path([b+[-.21,.17+.085*math.cos(t),.03+.085*math.sin(t)] for t in np.arange(24)/24*TAU],.010,6,closed=True)
            L.box((-R-.30,y*.9,z+1.46),(.08,.20,.11),bevel=.02); N_.box((-R-.16,y*.9,z+1.46),(.34,.28,.20),bevel=.03)
            pz=lambda yy,h:(-math.sqrt(R*R-yy*yy)-h,yy); [Cb.path([(*pz(y+sy*(.80+.05*k),.05),z-.95+.1*k),(*pz(y+sy*(.90+.07*k),.10),z-1.25),(*pz(y+sy*(.93+.07*k),.05),z-1.7),(*pz(y+sy*(.93+.07*k),.03),z-3.2)],.020,8) for k in range(4)]
    # placas de trasvase de propelente, al centro
    for k,z in enumerate((9.2,13.6)):
        X=R+.72; C_.box((-R-.30,0,z),(.80,1.20,1.05),bevel=.10); N_.box((-X+.0,0,z),(.10,1.02,.88),bevel=.03)
        for d in(-.27,.27):
            for h in(-.20,.20):
                cc=lambda r_,x:[(x,d+r_*math.cos(t),z+h+r_*math.sin(t)) for t in np.arange(30)/30*TAU]; K.path([(-X+.02,d,z+h),(-X-.10 if sonda else -X-.05,d,z+h)],.125 if h<0 else .095,28,caps=True); J.path(cc(.105 if h<0 else .078,-X-(.10 if sonda else .05)),.012,8,closed=True); G.path(cc(.145 if h<0 else .112,-X-.04),.012,8,closed=True)
        for d in(-.47,.47): Am.box((-X-.055,d,z+.36),(.02,.05,.05)); Cb.path([(-R-.1,d*1.25,z-.2),(-R-.28,d*1.5,z-.6),(-R-.05,d*1.8,z-1.3)],.030,10)
        for i in range(26): a=k*9+i*1.7; Ic.box((-X+.06+.10*math.sin(a*3),.50*math.sin(a*2.3),z-.47+.05*math.sin(a)),(.05+.05*abs(math.sin(a*5)),.08+.08*abs(math.cos(a*4)),.05+.05*abs(math.sin(a*7))),rotz(a),bevel=.02)
    for s_ in(-1,1): Cb.path([(-math.sqrt(R*R-(s_*(.72+.12*math.sin(z)))**2)-.03,s_*(.72+.12*math.sin(z)),z) for z in np.linspace(13.9,26.2,40)],.030,8); G.path([(-math.sqrt(R*R-2.9**2)-.10,s_*2.9,z) for z in np.linspace(9.,16,20)],.018,8)
    for B,k in((C_,'caja'),(N_,'negro'),(K,'cono'),(L,'lamp'),(Rj,'rojo'),(Gr,'verde'),(Am,'ambar'),(Ln,'lente'),(G,'gun'),(J,'junta'),(S_,'mli2'),(Ic,'hielo'),(Tp,'tapa'),(Cb,'cable')): B.out(f'{nm}_{k}',c,M[k],k in('cono','gun','mli2','junta','lente','hielo'),root)
    return mov
