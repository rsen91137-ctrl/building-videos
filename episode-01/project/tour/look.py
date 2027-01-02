"""python3 look.py ROUGH.mp4.parts OUT.jpg part [part ...] : one picture in the middle of every line, to see what each line falls on"""
import sys,subprocess,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
from plan import plan
D,O=sys.argv[1:3];P={p['n']:p for p in plan()};J=[]
for n in map(int,sys.argv[3:]):
    p=P[n];J+=[(n,(l[3]+l[4])/2-p['at']) for l in p['lines'] if l[0]]
def g(j):
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{j[1]:.2f}','-i',f'{D}/{j[0]:02d}.mp4','-frames:v','1','-vf','scale=384:288','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(b,'u1').reshape(288,384,3)[:260] if len(b)==384*288*3 else np.zeros((260,384,3),'u1')
with ThreadPoolExecutor(3) as e:R=list(e.map(g,J))
while len(R)%5:R.append(R[0]*0)
cv2.imwrite(O,np.vstack([np.hstack(R[i:i+5]) for i in range(0,len(R),5)]),[1,88]);print(len(J))
