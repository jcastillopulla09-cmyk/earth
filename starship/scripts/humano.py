"""Cuerpo humano (Human Base Meshes de Blender Studio, CC0) con esqueleto propio: pose por cadena cinematica y traje inflado con pliegues."""
import os,math,numpy as np,bpy
from scipy.spatial.transform import Rotation as Ro
import scipy.sparse as sp
K=1.066; nr=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9); S01=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# articulaciones en reposo (malla original girada para mirar a +Y)
J=dict(cad=(.095,0,.835),rod=(.140,-.012,.450),tob=(.163,-.062,.075),hom=(.198,-.012,1.335),cod=(.300,-.005,1.085),mun=(.372,.055,.872),cue=(0,.0,1.43))
J={k:np.array(v)*K for k,v in J.items()}; PEL=np.array([0,0,J['cad'][2]+.02]); _B=None
def _lap(n,F):
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=E[(E>=0).all(1)]; A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def _sub(V,F):
    """Una subdivision Catmull-Clark con Blender."""
    me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],[[int(i) for i in f if i>=0] for f in F]); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W=np.array([v.co[:] for v in d.vertices]); G=np.array([list(p.vertices) for p in d.polygons]); bpy.data.objects.remove(o); return W,G
def base():
    """Cuerpo suavizado sin cabeza, pesos de articulacion y espesor del traje."""
    global _B
    if _B is not None: return _B
    f='cache/hbm/base2.npz'
    if os.path.exists(f): _B=dict(np.load(f)); return _B
    a=np.load('cache/hbm/hombre.npz'); V=a['V']*K*[-1,-1,1]; F=a['F']; F=np.where(F<0,F[:,[0]],F); x=abs(V[:,0]); z=V[:,2]
    brazo=(x>np.maximum(.172,.172+(1.235-z/K)*.35)*K)&(z>.66*K)&(z<1.42*K); L=_lap(len(V),F); dm=lambda p,q:(V*[1,1,1]-0)@0 if 0 else None
    Vs=np.stack([x,V[:,1],z],-1); eje=lambda p,q:nr(J[q]-J[p]); w=lambda a_,n:(lambda u:[u:=L@u for _ in range(n)][-1])(a_.astype(float))
    hom=w(brazo,22); cod=S01(-.055,.055,(Vs-J['cod'])@nr(eje('hom','cod')+eje('cod','mun')))*brazo; mun=S01(-.020,.022,(Vs-J['mun'])@eje('cod','mun'))*brazo
    pier=(z<(.765+.42*x/K)*K)&~brazo; cad=w(pier,20); rod=S01(.07,-.07,z-J['rod'][2])*(~brazo); tob=S01(.045,-.035,z-J['tob'][2])*(~brazo)
    mano=S01(-.01,.02,(Vs-J['mun'])@eje('cod','mun'))*brazo; U=V.copy()                       # alisa musculos y dedos de los pies, conserva las manos
    for i in range(80): U=U+(L@U-U)*(1-mano)[:,None]*(.62 if i%2==0 else -.655)            # Taubin: no encoge los miembros
    esp=.052-.012*hom-.008*S01(.96*K,1.10*K,z)*(1-hom); esp=esp*(1-.50*S01(.10,.24,(Vs-J['cod'])@eje('cod','mun'))*brazo); esp=esp*(1-.18*tob)-.004*rod; esp=np.where(mano>0,esp*(1-mano)+.0095*mano,esp); esp=esp*S01(1.47*K,1.40*K,z)
    zona=np.where(mano>.5,1,np.where(z<.150*K,2,np.where((z>1.02*K)&(hom<.42),3,0))).astype(float)
    C=np.stack([hom,cod,mun,cad,rod,tob,esp,zona,mano],-1); D=np.concatenate([U,C],-1)
    ok=(z[F]<1.47*K).all(1); F=F[ok]; u,inv=np.unique(F,return_inverse=True); F=inv.reshape(F.shape); D=D[u]; n=len(D)
    W,G=_sub(D[:,:3],F); Q=[W]                                                                # los atributos se subdividen igual que la posicion
    for k in range(3,D.shape[1],3): Q.append(_sub(D[:,k:k+3],F)[0])
    D=np.concatenate(Q,-1); _B=dict(V=D[:,:3],C=D[:,3:],F=G); np.savez(f,**_B); return _B
