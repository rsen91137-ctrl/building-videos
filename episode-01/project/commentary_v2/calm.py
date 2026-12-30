# bare hands: a pale arm flies through a dark picture four times a second, and that flickers. calm.py writes ../work/calm.npz: for every picture of those clips, how much darker each spot has to be.
# The place without the arm is known from the pictures just before and after (laid over each other, middle value); whatever is brighter than that is held to a little above it, as if the arm were in the shade.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tm import *;import cv2,subprocess;from multiprocessing import Pool
PUNCH=('wood1','wood2','wood3','wood4','log0','log','tree','tree2');w,h=480,270;NEAR=(-10,-8,-6,-4,-3,3,4,6,8,10)
lin=((np.arange(256)/255.)**2.2).astype('f4');lum=lambda I:lin[I]@np.array((.0722,.7152,.2126),'f4')
def read(a,n):
    x=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,PTS[a]-.006):.4f}','-i',S+'rec/proxy.mp4','-frames:v',str(n),'-vf',f'crop=960:540:0:60,scale={w}:{h}:flags=area','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;return np.frombuffer(x,'u1').reshape(-1,h,w,3)
def clip(n):
    cv2.setNumThreads(1);i0,i1=first(A(n)),first(Z(n));f0=int(fpos(i0));N=i1-i0;F=read(f0-10,N+21);G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F];o={}
    m=np.full((h,w),255,'u1');m[120:,220:]=0;m[232:]=0;m[:84,396:]=0;orb=cv2.ORB_create(500);K=[orb.detectAndCompute(g,m) for g in G];bf=cv2.BFMatcher(cv2.NORM_HAMMING,True)
    for j in range(10,10+N):
        L=[]
        for d in NEAR:
            k=j+d
            if not 0<=k<len(F) or K[j][1] is None or K[k][1] is None:continue
            M=sorted(bf.match(K[k][1],K[j][1]),key=lambda q:q.distance)[:200]
            if len(M)<12:continue
            H_,ok=cv2.findHomography(np.float32([K[k][0][q.queryIdx].pt for q in M]),np.float32([K[j][0][q.trainIdx].pt for q in M]),cv2.RANSAC,2.)
            if H_ is None or ok.sum()<10:continue
            L.append(cv2.warpPerspective(lum(F[k]),H_,(w,h),borderMode=cv2.BORDER_REPLICATE))
        if len(L)<4:o[f0+j-10]=np.full((h,w),255,'u1');continue
        bg=cv2.GaussianBlur(np.percentile(np.array(L),35,0).astype('f4'),(0,0),3);l=lum(F[j]);b=cv2.GaussianBlur(l,(0,0),2.5);on=(b>bg+.05).astype('u1');on[:100]=0;on[:,:190]=0
        on=cv2.morphologyEx(on,cv2.MORPH_OPEN,np.ones((5,5),'u1'));on=cv2.dilate(on,np.ones((5,5),'u1'));q,Lb,st,_=cv2.connectedComponentsWithStats(on);k=np.zeros((h,w),'u1')
        for z in range(1,q):
            x,y,ww,hh,ar=st[z]
            if ar>1200:k[Lb==z]=1
        g=np.where(k>0,np.clip((bg+.045)/np.maximum(b,.02),.19,1),1).astype('f4');g=cv2.GaussianBlur(g,(0,0),2.2)**(1/2.2);o[f0+j-10]=(g*255).astype('u1')
    print(n,N,'pictures, darkest',min(int(v.min()) for v in o.values()),flush=True);return o
if __name__=='__main__':
    with Pool(3) as P:R=P.map(clip,PUNCH,1)
    os.makedirs(S+'work',exist_ok=True);np.savez_compressed(S+'work/calm.npz',**{str(k):v for r in R for k,v in r.items()})
