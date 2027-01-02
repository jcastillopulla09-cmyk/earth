"""Parte 2: mezcla de 50 s. Voz (Brian) + musica original + efectos sintetizados -> audio/p2/mezcla.wav a -14 LUFS."""
import sys,subprocess,json; sys.path.insert(0,'scripts'); import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import p2_plan as Q
SR=48000; T=50.; N=int(SR*T); rng=np.random.default_rng(5); t=np.arange(N)/SR; VO=Q.VO
def filt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def env(p): p=np.array(p,float); return np.interp(t,p[:,0],p[:,1])
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
def put(b,x,at,g=1.,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n>0: b[i:i+n,0]+=x[:n]*g*(1-max(0,pan)); b[i:i+n,1]+=x[:n]*g*(1+min(0,pan))
sec=lambda d:np.arange(int(d*SR))/SR; nz=lambda n:rng.standard_normal(n); w2=lambda:rng.standard_normal((N,2)); uni=lambda x:x/x.std()
def wob(dt,k=1.): q=np.arange(0,T+dt,dt); return np.interp(t,q,nz(len(q)))*k
# ---- voz
v=np.zeros((N,2))
def nivel(x): a=np.abs(x); m=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); return x*(.11/np.sqrt((x[m>.25*m.max()]**2).mean()))
for k,a in VO.items(): put(v,nivel(load(f'audio/p2/{k}.mp3')),a)
v=filt(v,70,'high'); v=v+.22*filt(v,[2600,6500],'band',1)+.10*filt(v,[110,220],'band',1); v/=np.abs(v).max(); g=np.sqrt(filt(v[:,0]**2,18,'low',1).clip(1e-9)); v=v*(np.maximum(g,.05)/.12)[:,None]**-.28; v/=np.abs(v).max(); v=np.tanh(v*1.7)/np.tanh(1.7)
e=np.sqrt(filt(v[:,0]**2,6,'low').clip(0)); duck=1-.56*np.clip(e/.10,0,1); duck=filt(duck[::-1],5,'low',1)[::-1]; duck=np.clip(duck,.38,1)[:,None]
# ---- musica: 100 ppm, compas 2.4 s. Re mayor (herencia de la parte 1) -> Si menor en orbita -> Re mayor en la Luna
mu=np.zeros((N,2)); bt=.6; bar=2.4; mf=lambda n:440*2**((n-69)/12)
D_,Bm,G_,A_,Em,Fs=(38,[62,66,69,74]),(35,[59,62,66,71]),(31,[59,62,67,71]),(33,[61,64,69,73]),(40,[59,64,67,71]),(30,[61,66,69,73])
CH=[D_,Bm,G_,D_,A_,Bm,G_,Bm,Em,Bm,G_,Em,Fs,Bm,G_,D_,G_,A_,D_,G_,D_]
def tone(f,d,harm,att=.02,rel=.3,det=0.): q=np.arange(int((d+rel)*SR))/SR; x=sum(a*np.sin(2*np.pi*f*h*(1+det)*q+rng.random()*6) for h,a in harm); return x*np.minimum(1,q/att)*np.clip((d+rel-q)/rel,0,1)
saw=[(h,1/h**1.35) for h in range(1,12)]; brass=[(1,1),(2,.85),(3,.7),(4,.5),(5,.36),(6,.24),(7,.15),(8,.1)]; cri=[(1,1),(2.01,.35),(3.02,.16),(5.4,.06)]
pad,arp,bas,dr,br_,bel=(np.zeros((N,2)) for _ in range(6))
for i in range(int(T/bar)+1):
    r,c=CH[min(i,len(CH)-1)]; a=i*bar
    for j,nn in enumerate(c):
        for dt in(-.0042,-.0013,.0013,.0042): put(pad,tone(mf(nn-(12 if j==0 else 0)),bar,saw,.55,1.1,dt),a,.032,(-.6 if dt<0 else .6))
    q=sec(bar); r2=r if r>=33 else r+12; put(bas,(np.sin(2*np.pi*mf(r2)*q)+.35*np.sin(4*np.pi*mf(r2)*q)+.12*np.sin(6*np.pi*mf(r2)*q))*np.minimum(1,q/.03)*np.exp(-q*.33)*np.clip((bar-q)/.05,0,1),a,.24)
    for k in range(16): nn=c[[0,2,1,3,2,1,3,2][k%8]]+(12 if (k//8)%2 and a>35 else 0); q=sec(.7); put(arp,(np.sin(2*np.pi*mf(nn)*q)+.5*np.sin(4*np.pi*mf(nn)*q)*np.exp(-q*6)+.2*np.sin(6*np.pi*mf(nn)*q)*np.exp(-q*12))*np.exp(-q*5.5)*np.minimum(1,q/.004),a+k*bar/16,.080*(1.25 if k%4==0 else .8),(-.45 if k%2 else .45))
    if 11<=a<16 or 36<=a<46: [put(br_,filt(tone(mf(nn-12),bar*.92,brass,.12,.35,.001*(j-1)),1400,'low',1),a,.056,(j-1)*.4) for j,nn in enumerate(c[:3])]
    if 16<=a<36 or a>=43: [put(bel,tone(mf(c[k_%4]+12),.05,cri,.003,2.2)*np.exp(-sec(2.25)[:int(2.25*SR)]*1.9)[:int((.05+2.2)*SR)],a+o_,.045,p_) for k_,o_,p_ in((3,.0,-.5),(1,1.2,.5),(2,1.8,.2))]
def taiko(f=62,d=1.1): q=sec(d); return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22*3))*np.exp(-q*5)+.35*filt(nz(len(q)),900,'low')*np.exp(-q*28)
for i in range(int(T/bt)):
    a=i*bt; act=(7.1<=a<9.5) or (11.9<=a<15.9) or (31.1<=a<35) or (36<=a<43.1)
    if act and (i%4==0 or (13<a<16 and i%2==0) or (33<=a<35 and i%2==0)): put(dr,taiko(),a,.40)
    if act and i%4==2: put(dr,taiko(84,.7),a,.20)
    if 14.3<=a<15.9 or 34<=a<35: put(dr,taiko(96,.5),a+bt/2,.18)
