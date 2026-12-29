"""Mezcla completa de 50 s: voz + musica original + efectos sintetizados. Salida audio/mezcla.wav a -14 LUFS."""
import numpy as np, subprocess, json
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; T=50.; N=int(SR*T); rng=np.random.default_rng(3); t=np.arange(N)/SR
VO={'A':.40,'B':4.15,'C':13.45,'D':17.55,'E':27.05,'F':32.45,'G':36.15,'H':46.65}
def filt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def env(pts): p=np.array(pts,float); return np.interp(t,p[:,0],p[:,1])
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
def put(b,x,at,g=1.,pan=0.):
    i=int(at*SR); n=min(len(x),N-i)
    if n<=0: return
    b[i:i+n,0]+=x[:n]*g*(1-max(0,pan)); b[i:i+n,1]+=x[:n]*g*(1+min(0,pan))
# ---- voz
v=np.zeros((N,2))
for k,a in VO.items(): put(v,load(f'audio/voz/{k}.mp3'),a)
v=filt(v,75,'high'); m=np.abs(v).max(); v/=m; v=np.tanh(v*1.8)/np.tanh(1.8)
e=np.sqrt(filt(v[:,0]**2,6,'low').clip(0)); duck=1-.58*np.clip(e/.10,0,1); duck=filt(duck[::-1],5,'low',1)[::-1]; duck=np.clip(duck,.38,1)[:,None]
# ---- musica: Re menor, 100 ppm
mu=np.zeros((N,2)); bt=.6; mf=lambda n:440*2**((n-69)/12)
ch=[(38,[62,65,69,74]),(34,[58,62,65,74]),(41,[60,65,69,72]),(36,[60,64,67,72])]
def tone(f,d,harm,att=.02,rel=.3,det=0.):
    n=int((d+rel)*SR); q=np.arange(n)/SR; x=sum(a*np.sin(2*np.pi*f*h*(1+det)*q+rng.random()*6) for h,a in harm)
    return x*np.minimum(1,q/att)*np.clip((d+rel-q)/rel,0,1)
saw=[(h,1/h**1.35) for h in range(1,12)]
L=env([(0,.55),(3.6,.7),(4,.45),(9,.6),(12.8,.9),(13.3,.35),(17,.45),(22,.75),(25.2,.95),(25.6,.35),(27,.3),(31.8,.42),(32,.5),(35.8,.85),(36.2,.6),(40,.95),(43,1.25),(46,1.05),(48,.7),(50,0)])
pad=np.zeros((N,2)); arp=np.zeros((N,2)); bas=np.zeros((N,2)); dr=np.zeros((N,2))
bar=4*bt; nb=int(T/bar)+1
for i in range(nb):
    r,c=ch[i%4]; a=i*bar
    for j,nn in enumerate(c):
        for dt in(-.0035,.0035): put(pad,tone(mf(nn-(12 if j==0 else 0)),bar,saw,.5,.9,dt),a,.055,(-.5 if dt<0 else .5))
    q=np.arange(int(bar*SR))/SR; put(bas,(np.sin(2*np.pi*mf(r)*q)+.35*np.sin(4*np.pi*mf(r)*q))*np.minimum(1,q/.03)*np.exp(-q*.35)*np.clip((bar-q)/.05,0,1),a,.24)
    for k in range(16):
        nn=c[[0,2,1,3,2,1,3,2][k%8]]+(12 if (k//8)%2 and a>30 else 0); q=np.arange(int(.7*SR))/SR
        put(arp,(np.sin(2*np.pi*mf(nn)*q)+.5*np.sin(4*np.pi*mf(nn)*q)*np.exp(-q*6)+.2*np.sin(6*np.pi*mf(nn)*q)*np.exp(-q*12))*np.exp(-q*5.5)*np.minimum(1,q/.004),a+k*bt/4*1.0*1.0 if False else a+k*bar/16,.085*(1.25 if k%4==0 else .8),(-.45 if k%2 else .45))
    if i==nb-1: break
def taiko(f=62,d=1.1): q=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*22))/22*3))*np.exp(-q*5)+.35*filt(rng.standard_normal(len(q)),900,'low')*np.exp(-q*28)
for i in range(int(T/bt)):
    a=i*bt
    act=(4<=a<12.9) or (17.4<=a<25.2) or (35.9<=a<46)
    if act and i%4 in(0,) or (act and a>9 and a<13 and i%2==0) or (21<=a<25.2 and i%2==0) or (39<=a<43 and i%1==0): put(dr,taiko(),a,.42)
    if act and i%4==2: put(dr,taiko(84,.7),a,.22)
pad=filt(pad,2400,'low'); mu=pad*.95+arp*env([(0,.5),(4,.3),(9,.9),(13,.2),(17,.5),(25,1),(25.6,.25),(32,.45),(36,.8),(43,1.2),(46,.8),(50,.2)])[:,None]+bas+dr
def riser(d): q=np.arange(int(d*SR))/SR; x=rng.standard_normal(len(q)); return filt(x,[500,5000],'band')*(q/d)**3*.35
def hit(): q=np.arange(int(3.2*SR))/SR; return (np.sin(2*np.pi*(38*q+30*(1-np.exp(-q*14))/14))*np.exp(-q*1.5)+.25*filt(rng.standard_normal(len(q)),1400,'low')*np.exp(-q*5))
for a,g in((0,.55),(4,.6),(13.05,.6),(25.3,.35),(36,.4),(43.0,.85)): put(mu,hit(),a,g)
for a,d in((2.5,1.5),(11.3,1.7),(34.3,1.7),(41,2.)): put(mu,riser(d),a,.5)
ir=rng.standard_normal((int(2.4*SR),2))*np.exp(-np.arange(int(2.4*SR))/SR*2.6)[:,None]; ir=filt(ir,[180,5200],'band'); ir/=np.sqrt((ir**2).sum(0))
rev=np.stack([fftconvolve(mu[:,c],ir[:,c])[:N] for c in(0,1)],1); mu=(mu+rev*.42)*L[:,None]
# ---- efectos
w=lambda:rng.standard_normal((N,2))
br=filt(w(),95,'low',2); br/=br.std(); mid=filt(w(),[95,650],'band',1); mid/=mid.std()
cr=np.zeros((N,2)); 
for c in(0,1):
    im=(rng.random(N)<.0011)*rng.exponential(1,N); k=np.arange(1400)/SR; cr[:,c]=fftconvolve(im,np.exp(-k*900)-.45*np.exp(-k*330))[:N]