def R_(v): return Ro.from_matrix(v)
def rx(a): return Ro.from_euler('x',a).as_matrix()
def ry(a): return Ro.from_euler('y',a).as_matrix()
def mini(d):
    """Giro minimo que lleva -Z a la direccion d."""
    a=np.array([0,0,-1.]); v=np.cross(a,d); s=np.linalg.norm(v); return np.eye(3) if s<1e-8 else Ro.from_rotvec(v/s*math.atan2(s,a@d)).as_matrix()
def gira(P,w,R,c): rv=Ro.from_matrix(R).as_rotvec(); i=w>1e-4; o=P.copy(); o[i]=Ro.from_rotvec(rv[None]*w[i,None]).apply(P[i]-c)+c; return o
def _ruido(seed,n=24):
    r=np.random.default_rng(seed).normal(0,1,(n,n,n))
    def f(P):
        P=P%n; i=np.floor(P).astype(int); t=P-i; t=t*t*(3-2*t); o=0
        for a in(0,1):
            for b in(0,1):
                for c in(0,1): o=o+r[(i[:,0]+a)%n,(i[:,1]+b)%n,(i[:,2]+c)%n]*(t[:,0] if a else 1-t[:,0])*(t[:,1] if b else 1-t[:,1])*(t[:,2] if c else 1-t[:,2])
        return o
    return f
_N=[_ruido(i) for i in range(4)]
def pliegues(V,C,q):
    """Arrugas de compresion: crestas perpendiculares al miembro, mas marcadas junto a las articulaciones flexionadas."""
    z=V[:,2]; x=abs(V[:,0]); Vs=np.stack([x,V[:,1],z],-1); hom,cod,mun,cad,rod,tob,esp,zona,mano=C.T; lado=(V[:,0]>0).astype(int); ang=np.arctan2(V[:,1],x-np.interp(z,[.08*K,.45*K,.83*K],[.163*K,.14*K,.095*K])); h=np.zeros(len(V))
    ej=nr(J['mun']-J['hom']); s=np.where(hom>.5,(Vs-J['hom'])@ej,z); P=np.stack([V[:,0]*5,V[:,1]*5,s*11],-1); n0=_N[0](P+3); n1=_N[1](P*1.9+7); n2=_N[2](np.stack([V[:,0]*13,V[:,1]*13,s*30],-1))
    cr=lambda f:1-np.abs(np.sin(f))**.8                                                       # cresta redondeada con valle agudo
    n3=_N[3](np.stack([V[:,0]*6.5+9,V[:,1]*6.5,s*7],-1)); m1=np.clip(.5+.75*n3,0,1.5); m2=np.clip(.5-.75*n3,0,1.5)
    onda=(cr(s*math.pi/.085+n0*3.1+1.5*np.sin(ang+.6)+n1)-.42)*m1+(cr(s*math.pi/.070-1.7*ang+n1*2.3)-.42)*.75*m2; onda2=(cr(s*math.pi/.040+n1*3.2+1.3*ang)-.42)*m2+(cr(s*math.pi/.036-n0*3-2.1*ang)-.42)*.8*m1
    g=lambda u,a,b:np.exp(-((u-a)/b)**2); rf=np.array(q['rod']); cf=np.array([c[0] for c in q['cad']]); ce=np.array(q['cod'])
    a=.45*g(z,J['rod'][2],.13)*(1-hom)*(.55+1.0*rf[lado])+.55*g(z,.22*K,.10)*(1-hom)+.5*g(z,.74*K,.09)*(1-hom)*(.6+.9*abs(cf[lado]))+.50*g(z,.98*K,.07)*(1-hom)+.55*hom*(g((Vs-J['cod'])@ej,0,.09)*(.5+.7*ce[lado])+.6*g((Vs-J['hom'])@ej,.06,.06)+.45*g((Vs-J['mun'])@ej,-.05,.05)); a=(a+.13)*(1-mano)
    t3=S01(.97*K,1.09*K,z)*(1-S01(.25,.65,hom)); t2=S01(.19*K,.13*K,z); a=a*(1-.45*t3)*(1-.8*t2); dob=.012*S01(.872*K,.925*K,z)*(1-hom)+.008*hom*S01(.155,.145,(Vs-J['hom'])@ej)*S01(.0,.05,(Vs-J['hom'])@ej)+.007*(1-hom)*(z>.14*K)*S01(.215*K,.205*K,z); r1=1-np.clip(np.abs(_N[1](np.stack([V[:,0]*6+n0*.5,V[:,1]*6-n0*.4,s*15+1.1*np.sin(ang*1.3)+n3*.8],-1)))*1.7,0,1); r2=1-np.clip(np.abs(_N[2](np.stack([V[:,0]*11+n1*.5,V[:,1]*11,s*26+1.6*np.sin(ang+2)],-1)))*1.7,0,1); return dob+a*(.0070*onda+.0025*onda2+.0200*(r1**1.5-.33)+.0085*(r2**1.5-.33))+.0022*n2*(1-mano)*(1-t2)+.006*n0*(1-mano)*(1-t3)*(1-t2)
