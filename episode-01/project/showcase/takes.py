# contact sheet of finished takes, graded: takes.py OUT.jpg WIDTH H name ... (four moments each) ; needs CAVE_WORK
import cv2,sys,os,numpy as np
o,w,h,*ns=sys.argv[1:];sys.argv=sys.argv[:1];from cut import grade;w=int(w);I=[]
for n in ns:
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'takes_{h}/{n}.mp4')
    if not os.path.exists(p):print('no',n);continue
    c=cv2.VideoCapture(p);N=int(c.get(7))
    for k in(.1,.37,.63,.9):c.set(1,int(k*N));ok,a=c.read();a=grade(a,n);I.append(cv2.putText(cv2.resize(a,(w,w*9//16)),f'{n} {k}',(5,18),0,.55,(90,255,255),1))
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