cr=filt(cr,[120,3800],'band'); cr/=cr.std()
RU=env([(0,.55),(2,.8),(3.8,1.),(4.3,.15),(4.6,.15),(5.1,.9),(7,1.),(10,.85),(12.6,.5),(13,.05),(13.9,.06),(14.2,.30),(16.6,.2),(17,.04),(18.9,.05),(19.3,.65),(22,.7),(25.0,.8),(25.45,.05),(26.2,0),(37.3,0),(37.8,.65),(40.3,.7),(42.7,.85),(43.1,.05),(43.8,0),(50,0)])
fl=1+.18*np.interp(t,np.arange(0,T,.07),rng.standard_normal(len(np.arange(0,T,.07))))
sp=env([(0,1),(12.9,1),(13.2,.25),(17,.25),(17.4,1),(50,1)])
fx=(br*.16+(mid*.085+cr*.085)*sp[:,None])*(RU*fl)[:,None]
wind=filt(w(),[260,1500],'band',1); wind/=wind.std(); wm=1+.5*np.interp(t,np.arange(0,T,.4),rng.standard_normal(len(np.arange(0,T,.4))))
fx+=wind*(env([(0,.02),(12,.05),(13,0),(17,.02),(17.4,.10),(20.5,.06),(22,.02),(26,.03),(27,0),(31.9,0),(33,.10),(35.4,.24),(36,.14),(38,.15),(40.5,.05),(43,.03),(46,.035),(50,.0)])*wm)[:,None]
pl=filt(w(),[60,240],'band',1); pl/=pl.std(); fx+=pl*env([(0,0),(32,0),(33,.07),(35.6,.19),(36.1,0),(50,0)])[:,None]
def boom():
    q=np.arange(int(1.6*SR))/SR; x=np.sin(2*np.pi*(46*q+60*(1-np.exp(-q*30))/30))*np.exp(-q*6)+.6*filt(rng.standard_normal(len(q)),700,'low')*np.exp(-q*14); return x
for a in(20.55,40.35): put(fx,boom(),a,.80,-.1); put(fx,boom(),a+.17,.72,.1)
def metal(f0,d): q=np.arange(int(d*SR))/SR; return sum(g*np.sin(2*np.pi*f0*r*q+rng.random()*6)*np.exp(-q*k) for r,g,k in((1,1,2.6),(1.48,.7,3.4),(2.09,.6,4.4),(2.56,.45,6),(3.9,.3,9),(5.3,.2,13)))
def creak(d): q=np.arange(int(d*SR))/SR; f=96+22*np.sin(2*np.pi*.8*q)+10*np.interp(q,np.arange(0,d,.05),rng.standard_normal(len(np.arange(0,d,.05)))); p=2*np.pi*np.cumsum(f)/SR; return (np.sign(np.sin(p))*.4+np.sin(2.7*p)*.3)*np.sin(np.pi*q/d)
for a in(25.25,42.98):
    put(fx,metal(118,2.4),a,.13,-.3); put(fx,metal(151,2.),a+.09,.11,.3); put(fx,taiko(44,1.3),a,.55); put(fx,filt(creak(1.3),1200,'low'),a+.35,.045)
for a,d in((23.6,1.6),(41.4,1.5)): q=np.arange(int(d*SR))/SR; put(fx,filt((np.sin(2*np.pi*88*q)+.5*np.sin(2*np.pi*176*q)+.3*rng.standard_normal(len(q)))*np.sin(np.pi*q/d),900,'low'),a,.05)
hs=filt(w(),[1800,8000],'band'); hs/=hs.std(); fx+=hs*env([(0,0),(25.3,0),(25.45,.045),(27,.006),(43,0),(43.15,.045),(45.5,.0),(50,0)])[:,None]
for i in range(24): q=np.arange(int(.09*SR))/SR; put(fx,np.sin(2*np.pi*(1150+i*14)*q)*np.exp(-q*55),28.0+i*3.2/24,.03,.2)
mx=v*.62+mu*.50*duck+fx*.62*(.28+.72*duck); f=int(.6*SR); mx[-f:]*=np.linspace(1,0,f)[:,None]
mx=np.tanh(mx*1.05)*.92
wavfile.write('cache/crudo.wav',SR,mx.astype(np.float32))
j=subprocess.run(['ffmpeg','-hide_banner','-i','cache/crudo.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; d=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','cache/crudo.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}",'-ar','48000','audio/mezcla.wav'])
print({k:d[k] for k in('input_i','input_tp','output_i')}); r=lambda x:[round(20*np.log10(np.sqrt((x[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9)) for a in(1,6,10,15,22,28,34,39,44,47)]
print('voz',r(v*.62));print('mus',r(mu*.5*duck));print('fx',r(fx*.62))
