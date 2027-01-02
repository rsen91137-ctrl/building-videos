"""python3 corner.py ROUGH.mp4 OUT_PREFIX : the lower left part of the picture (where the chat with the players' names shows) once a second, to look through"""
import sys,subprocess,numpy as np,cv2
b=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-an','-vf','fps=1,crop=660:290:0:245,scale=190:84:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F=np.frombuffer(b,'u1').reshape(-1,84,190,3).copy()
for i,I in enumerate(F):cv2.putText(I,f'{i//60}:{i%60:02d}',(2,12),0,.4,(0,0,0),3);cv2.putText(I,f'{i//60}:{i%60:02d}',(2,12),0,.4,(90,255,255),1)
for k in range(0,len(F),220):
    R=list(F[k:k+220]);R+=[R[0]*0]*(-len(R)%10);cv2.imwrite(f'{sys.argv[2]}{k//220}.jpg',np.vstack([np.hstack(R[i:i+10]) for i in range(0,len(R),10)]),[1,90])
print(len(F))
