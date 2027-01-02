"""Control final de la parte 2: duracion, cuadros, peso, sonido, tirones (cuadros repetidos o saltos) y hoja de contactos. Uso: p2_control.py video.mp4 [salida.jpg]"""
import sys,subprocess,json,re,cv2,numpy as np
f=sys.argv[1]; o=sys.argv[2] if len(sys.argv)>2 else 'out/p2_control.jpg'
p=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True).stdout); v=[s for s in p['streams'] if s['codec_type']=='video'][0]; a=[s for s in p['streams'] if s['codec_type']=='audio'][0]
print('video',v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_frames'],v['duration'],'audio',a['codec_name'],a['sample_rate'],a['duration'],'MB',round(int(p['format']['size'])/1e6,2))
r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print('LUFS',re.findall(r'I:\s+(-?[\d.]+)',r)[-1],'pico',re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1])
c=cv2.VideoCapture(f); q=None; D=[]; B=[]; S=[]; T=[]; i=0
while True:
    ok,im=c.read()
    if not ok: break
    s=cv2.resize(im,(180,320),interpolation=cv2.INTER_AREA); g=s.astype(np.float32).mean(2); g=np.concatenate([g[:105],g[130:220],g[245:]])
    if q is not None: D.append(float(np.abs(g-q).mean()))
    q=g; B.append(float(g.mean())); l=cv2.cvtColor(im[260:1180,120:960],cv2.COLOR_BGR2GRAY); S.append(float(cv2.Laplacian(l,cv2.CV_32F).std()))
    if i%50==25: T.append(cv2.resize(im,(216,384),interpolation=cv2.INTER_AREA))
    i+=1
D=np.array(D); med=np.array([np.median(D[max(0,k-5):k+6]) for k in range(len(D))]); print('cuadros',i)
print('casi repetidos (tiron):',[(k+1,round(float(D[k]),3)) for k in range(len(D)) if D[k]<.25*med[k] and med[k]>.12][:40]); print('saltos:',[(k+1,round(float(D[k]/med[k]),1)) for k in range(len(D)) if D[k]>4*med[k]+1.][:40])
S=np.array(S); alt=np.abs(S[2:]-2*S[1:-1]+S[:-2])/np.maximum(S[1:-1],1e-3); print('nitidez alterna por segundo (%):',[round(float(np.median(alt[k:k+30]))*50,1) for k in range(0,len(alt),30)])
B=np.array(B); d2=np.abs(B[2:]-2*B[1:-1]+B[:-2]); print('parpadeo:',[(int(k)+1,round(float(d2[k]),2)) for k in np.nonzero(d2>1.5)[0]][:30]); cv2.imwrite(o,np.vstack([np.hstack(T[k:k+10]) for k in range(0,30,10)]),[1,92])
