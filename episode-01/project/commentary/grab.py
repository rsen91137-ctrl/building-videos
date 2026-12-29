import sys,subprocess,os;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from tm import *;import cv2;from multiprocessing import Pool
D=S+'commentary/src/';os.makedirs(D,exist_ok=True);CW,CH=1930,1262
def need():
    n=set()
    for i in range(END):f=sfr(i);n|={f}
    return sorted(q for q in n if not os.path.exists(D+f'{q:05d}.jpg'))
def job(c):
    cv2.setNumThreads(1);a,b=c[0],c[-1];w=set(c)
    p=subprocess.Popen(['nice','-n','8','ffmpeg','-v','error','-threads','2','-ss',f'{max(0,(a-.5)/30):.4f}','-i',S+'rec/raw.mp4','-frames:v',str(b-a+1),'-vf',f'crop={CW}:{CH}:0:0','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for f in range(a,b+1):
        x=p.stdout.read(CW*CH*3)
        if len(x)<CW*CH*3:print('short',f);break
        if f in w:cv2.imwrite(D+f'{f:05d}.jpg',np.frombuffer(x,'u1').reshape(CH,CW,3),[cv2.IMWRITE_JPEG_QUALITY,95])
    p.wait();return len(c)
if __name__=='__main__':
    N=need();C=[]
    for q in N:
        if C and q-C[-1][-1]<=45 and len(C[-1])<150:C[-1].append(q)
        else:C.append([q])
    print(len(N),'frames in',len(C),'pieces',flush=True)
    with Pool(2) as P:print(sum(P.imap_unordered(job,C)),'done')