pad=filt(pad,2500,'low'); mu=pad*.95+arp*env([(0,.8),(2.3,.5),(2.4,.25),(4.8,.4),(9.7,.9),(9.8,.35),(11.7,.5),(15.9,1.1),(16.2,.14),(20.9,.18),(22.2,.5),(27.9,.95),(28.3,.25),(31.5,.45),(35,.9),(35.2,.35),(36,.8),(43,1.15),(43.6,.6),(47,.4),(50,.1)])[:,None]+bas*env([(0,1),(16,1),(16.2,.35),(22,.5),(28,.9),(28.3,.5),(36,1),(50,.8)])[:,None]+dr+br_+bel
def riser(d): q=sec(d); return filt(nz(len(q)),[500,5000],'band')*(q/d)**3*.35
def hit(): q=sec(3.2); return np.sin(2*np.pi*(38*q+30*(1-np.exp(-q*14))/14))*np.exp(-q*1.5)+.25*filt(nz(len(q)),1400,'low')*np.exp(-q*5)
for a,g in((0,.50),(2.35,.80),(4.7,.30),(11.75,.55),(16.1,.45),(28.2,.35),(35.1,.55),(36.05,.70),(43.5,.60)): put(mu,hit(),a,g)
for a,d in((1.0,1.3),(10.3,1.4),(14.6,1.45),(34.5,1.5)): put(mu,riser(d),a,.5)
ir=rng.standard_normal((int(2.8*SR),2))*np.exp(-np.arange(int(2.8*SR))/SR*2.3)[:,None]; ir=filt(ir,[180,5200],'band'); ir/=np.sqrt((ir**2).sum(0)); rv=lambda x,k:x+k*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in(0,1)],1)
Lm=env([(0,.85),(2.3,.95),(2.5,.60),(4.7,.50),(7.5,.66),(9.7,.82),(9.85,.48),(11.7,.62),(15.9,.98),(16.3,.42),(19.5,.42),(21,.50),(24,.62),(28,.85),(28.4,.46),(31.5,.60),(35,.92),(35.3,.55),(36.1,.92),(42,1.12),(43.5,1.10),(46,.95),(48.6,.70),(50,0)]); mu=rv(mu,.50)*Lm[:,None]
# ---- cohetes
sub=uni(filt(w2(),75,'low')); mid=uni(filt(w2(),[70,520],'band',1)); b0=uni(filt(w2(),[45,900],'band',1)); crk=np.exp(1.25*b0); crk-=crk.mean(); crk=uni(filt(crk,[90,5200],'band',1))*np.clip(.55+wob(.045,.45),.05,2)[:,None]; fl=1+wob(.07,.15)
RU=env([(0,.02),(9.6,0),(9.8,.42),(11.5,.50),(11.75,.62),(12.2,.95),(13.5,1.),(15.4,.92),(16.05,.55),(16.3,.05),(16.8,0),(50,0)]); aire=env([(0,1),(9.6,.55),(11.7,.60),(11.9,1),(50,1)]); fx=(sub*.17*aire[:,None]+mid*.10+crk*.12*aire[:,None])*(RU*fl)[:,None]
old=filt(fx,[260,2600],'band',1); m=env([(0,0),(9.7,0),(9.8,1),(11.6,1),(11.9,0),(50,0)])[:,None]; fx=fx*(1-.8*m)+old*1.1*m                       # sonido de archivo: banda estrecha
rs=uni(filt(w2(),[900,5200],'band')); fx+=rs*(m*.006); [put(fx,nz(int(.004*SR)),a,.03) for a in 9.8+rng.random(16)*1.8]
mot=uni(filt(w2(),110,'low')); fx+=mot*(env([(0,0),(29.0,0),(29.3,.085),(31.5,.10),(32.7,.12),(33.2,.065),(35.05,.085),(35.2,.0),(50,0)])*fl)[:,None]                # en el vacio: solo lo que vibra por la estructura
# ---- ambiente
wind=uni(filt(w2(),[260,1500],'band',1)); wm=np.clip(1+wob(.4,.5),.2,2.4); fx+=wind*(env([(0,.035),(2.1,.03),(2.4,0),(4.6,0),(4.9,.022),(9.7,.018),(9.9,0),(11.8,.01),(16,.01),(16.2,0),(50,0)])*wm)[:,None]
ola=uni(filt(w2(),[220,3800],'band',1)); fx+=ola*(env([(0,0),(4.6,0),(5.,.040),(9.5,.034),(9.9,0),(50,0)])*(.35+.65*np.clip(np.sin(2*np.pi*t/3.4-.6),0,1)**1.6))[:,None]
def gaviota(d,f): q=sec(d); return sum(a*np.sin(2*np.pi*h*np.cumsum(f*(1+.16*np.sin(np.pi*q/d)-.10*q/d))/SR) for h,a in((1,1),(2,.5),(3,.28)))*np.sin(np.pi*q/d)**.7
for a,f,p in((5.25,1380,-.6),(5.55,1440,-.55),(5.85,1390,-.5),(8.1,1250,.6),(8.45,1300,.65)): put(fx,gaviota(.24,f),a,.011,p)
hs=uni(filt(w2(),[1800,8000],'band')); fx+=hs*env([(0,.012),(2.2,.008),(2.4,0),(4.8,0),(5.,.007),(9.6,.007),(9.8,0),(20.9,0),(20.96,.055),(21.6,.014),(22.3,0),(50,0)])[:,None]
zum=sum(np.sin(2*np.pi*f*t+p)*g for f,p,g in((58,0,1),(116.4,1,.4),(174,2,.2))); fx+=(zum*env([(0,0),(16.2,0),(16.8,.010),(21,.012),(28,.010),(28.4,0),(50,0)]))[:,None]
fluj=uni(filt(w2(),[140,620],'band',1)); fx+=fluj*(env([(0,0),(22.6,0),(23.2,.030),(27.3,.032),(27.9,0),(50,0)])*np.clip(1+wob(.11,.45),.1,2.2))[:,None]
# ---- mecanismos
mc=np.zeros((N,2))
def metal(f0,d): q=sec(d); return sum(g*np.sin(2*np.pi*f0*r*q+rng.random()*6)*np.exp(-q*k) for r,g,k in((1,1,2.6),(1.48,.7,3.4),(2.09,.6,4.4),(2.56,.45,6),(3.9,.3,9),(5.3,.2,13)))
def servo(d,f0,f1): q=sec(d); f=np.linspace(f0,f1,len(q)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.5*np.sin(2.01*p)+.25*np.sin(3.98*p)+.25*filt(nz(len(q)),[600,3000],'band'))*np.minimum(1,np.minimum(q,d-q)/.12)
def pss(d): q=sec(d); return filt(nz(len(q)),[300,2600],'band')*np.minimum(1,q/.01)*np.exp(-q*9/d*.5)
for a,g,p in((16.45,.05,-.4),(17.15,.05,-.3),(17.9,.045,.4),(18.55,.05,-.2),(19.,.05,-.2),(28.5,.04,-.3),(28.9,.04,.3),(30.4,.035,-.3)): put(mc,pss(.32),a,g,p)
c=Q.T_CON; put(mc,taiko(44,1.3),c,.75); put(mc,metal(92,2.4),c,.16,-.25); put(mc,metal(127,2.),c+.06,.12,.25); put(mc,metal(203,1.2),c+.15,.05)
for i in range(4): put(mc,metal(310+30*i,.5),c+.45+.13*i,.045,(-.4,.4,-.2,.2)[i]); put(mc,taiko(70,.4),c+.45+.13*i,.16)
put(mc,servo(1.1,120,210),19.7,.022,-.2); put(mc,servo(.7,90,140),21.75,.020,.2)
put(mc,filt(taiko(36,1.6),300,'low'),35.12,.9); put(mc,filt(metal(64,1.6),500,'low'),35.14,.10)
def resp(d,inn): q=sec(d); x=filt(nz(len(q)),[500,2300] if inn else [260,1300],'band'); return x/x.std()*np.sin(np.pi*q/d)**1.3
for a in(2.45,36.5,39.9,43.2): put(mc,resp(1.15,True),a,.016); put(mc,resp(1.35,False),a+1.25,.020)
for k_ in range(6): a=35.95+k_*.675; put(mc,filt(taiko(58,.35),260,'low'),a,.10,.15); put(mc,filt(nz(int(.16*SR)),[200,900],'band')*np.sin(np.pi*sec(.16)[:int(.16*SR)]/.16),a,.030,.15)
for a,f in((36.15,2525),(43.25,2475)): q=sec(.22); put(mc,np.sin(2*np.pi*f*q)*np.minimum(1,np.minimum(q,.22-q)/.01),a,.010)
fx+=rv(mc,.28)
mx=v*.64+mu*.64*duck+fx*.64*(.30+.70*duck); f=int(.6*SR); mx[-f:]*=np.linspace(1,0,f)[:,None]; mx=np.tanh(mx*1.05)*.92; wavfile.write('cache/p2_crudo.wav',SR,mx.astype(np.float32))
j=subprocess.run(['ffmpeg','-hide_banner','-i','cache/p2_crudo.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; d=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','cache/p2_crudo.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}",'-ar','48000','audio/p2/mezcla.wav'])
print({k:d[k] for k in('input_i','input_tp','output_i')}); S_=(1,3,6,8,10,13,15,17,19,20.9,24,26,29,33,35,38,41,44,47,48.5); r=lambda x:[round(20*np.log10(np.sqrt((x[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9)) for a in S_]
print('seg',S_); print('voz',r(v*.64)); print('mus',r(mu*.64*duck)); print('fx ',r(fx*.64*(.30+.70*duck)))
