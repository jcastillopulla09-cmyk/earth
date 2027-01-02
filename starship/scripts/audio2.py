"""Mezcla v2 de 50 s: voz (Brian) + musica original + efectos sintetizados -> audio/mezcla.wav a -14 LUFS."""
import sys,subprocess,json; sys.path.insert(0,'scripts'); import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import plan as P, textos as X
SR=48000; T=50.; N=int(SR*T); rng=np.random.default_rng(3); t=np.arange(N)/SR; VO=X.VO
def filt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def env(p): p=np.array(p,float); return np.interp(t,p[:,0],p[:,1])
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
def put(b,x,at,g=1.,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n<=0: return
    b[i:i+n,0]+=x[:n]*g*(1-max(0,pan)); b[i:i+n,1]+=x[:n]*g*(1+min(0,pan))
sec=lambda d:np.arange(int(d*SR))/SR; nz=lambda n:rng.standard_normal(n)
def wob(dt,k=1.): q=np.arange(0,T+dt,dt); return np.interp(t,q,nz(len(q)))*k
# ---- voz: limpieza, presencia y compresion suave
v=np.zeros((N,2))
for k,a in VO.items(): put(v,load(f'audio/brian/{k}.mp3'),a)
v=filt(v,70,'high'); v=v+.22*filt(v,[2600,6500],'band',1)+.10*filt(v,[110,220],'band',1); v/=np.abs(v).max(); g=np.sqrt(filt(v[:,0]**2,18,'low',1).clip(1e-9)); v=v*(np.maximum(g,.05)/.12)[:,None]**-.28; v/=np.abs(v).max(); v=np.tanh(v*1.7)/np.tanh(1.7)
e=np.sqrt(filt(v[:,0]**2,6,'low').clip(0)); duck=1-.56*np.clip(e/.10,0,1); duck=filt(duck[::-1],5,'low',1)[::-1]; duck=np.clip(duck,.38,1)[:,None]
# ---- musica: Re menor a 100 ppm; resuelve en Re mayor con la captura (compas 18 = 43.2 s)
mu=np.zeros((N,2)); bt=.6; bar=4*bt; mf=lambda n:440*2**((n-69)/12)
ch=[(38,[62,65,69,74]),(34,[58,62,65,74]),(41,[60,65,69,72]),(36,[60,64,67,72])]; fin=[(38,[62,66,69,74]),(43,[62,67,71,74]),(38,[62,66,69,78])]
def tone(f,d,harm,att=.02,rel=.3,det=0.):
    q=np.arange(int((d+rel)*SR))/SR; x=sum(a*np.sin(2*np.pi*f*h*(1+det)*q+rng.random()*6) for h,a in harm); return x*np.minimum(1,q/att)*np.clip((d+rel-q)/rel,0,1)
saw=[(h,1/h**1.3) for h in range(1,13)]; brass=[(1,1),(2,.85),(3,.7),(4,.5),(5,.36),(6,.24),(7,.15),(8,.1)]
L=env([(0,.60),(3.6,.75),(4,.36),(6.6,.42),(9,.66),(12.8,.95),(13.3,.34),(17,.45),(22,.78),(25.2,1.),(25.5,.35),(27,.34),(31.8,.46),(32,.52),(35.8,.90),(36.2,.6),(40,.98),(42.9,1.2),(43.2,1.35),(46,1.08),(48.4,.75),(50,0)])
pad,arp,bas,dr,br_=(np.zeros((N,2)) for _ in range(5)); nb=int(T/bar)+1; chord=lambda i:fin[min(i-18,2)] if i>=18 else ch[i%4]
for i in range(nb):
    r,c=chord(i); a=i*bar
    for j,nn in enumerate(c):
        for dt in(-.0042,-.0013,.0013,.0042): put(pad,tone(mf(nn-(12 if j==0 else 0)),bar,saw,.55,1.1,dt),a,.032,(-.6 if dt<0 else .6))
    q=sec(bar); put(bas,(np.sin(2*np.pi*mf(r)*q)+.35*np.sin(4*np.pi*mf(r)*q)+.12*np.sin(6*np.pi*mf(r)*q))*np.minimum(1,q/.03)*np.exp(-q*.33)*np.clip((bar-q)/.05,0,1),a,.25)
    for k in range(16):
        nn=c[[0,2,1,3,2,1,3,2][k%8]]+(12 if (k//8)%2 and a>30 else 0); q=sec(.7); put(arp,(np.sin(2*np.pi*mf(nn)*q)+.5*np.sin(4*np.pi*mf(nn)*q)*np.exp(-q*6)+.2*np.sin(6*np.pi*mf(nn)*q)*np.exp(-q*12))*np.exp(-q*5.5)*np.minimum(1,q/.004),a+k*bar/16,.080*(1.25 if k%4==0 else .8),(-.45 if k%2 else .45))
    if 38<=a<47 or 21<=a<25 or 9<=a<13:
        for j,nn in enumerate(c[:3]): put(br_,filt(tone(mf(nn-12),bar*.92,brass,.09,.35,.001*(j-1)),1500,'low',1),a,.060,(j-1)*.4)
def taiko(f=62,d=1.1): q=sec(d); return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22*3))*np.exp(-q*5)+.35*filt(nz(len(q)),900,'low')*np.exp(-q*28)
for i in range(int(T/bt)):
    a=i*bt; act=(6.5<=a<12.9) or (17.4<=a<25.1) or (35.9<=a<42.9) or (43.1<=a<46)
    if act and (i%4==0 or (9<a<13 and i%2==0) or (21<=a<25.2 and i%2==0) or 39<=a<43): put(dr,taiko(),a,.42)
    if act and i%4==2: put(dr,taiko(84,.7),a,.22)
    if 40.8<=a<42.9: put(dr,taiko(96,.5),a+bt/2,.20)
pad=filt(pad,2500,'low'); mu=pad*.95+arp*env([(0,.5),(4,.35),(9,.9),(13,.2),(17,.5),(25,1),(25.6,.25),(32,.45),(36,.8),(43,1.2),(46,.8),(50,.2)])[:,None]+bas+dr+br_
def riser(d): q=sec(d); return filt(nz(len(q)),[500,5000],'band')*(q/d)**3*.35
def hit(): q=sec(3.2); return np.sin(2*np.pi*(38*q+30*(1-np.exp(-q*14))/14))*np.exp(-q*1.5)+.25*filt(nz(len(q)),1400,'low')*np.exp(-q*5)
for a,g in((0,.55),(T_:=P.CUT['B1'],.35),(9.2,.45),(13.05,.45),(14.16,.75),(25.35,.35),(36,.4),(43.15,.95)): put(mu,hit(),a,g)
for a,d in((2.5,1.5),(11.3,1.7),(34.3,1.7),(41.2,1.9)): put(mu,riser(d),a,.5)
ir=rng.standard_normal((int(2.8*SR),2))*np.exp(-np.arange(int(2.8*SR))/SR*2.3)[:,None]; ir=filt(ir,[180,5200],'band'); ir/=np.sqrt((ir**2).sum(0)); rv=lambda x,k:x+k*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
mu=rv(mu,.45)*L[:,None]
# ---- cohete: retumbo + rugido + chisporroteo (onda de presion asimetrica, como en grabaciones reales)
w2=lambda:rng.standard_normal((N,2)); sub=filt(w2(),75,'low',2); sub/=sub.std(); mid=filt(w2(),[70,520],'band',1); mid/=mid.std(); b0=filt(w2(),[45,900],'band',1); b0/=b0.std(); crk=np.exp(1.25*b0); crk-=crk.mean(); crk=filt(crk,[90,5200],'band',1); crk/=crk.std(); crk*=np.clip(.55+wob(.045,.45),.05,2)[:,None]
RU=env([(0,.50),(2,.80),(3.8,1.),(4.15,.10),(6.6,.03),(7.08,.02),(7.14,.45),(7.5,.75),(7.95,1.),(9.2,1.),(9.25,.72),(10.4,.95),(11.3,.88),(12.6,.55),(13,.20),(13.3,.22),(13.5,.20),(13.68,.07),(14.08,.06),(14.2,.52),(14.6,.44),(15.4,.34),(15.5,.24),(16.6,.18),(17,.04),(19.72,.04),(19.82,.70),(22,.75),(25.25,.85),(25.42,.05),(26.2,0),(38.5,0),(38.62,.70),(40.4,.70),(42.95,.90),(43.15,.05),(43.8,0),(50,0)])
air=env([(0,1),(12.9,1),(13.2,.18),(17,.18),(17.4,1),(50,1)]); fl=1+wob(.07,.15); dist=env([(0,1),(6.5,.4),(7,1),(9.2,1),(9.3,.62),(12.9,.5),(17,.6),(40,.6),(43,.95),(50,1)])
fx=(sub*.17+mid*.10*air[:,None]+crk*.13*(air*dist)[:,None])*(RU*fl)[:,None]
# ---- aire, viento, costa
wind=filt(w2(),[260,1500],'band',1); wind/=wind.std(); wm=np.clip(1+wob(.4,.5),.2,2.4); fx+=wind*(env([(0,.02),(4,.02),(4.2,.022),(6.6,.018),(9,.02),(12,.05),(13,0),(17,.02),(17.4,.12),(20.5,.07),(22,.02),(26,.03),(27,0),(31.9,0),(33,.10),(35.4,.24),(36,.16),(38,.17),(40.5,.05),(43,.03),(46,.035),(50,.0)])*wm)[:,None]
def chirp(f,d): q=sec(d); return np.sin(2*np.pi*(f*q+900*np.sin(2*np.pi*q/d*1.)*d/6.3))*np.sin(np.pi*q/d)**2
for a in(4.45,4.62,4.80,5.55,5.70,6.2): put(fx,chirp(3300+rng.random()*900,.10),a,.018,rng.uniform(-.7,.7))
for a in(46.4,46.9,48.3): put(fx,chirp(2500+rng.random()*500,.14),a,.010,rng.uniform(-.7,.7))
q=sec(3.1); tr=filt(nz(len(q)),[180,1400],'band',1); tr/=tr.std(); ev=np.exp(-((q-1.45)/.62)**2); x=tr*ev*.050; pn=np.clip((q-1.45)/1.2,-1,1); i=int(3.9*SR); fx[i:i+len(q),0]+=x*(1-np.maximum(0,pn)); fx[i:i+len(q),1]+=x*(1+np.minimum(0,pn))      # camioneta que pasa
wl=filt(w2(),[300,2400],'band',1); wl/=wl.std(); fx+=wl*(env([(0,0),(4.1,0),(4.4,.012),(6.4,.012),(6.6,0),(45.5,0),(46.5,.012),(49.5,.010),(50,0)])*(1+.6*np.sin(2*np.pi*t*.23)))[:,None]
pl=filt(w2(),[60,240],'band',1); pl/=pl.std(); fx+=pl*env([(0,0),(32,0),(33,.08),(35.6,.20),(36.1,0),(50,0)])[:,None]*np.clip(1+wob(.05,.35),.2,2)[:,None]
def boom(): q=sec(1.6); return np.sin(2*np.pi*(46*q+60*(1-np.exp(-q*30))/30))*np.exp(-q*6)+.6*filt(nz(len(q)),700,'low')*np.exp(-q*14)
bm=np.zeros((N,2))
for a in(20.62,40.42): put(bm,boom(),a,.85,-.1); put(bm,boom(),a+.17,.75,.1)
fx+=rv(bm,.35)
# ---- mecanismos: hidraulica, golpes de metal, crujido, compuerta, rodillos y pestillos de los satelites
mc=np.zeros((N,2))
def metal(f0,d): q=sec(d); return sum(g*np.sin(2*np.pi*f0*r*q+rng.random()*6)*np.exp(-q*k) for r,g,k in((1,1,2.6),(1.48,.7,3.4),(2.09,.6,4.4),(2.56,.45,6),(3.9,.3,9),(5.3,.2,13)))
def creak(d): q=sec(d); u=np.arange(0,d,.05); f=96+22*np.sin(2*np.pi*.8*q)+10*np.interp(q,u,nz(len(u))); p=2*np.pi*np.cumsum(f)/SR; return (np.sign(np.sin(p))*.4+np.sin(2.7*p)*.3)*np.sin(np.pi*q/d)
def servo(d,f0,f1): q=sec(d); f=np.linspace(f0,f1,len(q)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.5*np.sin(2.01*p)+.25*np.sin(3.98*p)+.25*filt(nz(len(q)),[600,3000],'band'))*np.minimum(1,np.minimum(q,d-q)/.12)
for a in(25.33,43.08): put(mc,metal(118,2.4),a,.15,-.3); put(mc,metal(151,2.),a+.09,.12,.3); put(mc,metal(203,1.4),a+.21,.05,.1); put(mc,taiko(44,1.3),a,.60); put(mc,filt(creak(1.3),1200,'low'),a+.35,.05); put(mc,filt(creak(.9),900,'low'),a+1.3,.025)
for a in(22.7,40.7): put(mc,servo(2.4,72,104),a,.030); put(mc,filt(nz(int(2.4*SR)),[900,2600],'band')*np.sin(np.pi*sec(2.4)/2.4),a,.016)
put(mc,metal(88,1.8),14.42,.13); put(mc,metal(132,1.2),14.47,.08,.2); put(mc,filt(creak(.7),1000,'low'),14.5,.05)
q=sec(1.5); put(mc,filt(nz(len(q)),[500,6000],'band')*np.exp(-q*2.6)*np.minimum(1,q/.02),14.15,.10)
put(mc,servo(.62,210,330),26.95,.030,.1); put(mc,metal(420,.5),27.52,.030,.1)
for i in range(P.NSAT): a=P.sat_t0(i); q=sec(.09); put(mc,np.sin(2*np.pi*(760+i*9)*q)*np.exp(-q*70)+.7*filt(nz(len(q)),[900,4200],'band')*np.exp(-q*60),a,.036,.15); q=sec(.16); put(mc,filt(nz(len(q)),[300,1100],'band')*np.sin(np.pi*q/.16),a+.02,.020,-.1)
hs=filt(w2(),[1800,8000],'band'); hs/=hs.std(); mc+=hs*env([(0,0),(6.55,0),(6.7,.020),(7.1,.03),(7.3,0),(25.38,0),(25.5,.050),(27,.006),(27.2,0),(43.05,0),(43.2,.050),(45.5,.0),(50,0)])[:,None]
fx+=rv(mc,.28)
mx=v*.64+mu*.66*duck+fx*.64*(.30+.70*duck); f=int(.6*SR); mx[-f:]*=np.linspace(1,0,f)[:,None]; mx=np.tanh(mx*1.05)*.92; wavfile.write('cache/crudo.wav',SR,mx.astype(np.float32))
j=subprocess.run(['ffmpeg','-hide_banner','-i','cache/crudo.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; d=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','cache/crudo.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}",'-ar','48000','audio/mezcla.wav'])
print({k:d[k] for k in('input_i','input_tp','output_i')}); r=lambda x:[round(20*np.log10(np.sqrt((x[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9)) for a in(1,5,8,10,15,22,25,28,34,39,42,44,47)]
print('voz',r(v*.64));print('mus',r(mu*.66*duck));print('fx',r(fx*.64*(.30+.70*duck)))
