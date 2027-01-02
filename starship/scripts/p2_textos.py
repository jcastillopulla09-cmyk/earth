"""Parte 2: rotulos y subtitulos."""
import sys,json; sys.path.insert(0,'scripts'); import numpy as np
from fx import text,puttext,font
from p2_plan import VO
import textos as X0
W,H=1080,1920; B_=(255,255,255); N_=(255,138,20); smooth,fade=X0.smooth,X0.fade
SRC={'A':"Este cohete ya volvió entero. Ahora va por la Luna.",'B':"El próximo vuelo saldría de Florida, por primera vez, de la misma plataforma donde despegó el Apolo once. Podría ser a fines de enero, o en febrero.",'C':"Después viene lo más difícil: dos naves se juntan en órbita, y una le pasa combustible a la otra. Starship nunca lo ha intentado.",'D':"¿Para qué? Porque sin recargar en el espacio, no puede aterrizar en la Luna.",'E':"La NASA quiere volver a pisarla en dos mil veintiocho, y Starship es una de las dos naves candidatas.",'F':"¿Crees que lo logre? Bitácora de Jairo."}
GR={'A':[2,3,2,3],'B':[3,3,3,4,2,3,2,4,3],'C':[2,3,2,4,4,4,2,3],'D':[2,3,3,3,3],'E':[3,3,4,2,4,3],'F':[4,3]}
KEY={'entero','luna','florida','primera','vez','apolo','once','enero','febrero','difícil','juntan','órbita','combustible','nunca','recargar','aterrizar','nasa','veintiocho','starship','candidatas','logre','bitácora','jairo'}
lim=lambda x:x.strip('.,:;¿?¡!').lower()
def subs():
    o=[]
    for k,a in VO.items():
        w=json.load(open(f'audio/p2/{k}.json')); s=SRC[k].split(); assert len(w)==len(s) and all(lim(p[2])==lim(q) for p,q in zip(w,s)),(k,[(p[2],q) for p,q in zip(w,s) if lim(p[2])!=lim(q)],len(w),len(s)); assert sum(GR[k])==len(s),k; i=0; bl=[]
        for n in GR[k]: bl.append([(s[j],a+w[j][0]) for j in range(i,i+n)]+[a+w[i+n-1][0]+w[i+n-1][1]]); i+=n
        for j,b in enumerate(bl): t0=b[0][1]-.06; nx=bl[j+1][0][1]-.06 if j+1<len(bl) else 1e9; o.append((t0,min(nx,b[-1]+.38),b[:-1]))
    o.sort(key=lambda b:b[0]); return [(a,min(b,o[i+1][0]) if i+1<len(o) else b,w) for i,(a,b,w) in enumerate(o)]
SUB=subs()
def subtitulo(cv,t,k0):
    for a,b,ws in SUB:
        if a<=t<b:
            f=font(64); sp=f.getlength(' '); tot=sum(f.getlength(s) for s,_ in ws)+sp*(len(ws)-1); x=520-tot/2; pop=smooth(t,a,a+.09)
            for s,tw in ws: wd=f.getlength(s); on=smooth(t,tw-.05,tw+.05); puttext(cv,text([(s,N_ if lim(s) in KEY else B_)],64),x+wd/2,1455,(.42+.58*on)*pop*k0,.95+.05*on); x+=wd+sp
            return
def iz(cv,s,y,k,sz=52,col=B_,peso=b'Bold',tr=2): puttext(cv,text([(s,col)],sz,peso,tr),70,y,k,left=True)
def punto(cv,x,y,r,c,k):
    import cv2; m=np.zeros((60,60),np.float32); cv2.circle(m,(30*8,30*8),r*8,1.,-1,cv2.LINE_AA,3); m=(m*k)[...,None]; s=cv[y-30:y+30,x-30:x+30]; s[:]=s*(1-m)+np.float32(c[::-1])/255*m      # el lienzo esta en BGR
def poner(im,t,k0=1.):
    cv=im.astype(np.float32)/255
    k=fade(t,-.12,2.42,.14,.22)
    if k>0: iz(cv,'PARTE 2',250,k,44,N_,tr=4); iz(cv,'¿Y AHORA QUÉ?',335,k,96,B_,b'ExtraBold',0)
    k=fade(t,2.62,4.68,.22,.16)
    if k>0: puttext(cv,text([('RUMBO A LA ',B_),('LUNA',N_)],88),530,285,k,1.+.015*(t-2.6))
    k=fade(t,5.0,9.6)
    if k>0: iz(cv,'FLORIDA · PLATAFORMA 39A',262,k); iz(cv,'PRÓXIMO VUELO: EL 17',332,k,40,N_)
    k=fade(t,10.0,11.62,.2,.2)
    if k>0: iz(cv,'APOLO 11',262,k,60); iz(cv,'16 JUL 1969',332,k,44,N_); iz(cv,'FOTO REAL · NASA',388,k*.85,28)
    k=fade(t,12.15,15.95)
    if k>0: iz(cv,'VUELO 17',262,k,60); iz(cv,'FECHA POR CONFIRMAR',332,k,40,N_)
    k=fade(t,22.45,28.0,.3,.3)
    if k>0:
        iz(cv,'RECARGA EN ÓRBITA',262,k)
        for y,s,c in((336,'METANO LÍQUIDO',N_),(388,'OXÍGENO LÍQUIDO',(74,180,255))): punto(cv,86,y,11,c,k); puttext(cv,text([(s,B_)],34,b'Bold',2),116,y,k,left=True)
    k=fade(t,31.9,35.85)
    if k>0: iz(cv,'ASÍ SERÍA EL ALUNIZAJE',262,k)
    k=fade(t,37.3,43.2,.3,.3)
    if k>0: iz(cv,'2028',285,k,112,N_,b'ExtraBold',0); iz(cv,'META DE LA NASA',370,k,29)
    k=smooth(t,45.75,46.3)*k0
    if k>0: puttext(cv,text([('Bitácora de Jairo',N_)],86),540,285,k); puttext(cv,text([('@bitacora_de_jairo',B_)],50,b'Bold'),540,378,k)
    subtitulo(cv,t,k0); return (np.clip(cv,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    for a,b,w in SUB: print(f'{a:6.2f} {b:6.2f}',' '.join(x[0] for x in w))
    f=font(64); print('ancho max',max(sum(f.getlength(s) for s,_ in w)+f.getlength(' ')*(len(w)-1) for _,_,w in SUB))
