# glowing particles that drift past the lens become big white squares in full HD: specks.py TAKES_DIR NAME ... tells in which frames one is wider than 90 px
import cv2,sys,numpy as np
d,*N=sys.argv[1:]
for n in N:
    c=cv2.VideoCapture(f'{d}/{n}.mp4');i=-1;H=[]
    while 1:
        ok,a=c.read();i+=1
        if not ok:break
        a=cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA);m=(a.min(2)>165).astype('u1');k,_,st,_=cv2.connectedComponentsWithStats(m)
        for x,y,w,h,A in st[1:]:
            if A>60 and A>.8*w*h and .6<w/h<1.7:H.append((i,int(x*4),int(y*4),int(w*4),int(h*4)))
    H.sort(key=lambda h:-h[3]);B=sorted({h[0] for h in H if h[3]>90});print(n,'too close in frames',(B[0],B[-1],len(B)) if B else '-','; biggest (frame,x,y,w,h)',H[:1])
