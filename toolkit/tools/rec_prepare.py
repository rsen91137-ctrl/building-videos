#!/usr/bin/env python3
"""Everything the commentary project needs to know about a new recording, in one go.
     rec_prepare.py RECORDING.mp4 PROJECT      PROJECT = episode-NN/project
   rec/raw.mp4                  link to the recording
   rec/proxy.mp4                small copy, picture for picture the same (960 wide), for calm.py and for looking things up
   commentary/raw.wav           its sound, 48 kHz stereo
   commentary_v2/data/pts.npy   the true second of every picture (the rate of a screen recording wanders)
   commentary_v2/data/menu.json runs of pictures on which a menu is open: [[first, last], ...]
   work/menu.jpg                one picture of every run. LOOK at it: a grey wall can pass for a menu, take such runs out of menu.json by hand
   Steps whose file exists are skipped; delete the file to do one again."""
import sys,os,json,subprocess,numpy as np
if len(sys.argv)!=3:sys.exit(__doc__)
V,D=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2])+'/';W2=D+'commentary_v2/data/'
if not os.path.exists(V) or os.path.getsize(V)<10000:sys.exit(f'{V}: not there, or only a Git LFS pointer (git lfs pull --include ...)')
for d in('rec','work','commentary','commentary_v2/data'):os.makedirs(D+d,exist_ok=True)
def ff(*a):subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
def make(p,f):
    if os.path.exists(p):print('have ',os.path.relpath(p,D));return
    f();print('made ',os.path.relpath(p,D),flush=True)
R=D+'rec/raw.mp4'
if os.path.lexists(R) and os.path.realpath(R)!=os.path.realpath(V):sys.exit(f'{R} belongs to another recording: {os.path.realpath(R)}')
make(R,lambda:os.symlink(os.path.relpath(V,D+'rec'),R))
def pts():
    x=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',R],capture_output=True,text=True,check=True).stdout
    t=np.sort(np.array([float(l.strip(',')) for l in x.split()]));np.save(W2+'pts.npy',t);d=np.diff(t);print(f'      {len(t)} pictures, {t[-1]:.1f} s, {len(t)/t[-1]:.2f} a second, longest gap {d.max()*1000:.0f} ms')
make(W2+'pts.npy',pts)
def wav():ff('-i',R,'-vn','-ar','48000','-ac','2','-c:a','pcm_s16le','-f','wav',D+'commentary/raw.part');os.replace(D+'commentary/raw.part',D+'commentary/raw.wav')
make(D+'commentary/raw.wav',wav)
def proxy():ff('-i',R,'-an','-vf','scale=960:-2:flags=area','-fps_mode','passthrough','-c:v','libx264','-preset','ultrafast','-crf','21','-g','30','-pix_fmt','yuv420p','-f','mp4',D+'rec/proxy.part');os.replace(D+'rec/proxy.part',D+'rec/proxy.mp4')
make(D+'rec/proxy.mp4',proxy)
def menu():
    """a big flat light-grey panel around the middle, the world beside it darkened"""
    w,h=192,120;p=subprocess.Popen(['ffmpeg','-v','error','-i',D+'rec/proxy.mp4','-vf',f'scale={w}:{h}:flags=area','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);o=[]
    while True:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3:break
        f=np.frombuffer(b,'u1').reshape(h,w,3).astype(int);c=f[30:90,66:126];g=(c.max(2)-c.min(2)<14)&(c.mean(2)>120)&(c.mean(2)<215)
        o.append((g.mean(),np.concatenate([f[:,:40].reshape(-1,3),f[:,150:].reshape(-1,3)]).mean()))
    o=np.array(o);m=(o[:,0]>.3)&(o[:,1]<60);r=np.flatnonzero(np.diff(np.r_[0,m.astype(int),0])).reshape(-1,2);L=[[int(a),int(b)-1] for a,b in r];json.dump(L,open(W2+'menu.json','w'))
    T=np.load(W2+'pts.npy');print(f'      {len(L)} runs');
    if not L:return
    import cv2;a=[]
    for x,y in L:
        q=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,T[(x+y)//2]-.006):.4f}','-i',D+'rec/proxy.mp4','-frames:v','1','-vf','scale=384:240','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
        a.append(cv2.putText(np.frombuffer(q,'u1').reshape(240,384,3).copy(),f'{x}-{y}  {T[x]:.1f} s',(6,18),0,.5,(0,0,255),1))
    while len(a)%5:a.append(a[0]*0)
    cv2.imwrite(D+'work/menu.jpg',np.vstack([np.hstack(a[k:k+5]) for k in range(0,len(a),5)]))
make(W2+'menu.json',menu)
