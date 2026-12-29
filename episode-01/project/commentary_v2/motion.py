# motion.py : how the picture of the recording moves from frame to frame (for the steadying), only where the film needs it -> data/motion.npy
# rows: true frame number, dx, dy (source pixels), roll (degrees), scale, points that agree, points found
import cv2,sys,subprocess;from multiprocessing import Pool
from tm import *
K=2304/960
def job(a):
    cv2.setNumThreads(1);o=[];p=None;c=subprocess.Popen(['nice','-n','5','ffmpeg','-v','error','-threads','1','-ss',f'{max(0,PTS[a[0]]-.006):.4f}','-i',S+'rec/raw.mp4','-frames:v',str(a[1]-a[0]),'-vf','scale=960:600:flags=area','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
    m=np.zeros((600,960),'u1');m[16:500,16:800]=255;m[380:,600:]=0;m[285:320,465:495]=0;m[430:,:170]=0
    for f in range(a[0],a[1]):
        x=c.stdout.read(960*600)
        if len(x)<960*600:break
        g=cv2.createCLAHE(3.,(8,6)).apply(np.frombuffer(x,'u1').reshape(600,960))
        if p is not None:
            q=cv2.goodFeaturesToTrack(p,260,.01,11,mask=m);r=(f,0,0,0,1,0,0)
            if q is not None and len(q)>=12:
                n,s,_=cv2.calcOpticalFlowPyrLK(p,g,q,None,winSize=(25,25),maxLevel=4);b,s2,_=cv2.calcOpticalFlowPyrLK(g,p,n,None,winSize=(25,25),maxLevel=4);z=(s.ravel()>0)&(s2.ravel()>0)&(np.abs(b-q).reshape(-1,2).max(1)<1.);q0,n0=q[z].reshape(-1,2),n[z].reshape(-1,2)
                if len(q0)>=10:
                    M,i=cv2.estimateAffinePartial2D(q0,n0,method=cv2.RANSAC,ransacReprojThreshold=3.)
                    if M is not None:x,y=480,300;r=(f,(M[0,0]*x+M[0,1]*y+M[0,2]-x)*K,(M[1,0]*x+M[1,1]*y+M[1,2]-y)*K,np.degrees(np.arctan2(M[1,0],M[0,0])),float(np.hypot(M[0,0],M[1,0])),int(i.sum()),len(q0))
            o.append(r)
        p=g
    return o
if __name__=='__main__':
    F=V+'data/motion.npy';have=np.load(F) if os.path.exists(F) else np.zeros((0,7));H=set(have[:,0].astype(int));need=set()
    for n,a,b,K_ in ME:
        for (p,u),(q,v) in zip(K_,K_[1:]):need|=set(range(int(np.searchsorted(PTS,min(u,v)))-3,int(np.searchsorted(PTS,max(u,v)))+5))
    need=sorted(k for k in need if k not in H and 0<k<len(PTS));R=[]
    for k in need:
        if R and k-R[-1][1]<=2 and k-R[-1][0]<120:R[-1][1]=k
        else:R.append([k,k])
    with Pool(2) as P:o=sum(P.imap(job,[(max(0,a-1),b+1) for a,b in R],chunksize=1),[])
    d={int(r[0]):r for r in have};d.update({int(r[0]):r for r in o});o=np.array([d[k] for k in sorted(d)]);np.save(F,o);print('new',len(need),'all',o.shape,'weak',int((o[:,5]<12).sum()))