def normales(V,F):
    a=V[F]; n=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]); o=np.zeros_like(V); [np.add.at(o,F[:,i],n) for i in range(4)]; return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
def cuerpo(q):
    """Devuelve vertices posados, caras, zona por cara, coordenadas de reposo y las articulaciones en el espacio del astronauta."""
    B=base(); V,C,F=B['V'],B['C'],B['F']; hom,cod,mun,cad,rod,tob,esp,zona,mano=C.T; T=rx(-q['inc']); P=V+normales(V,F)*(np.maximum(esp,0)+pliegues(V,C,q))[:,None]; X=dict(T=T,pel=PEL)
    for i,s in enumerate((-1,1)):
        m=(V[:,0]>0)==(s>0); sg=np.array([s,1,1.]); j={k:v*sg for k,v in J.items()}; u=lambda a,b:nr(j[b]-j[a]); z=lambda w:np.where(m,w,0.)
        fl,ab=q['hom'][i]; e=q['cod'][i]; tw=q.get('tw',(0,0))[i]; g1=T@rx(fl)@ry(s*-ab)@mini(u('hom','cod')).T; d2=T@rx(fl+e)@ry(s*(-ab*.25+.10)); g2=d2@mini(u('cod','mun')).T; dd=d2@np.array([0,0,-1.]); g3=Ro.from_rotvec(dd*tw).as_matrix()@g2; fw=Ro.from_rotvec(dd*tw*.45).as_matrix()@g2
        P=gira(P,z(mun),fw.T@g3@rx(0),j['mun']); P=gira(P,z(cod),g1.T@fw,j['cod']); P=gira(P,z(hom),T.T@g1,j['hom'])
        f2,a2=q['cad'][i]; kn=q['rod'][i]; h1=rx(f2)@ry(s*-a2)@mini(u('cad','rod')).T; h2=rx(f2-kn)@ry(s*-a2*.6)@mini(u('rod','tob')).T; pi=(f2-kn)*(.12 if f2-kn>-.25 else .55); h3=rx(pi)
        P=gira(P,z(tob),h2.T@h3,j['tob']); P=gira(P,z(rod),h1.T@h2,j['rod']); P=gira(P,z(cad),T.T@h1,j['cad'])
        t=lambda p:PEL+T@(np.asarray(p)-PEL); H=t(j['hom']); c1=H+g1@(j['cod']-j['hom']); m1=c1+fw@(j['mun']-j['cod']); Hc=t(j['cad']); r1=Hc+h1@(j['rod']-j['cad']); to=r1+h2@(j['tob']-j['rod']); X[s]=dict(hom=H,cod=c1,mun=m1,d1=nr(c1-H),d2=nr(m1-c1),cad=Hc,rod=r1,tob=to,Rp=h3,Rr=h1,e1=nr(r1-Hc),e2=nr(to-r1),g3=g3)
    P=PEL+(P-PEL)@T.T; return P,F,np.where(mano[F].mean(1)>.5,1,np.where(V[F][:,:,2].mean(1)<.150*K,2,0)),V,X
