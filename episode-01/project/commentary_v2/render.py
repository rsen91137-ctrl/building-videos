# render.py A B k : film frames A..B-1, finished (picture, two people, words) -> out/k.mp4
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import subprocess
from caps import *
cv2.setNumThreads(1);a,b,k=map(int,sys.argv[1:4]);O=V+os.environ.get('OUT','out')+'/';os.makedirs(O,exist_ok=True);p=O+f'{k:03d}.mp4'
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','1','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-bf','2','-g','60','-f','mp4',p+'.part'],stdin=subprocess.PIPE)
for i in range(a,min(b,END)):e.stdin.write(finish(i).tobytes())
e.stdin.close();assert e.wait()==0;os.rename(p+'.part',p);print(k,'ok',flush=True)
