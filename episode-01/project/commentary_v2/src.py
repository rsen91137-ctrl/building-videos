# pictures of the recording, decoded on the way (no folder full of files), and the way the camera moved
import subprocess,cv2,numpy as np
from tm import *
CW,CH=2304,1440                                               # the whole picture: hearts, hotbar, map and all
class Raw:
    """frame by true number; reads on, jumps when needed"""
    def __init__(s):s.p=None;s.at=0;s.c={}
    def get(s,k):
        k=int(min(max(k,0),len(PTS)-1))
        if k in s.c:return s.c[k]
        if s.p is None or k<s.at or k>s.at+70:
            if s.p:s.p.kill();s.p.wait()
            s.p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{max(0,PTS[k]-.006):.4f}','-i',S+'rec/raw.mp4','-vf',f'crop={CW}:{CH}:0:0','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=1<<24);s.at=k
        while s.at<=k:
            x=s.p.stdout.read(CW*CH*3);assert len(x)==CW*CH*3,(k,s.at)
            if s.at>k-4:s.c[s.at]=np.frombuffer(x,'u1').reshape(CH,CW,3)
            s.at+=1
        for q in [q for q in s.c if q<k-6 or q>k+6]:del s.c[q]
        return s.c[k]
class Two:
    """two readers, so that a cross fade between two places does not start the decoder again for every frame"""
    def __init__(s):s.r=[Raw(),Raw()];s.last=0
    def get(s,k):
        for j,r in enumerate(s.r):
            if k in r.c or (r.p and r.at<=k<=r.at+70):s.last=j;return r.get(k)
        s.last=1-s.last;return s.r[s.last].get(k)
RAW=Two()
# --- way of the camera, from motion.npy (frame number, dx, dy, roll)
import os
if os.path.exists(V+'data/motion.npy'):
    M_=np.load(V+'data/motion.npy');_n=int(M_[:,0].max())+2;D_=np.zeros((_n,3));D_[M_[:,0].astype(int)]=M_[:,1:4];PATH=np.cumsum(D_,0)
else:PATH=np.zeros((21000,3));D_=PATH.copy()
def where(x):
    """way at a (fractional) recording frame"""
    k=int(x);u=x-k;return PATH[min(k,len(PATH)-1)]*(1-u)+PATH[min(k+1,len(PATH)-1)]*u
