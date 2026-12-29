import sys,cv2,numpy as np
f=sys.argv[2:]; a=[cv2.resize(cv2.imread(f'out/m_{float(x):05.2f}.jpg'),(480,853),interpolation=cv2.INTER_AREA) for x in f]
n=6 if len(a)>4 else len(a)
while len(a)%n: a.append(a[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(a[i:i+n]) for i in range(0,len(a),n)]),[1,90])
