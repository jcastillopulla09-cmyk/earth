"""Simulaciones 3D de humo -> cache/sim/<nombre>/NNN.npz. Uso: sims.py nombre [escala_dx]"""
import sys,os,time,zlib; sys.path.insert(0,'scripts'); from fx2 import *
def save(f,d,v): open(f,'wb').write(np.array([*d.shape],np.int32).tobytes()+len(zd:=zlib.compress(d.tobytes(),1)).to_bytes(8,'little')+zd+zlib.compress(v.tobytes(),1))
def load(n,i):
    b=open(f'{R0}/cache/sim/{n}/{i:03d}.z','rb').read(); s=np.frombuffer(b[:12],np.int32); k=int.from_bytes(b[12:20],'little'); d=np.frombuffer(zlib.decompress(b[20:20+k]),np.uint8).reshape(s); v=np.frombuffer(zlib.decompress(b[20+k:]),np.int8).reshape(s[0]//2,s[1]//2,s[2]//2,3); return d,v
META=dict(lanz=((224,384,144),1.25,(-140.,-240.,0.)),motor=((160,160,112),.30,(-24.,-24.,-3.)),capb=((160,192,112),1.0,(-80.,-96.,0.)),caps=((160,192,112),1.0,(-80.,-96.,0.)))
def run(n,N,srcf,kw,turb=(20,14),pre=0,sub=1):
    nn,dx,o=META[n]; L.set_turb(*turb); S=Sim(nn,dx,o); D=f'{R0}/cache/sim/{n}'; os.makedirs(D,exist_ok=True); t0=time.time()
    for i in range(-pre,N):
        for q in range(sub): S.step(1/30/sub,srcf((i+q/sub)/30),**kw)
        if i>=0: save(f'{D}/{i:03d}.z',*S.dump())
        if i%20==0: print(n,i,round(time.time()-t0,1),flush=True)
_rp=np.random.default_rng(77).random((40,400))
def pul(k,t,f=7.): u=t*f+50; i=int(u); a=u-i; r=_rp[k%40]; return .30+1.45*(r[i%400]*(1-a)+r[(i+1)%400]*a)
def lanz(t):
    """t=0 encendido; despegue en t=2.35."""
    r=[]; e=min(1,max(0,t+.1)/.45); w=np.sin
    for s in(-1,1):
        for k in range(3):
            a=(k-1)*.34+.20*w(t*5.1+k*2+s); v=58+16*w(t*11+k*1.7+s*2); r.append([4.5*(k-1)+1.5*w(t*7+k),s*24,3.5,4.2,6,3.6,v*np.sin(a),s*v*np.cos(a),9+10*abs(w(t*6.1+k+s)),8.5*e*pul(k+3*(s>0),t),1.25*e*(.5+.6*pul(k+9,t)),10,1.1,k*3.1+s])
    h=max(0,t-2.35); k2=min(1,h/.5)*np.exp(-max(0,h-1.6)*.8)       # al subir, el chorro golpea la mesa y abre en anillo
    if k2>.02:
        for k in range(10): a=k/10*2*np.pi+.3; v=42+10*w(t*9+k*2.3); r.append([15*np.cos(a),15*np.sin(a),4,6,6,4,v*np.cos(a),v*np.sin(a),7,6.*k2*pul(k+12,t),1.3*k2,8,1.,k*1.7])
    return r
def motor(t):
    r=[]; w=np.sin
    for k in range(12): a=k/12*2*np.pi+.2; e=min(1,max(0,t-.02*k)/.35); v=17+6*w(t*8+k*2.1); r.append([8.6*np.cos(a),8.6*np.sin(a),0.,2.6,2.6,1.6,v*.75*np.cos(a),v*.75*np.sin(a),v*(.75+.35*w(k*2.3)),7.*e*pul(k+20,t,9.),1.*e,9,1.,k*1.3])
    return r
def cap(tc,k0,m):
    def f(t):
        r=[]; w=np.sin; q=tc-t; on=float(ss(-.12,.0,q)); e=k0*on*float(ss(tc,tc-1.7,q))
        for k in range(12): a=k/12*2*np.pi+.2; v=(24+8*w(t*7+k*2.3)); r.append([(13+3*w(k*5.))*np.cos(a),(13+3*w(k*5.))*np.sin(a),2.5,5,5,2.6,v*np.cos(a),v*np.sin(a),2.5,1.9*e,.35*e,6,.7,k*1.9])
        z0=52 if m=='b' else 75.8; of=float(ss(.05,-.10,q)*ss(-1.5,-.25,q))       # purga tras el apagado
        if of>.02: r.append([0,0,z0-2.2,2.6,2.6,1.6,1.5,2.,-11,3.4*of,.12,7,.8,5]); r.append([1.5,-1,z0-6,2.6,2.6,3,2.5,1.,-7,1.6*of,.10,6,.9,8])
        return r
    return f
if __name__=='__main__':
    n=sys.argv[1]
    if n=='lanz': run(n,135,lanz,dict(buoy=20,conf=.95,wind=(3,2),damp=.08,diss=.03,cool=.34),turb=(75,15))
    if n=='motor': run(n,80,motor,dict(buoy=9,conf=.8,wind=(1,1),damp=.10,diss=.12,cool=.5),turb=(45,4))
    if n=='capb': run(n,215,cap(2.55,1.,'b'),dict(buoy=6,conf=.7,wind=(3.2,2.),damp=.22,diss=.16,cool=.4),turb=(30,10))
    if n=='caps': run(n,235,cap(1.75,.75,'s'),dict(buoy=6,conf=.7,wind=(3.2,2.),damp=.22,diss=.16,cool=.4),turb=(30,10))
