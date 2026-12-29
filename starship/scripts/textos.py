"""Rotulos y subtitulos v2 (se dibujan sobre el cuadro ya revelado)."""
import sys,json; sys.path.insert(0,'scripts'); import numpy as np
from fx import text,puttext,font
f32=np.float32; W,H=1080,1920; BLANCO=(255,255,255); NARANJA=(255,138,20)
VO={'A':.35,'B':4.20,'C':13.40,'D':17.45,'E':26.95,'F':32.48,'G':36.10,'H':46.60}
KEY={'órbita','entero','diciembre','motores','despega','dieciséis','separa','propulsor','heavy','torre','brazos','atrapan','aire','nave','tierra','satélites','atmósfera','plasma','panza','gira','atrapa','etapas','historia','bitácora','jairo','catorce','veinticuatro'}
GR={'A':[3,2,4],'B':[2,2,2,3,3,3,2],'C':[3,3,2,2],'D':[2,3,2,2,3,4,2,3],'E':[3,2,3,2,2],'F':[2,2,3],'G':[3,3,1,4,3,3,3,3],'H':[2,3]}
SRC={'A':"Este cohete fue a la órbita y volvió entero.",'B':"Texas, veintiuno de diciembre. Starship enciende treinta y tres motores y despega. Es el vuelo número dieciséis.",'C':"A los dos minutos y veinte, se separa en dos.",'D':"El propulsor, el Super Heavy, regresa solo. Frena junto a la torre, y dos brazos gigantes lo atrapan en el aire.",'E':"La nave sigue: catorce vueltas a la Tierra y veinticuatro satélites liberados.",'F':"Luego cruza la atmósfera, envuelta en plasma.",'G':"Cae de panza, enciende tres motores, gira, y la misma torre también la atrapa. Las dos etapas, por primera vez en la historia.",'H':"Sígueme en Bitácora de Jairo."}
def smooth(x,a,b): u=np.clip((x-a)/(b-a),0,1); return float(u*u*(3-2*u))
def subs():
    o=[]
    for k,a in VO.items():
        w=json.load(open(f'audio/brian/{k}.json')); s=SRC[k].split(); lim=lambda x:x.strip('.,:;').lower()
        assert len(w)==len(s) and all(lim(p[2])==lim(q) for p,q in zip(w,s)),(k,len(w),len(s)); assert sum(GR[k])==len(s); i=0; bl=[]
        for n in GR[k]: bl.append([(s[j],a+w[j][0]) for j in range(i,i+n)]+[a+w[i+n-1][0]+w[i+n-1][1]]); i+=n
        for j,b in enumerate(bl): t0=b[0][1]-.06; nx=bl[j+1][0][1]-.06 if j+1<len(bl) else 1e9; o.append((t0,min(nx,b[-1]+.38),b[:-1]))
    o.sort(key=lambda b:b[0])
    return [(a,min(b,o[i+1][0]) if i+1<len(o) else b,w) for i,(a,b,w) in enumerate(o)]
SUB=subs(); lim=lambda s:s.strip('.,:;').lower()
def suby(t): return 1430
def subtitulo(cv,t,k0):
    for a,b,ws in SUB:
        if a<=t<b:
            key=[lim(s) in KEY for s,_ in ws]; f=font(64); sp=f.getlength(' '); tot=sum(f.getlength(s) for s,_ in ws)+sp*(len(ws)-1); x=520-tot/2; pop=smooth(t,a,a+.09)
            for (s,tw),k in zip(ws,key):
                wd=f.getlength(s); on=smooth(t,tw-.05,tw+.05); puttext(cv,text([(s,NARANJA if k else BLANCO)],64),x+wd/2,suby(t),(.42+.58*on)*pop*k0,.95+.05*on); x+=wd+sp
            return
def fade(t,a,b,i=.25,o=.25): return smooth(t,a,a+i)*(1-smooth(t,b-o,b))
def reloj(cv,s,k): puttext(cv,text([(s,BLANCO)],44,b'Bold',2),70,262,k*.95,left=True)
def poner(im,t,cnt,k0=1.):
    cv=im.astype(f32)/255
    k=fade(t,-.12,3.72,.14,.30)
    if k>0: s=1.0+.02*t/4; puttext(cv,text([('VOLVIÓ',BLANCO)],132),540,300,k,s); puttext(cv,text([('ENTERO',NARANJA)],132),540,432,k,s)
    k=fade(t,4.55,7.3)
    if k>0: puttext(cv,text([('TEXAS · 21 DIC 2026',BLANCO)],52,b'Bold',2),70,262,k,left=True)
    k=fade(t,13.5,16.5)
    if k>0: reloj(cv,'T+00:02:20',k)
    k=fade(t,23.4,26.6)
    if k>0: reloj(cv,'T+00:06:29',k)
    k=fade(t,27.35,31.7)
    if k>0 and cnt is not None: puttext(cv,text([(f'{cnt:02d}',NARANJA),(' / 24',BLANCO)],84,b'ExtraBold'),70,285,k,left=True); puttext(cv,text([('SATÉLITES LIBERADOS',BLANCO)],34,b'Bold',2),70,358,k,left=True)
    k=fade(t,41.3,45.9)
    if k>0: reloj(cv,'T+22:33',k)
    k=fade(t,43.5,46.3,.3,.5)
    if k>0: s=.96+.04*smooth(t,43.5,43.85); puttext(cv,text([('PRIMERA VEZ',BLANCO)],100),540,385,k,s); puttext(cv,text([('EN LA HISTORIA',NARANJA)],100),540,490,k,s)
    k=smooth(t,46.65,47.2)*k0
    if k>0: puttext(cv,text([('Bitácora de Jairo',NARANJA)],86),540,330,k); puttext(cv,text([('@bitacora_de_jairo',BLANCO)],50,b'Bold'),540,425,k)
    subtitulo(cv,t,k0); return (np.clip(cv,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    for a,b,w in SUB: print(f'{a:6.2f} {b:6.2f}',' '.join(x[0] for x in w))
