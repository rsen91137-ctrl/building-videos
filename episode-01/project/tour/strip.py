"""python3 strip.py out.jpg from to step [from to step ...] : the recording in small pictures with the time on them"""
import cv2,sys,os,numpy as np,subprocess
V=os.environ['TOUR'];a=sys.argv[2:];R=[];W,H,N=384,216,5
f=lambda t:f'{int(t//60)}:{t%60:04.1f}'
for k in range(0,len(a),3):
    x,y,s=map(float,a[k:k+3]);b=subprocess.run(['ffmpeg','-v','error','-ss',str(x),'-to',str(y),'-i',V,'-vf',f'fps={1/s}:round=up,scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    F=np.frombuffer(b,'u1').reshape(-1,H,W,3)
    for i,I in enumerate(F):
        I=I.copy();t=x+i*s;cv2.putText(I,f(t),(6,20),0,.6,(0,0,0),4);cv2.putText(I,f(t),(6,20),0,.6,(90,255,255),2);R.append(I)
while len(R)%N:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+N]) for i in range(0,len(R),N)]),[1,88]);print(len(R))
