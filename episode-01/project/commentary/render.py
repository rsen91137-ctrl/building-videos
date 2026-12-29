# render.py base A B k      -> picture with the two people, chunk k (nearly lossless)
# render.py cap LANG A B k  -> captions on top, final quality chunk
import sys,os
M=sys.argv[1]
if M=='cap':os.environ['LANG_']=sys.argv[2]
sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
import subprocess,numpy as np
from comp import *
cv2.setNumThreads(1);S2=S+'commentary/out/';os.makedirs(S2,exist_ok=True)
def enc(p,crf,pre):return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','1','-preset',pre,'-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bf','2','-g','60',p],stdin=subprocess.PIPE)
if M=='base':
    a,b,k=map(int,sys.argv[2:5]);e=enc(S2+f'base_{k:02d}.mkv',7,'veryfast')
    for i in range(a,min(b,END)):e.stdin.write(frame(i).tobytes())
else:
    import caps;L=sys.argv[2];a,b,k=map(int,sys.argv[3:6]);e=enc(S2+f'{L}_{k:02d}.mp4',17,'medium')
    d=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',S2+f'base_{k:02d}.mkv','-vf','scale=in_color_matrix=bt709:in_range=tv','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for i in range(a,min(b,END)):
        x=d.stdout.read(1920*1080*3);assert len(x)==1920*1080*3,i
        e.stdin.write(caps.caption(np.frombuffer(x,'u1').reshape(1080,1920,3),i).tobytes())
e.stdin.close();e.wait();print(M,sys.argv[2:],'ok')
